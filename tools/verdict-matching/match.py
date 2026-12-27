"""Propose further sayings that the external verdicts of spike 1.1 are about (story 4.6).

A local embedding model (Ollama ``bge-m3``) picks candidates for each claim of the verdict
table, and Gemini says which of them make the same claim. Nothing enters the graph here:
the proposals go to the owner's review page (review.py).

    uv run --with numpy python tools/verdict-matching/match.py pilot
    uv run --with numpy python tools/verdict-matching/match.py propose

``pilot`` runs on the claims whose sayings are already known and reports found and missed.
``propose`` runs on every mapped and ``no-saying`` claim against the sayings that have no
verdict, of their own or through a motif, and writes match-proposals.jsonl.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
import urllib.request
from pathlib import Path

import numpy as np
from rdflib import URIRef

from vaderlore import import_verdicts as iv
from vaderlore.graph import load, vocab
from vaderlore.outcomes import outcomes
from vaderlore.schedule import THINKING, call_gemini

OUT = iv.DEFAULT_INPUT.parent / "match-proposals.jsonl"
CACHE = Path(tempfile.gettempdir()) / "vaderlore-match-embeddings.npz"
TOP = 60  # candidates per claim sent to Gemini
CLAIMS_PER_CALL = 6
# Rows that name a whole category ("plant signs", "wind-direction sayings"), not one claim:
# their sources' verdicts must not spread to every saying of the category.
CATEGORY_ROWS = {"E3", "E4", "E5", "E9", "E21", "F14", "F21", "F23", "F24", "F25", "F27"}

RULES = """You match tested weather claims to old weather sayings. Each claim was tested by a \
scientist or a weather service; its verdict will be shown on every saying you accept, so be strict.

Accept a candidate only if it makes the SAME prediction as the claim: the same sign, day or \
condition, and the same outcome over the same time span. Wording and language may differ.
Reject: the opposite rule; another day, month or sign; another outcome or a longer or shorter \
span; a saying that adds a condition that changes the claim; a saying with no prediction \
(a description, an image, advice). When unsure, reject.

Answer for every claim, with the numbers of the accepted candidates (often none)."""

SCHEMA = {"type": "object", "required": ["claims"], "properties": {"claims": {"type": "array", "items": {
    "type": "object", "required": ["claim", "accept"], "properties": {
        "claim": {"type": "string"}, "accept": {"type": "array", "items": {"type": "integer"}}}}}}}


def claim_texts(table: Path) -> dict[str, str]:
    """Row ID (section letter and position) to the claim as the verdict table words it."""
    found, section, n, previous = {}, None, 0, ""
    for line in table.read_text(encoding="utf-8").splitlines():
        if m := re.match(r"## ([A-F])\. ", line):
            section, n = m.group(1), 0
        elif line.startswith("## "):
            section = None
        elif section and line.startswith("|") and not re.match(r"\|\s*(Saying\s*\||-)", line):
            n += 1
            cell = line.split("|")[1].strip().replace("**", "")
            if cell.startswith("same"):  # "same", or "same (another wording)": the row above
                cell = f"{previous} {cell[4:]}".strip()
            previous = found[f"{section}{n}"] = cell
    return found


def claims() -> list[dict]:
    """One entry per claim of the verdict table with a mapped or ``no-saying`` finding; rows
    that word the claim alike are one entry, under the first row's ID."""
    texts = claim_texts(iv.DEFAULT_VERDICT_TABLE)
    rows: dict[str, dict] = {}
    for r in iv.read_records(iv.DEFAULT_INPUT):
        if r.get("kind") != "external" or r.get("status") not in ("ok", "no-saying") or r["row"] in CATEGORY_ROWS \
                or r["row"] not in texts or r.get("confirmed_by"):  # the search's rows, and matches already made
            continue
        row = rows.setdefault(texts[r["row"]], {"row": r["row"], "claim": texts[r["row"]], "keys": [], "known": set()})
        row["keys"].append(r["key"])
        if r["status"] == "ok":
            row["known"].add(r["saying"])
    return list(rows.values())


def sayings() -> tuple[list[str], list[str], set[str]]:
    """Saying IDs, their Swedish texts, and the IDs with no verdict of their own or by motif."""
    loaded = load()
    g, v = loaded.data, vocab(loaded.base)
    open_ = {s for s, kind in outcomes(loaded).items() if kind == "none"}
    ids, texts = [], []
    for s in sorted(g.subjects(predicate=v.hasText), key=str):
        if not isinstance(s, URIRef) or "/saying/" not in str(s):
            continue
        swedish = next(g.objects(s, v.swedishText), None)
        text = swedish or next((t for t in g.objects(s, v.hasText) if t.language == "sv"), None) \
            or next(g.objects(s, v.hasText))
        ids.append(str(s).rsplit("/", 1)[-1])
        texts.append(str(text))
    return ids, texts, {str(s).rsplit("/", 1)[-1] for s in open_}


def embed(texts: list[str]) -> np.ndarray:
    vectors = []
    for i in range(0, len(texts), 64):
        request = urllib.request.Request(
            "http://localhost:11434/api/embed", headers={"Content-Type": "application/json"},
            data=json.dumps({"model": "bge-m3", "input": texts[i:i + 64]}).encode())
        with urllib.request.urlopen(request, timeout=600) as response:
            vectors.extend(json.load(response)["embeddings"])
    e = np.asarray(vectors, dtype=np.float32)
    return e / np.linalg.norm(e, axis=1, keepdims=True)


def saying_embeddings(ids: list[str], texts: list[str]) -> np.ndarray:
    key = np.array([f"{i}\t{t}" for i, t in zip(ids, texts)])
    if CACHE.exists():
        cached = np.load(CACHE)
        if np.array_equal(cached["key"], key):
            return cached["e"]
    e = embed(texts)
    np.savez(CACHE, e=e, key=key)
    return e


def wordings(todo: list[dict]) -> dict[str, list[str]]:
    """Each claim said in Swedish, as sayings would put it, to search with."""
    schema = {"type": "object", "required": ["claims"], "properties": {"claims": {"type": "array", "items": {
        "type": "object", "required": ["claim", "wordings"], "properties": {
            "claim": {"type": "string"}, "wordings": {"type": "array", "items": {"type": "string"}}}}}}}
    response = call_gemini({
        "systemInstruction": {"parts": [{"text": "For every weather claim, write three short Swedish wordings "
                              "of the same prediction, as an old Swedish weather saying might put it. Keep the "
                              "sign or day and the outcome; do not add conditions."}]},
        "contents": [{"parts": [{"text": "\n".join(f"Claim {c['row']}: {c['claim']}" for c in todo)}]}],
        "generationConfig": {"responseMimeType": "application/json", "responseJsonSchema": schema,
                             "thinkingConfig": {"thinkingLevel": THINKING}},
    })
    answer = json.loads("".join(p.get("text", "") for p in response["candidates"][0]["content"]["parts"]))
    said = {row_id(c["claim"]): c["wordings"] for c in answer["claims"]}
    if missing := [c["row"] for c in todo if c["row"] not in said]:
        raise SystemExit(f"Gemini gave no wordings for claims {missing}; run again")
    return said


def row_id(text: str) -> str:
    m = re.search(r"\b[A-F]\d+\b", text)
    return m.group(0) if m else text


def judge(batch: list[tuple[dict, list[str]]], text_of: dict[str, str]) -> tuple[dict[str, list[str]], dict]:
    """The accepted saying IDs per row, and the call's token counts."""
    prompt = "\n\n".join(
        f"Claim {claim['row']}: {claim['claim']}\nCandidates:\n"
        + "\n".join(f"{n}. {text_of[s]}" for n, s in enumerate(cands, 1))
        for claim, cands in batch)
    response = call_gemini({
        "systemInstruction": {"parts": [{"text": RULES}]},
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "responseJsonSchema": SCHEMA,
                             "thinkingConfig": {"thinkingLevel": THINKING}},
    })
    answer = json.loads("".join(p.get("text", "") for p in response["candidates"][0]["content"]["parts"]))
    by_row = {row_id(c["claim"]): c["accept"] for c in answer["claims"]}
    if missing := [c["row"] for c, _ in batch if c["row"] not in by_row]:
        raise SystemExit(f"Gemini left out claims {missing}; it answered {[c['claim'][:60] for c in answer['claims']]}")
    accepted = {claim["row"]: [cands[n - 1] for n in sorted(set(by_row[claim["row"]])) if 0 < n <= len(cands)]
                for claim, cands in batch}
    return accepted, response.get("usageMetadata", {})


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mode", choices=("pilot", "propose"))
    args = parser.parse_args(argv)

    ids, texts, open_ = sayings()
    text_of = dict(zip(ids, texts))
    matrix = saying_embeddings(ids, texts)
    todo = claims()
    if args.mode == "pilot":
        todo = [c for c in todo if c["known"]]
    said = wordings(todo)
    ranked, open_rows = [], np.array([s in open_ for s in ids])
    for c in todo:
        # The sayings without a verdict; in the pilot the known ones are put back, as if not yet mapped.
        pool = open_rows.copy()
        if args.mode == "pilot":
            pool |= np.array([s in c["known"] for s in ids])
        scores = (matrix @ embed([c["claim"], *said.get(c["row"], [])]).T).max(axis=1)
        scores[~pool] = -1
        ranked.append([ids[j] for j in np.argsort(-scores)[:TOP]])

    accepted: dict[str, list[str]] = {}
    tokens = [0, 0]
    pairs = list(zip(todo, ranked))
    for i in range(0, len(pairs), CLAIMS_PER_CALL):
        got, usage = judge(pairs[i:i + CLAIMS_PER_CALL], text_of)
        accepted.update(got)
        tokens[0] += usage.get("promptTokenCount", 0)
        tokens[1] += usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0)

    if args.mode == "pilot":
        known = [(c, s) for c in todo for s in sorted(c["known"])]
        retrieved = [(c, s) for c, s in known if s in ranked[todo.index(c)]]
        kept = [(c, s) for c, s in retrieved if s in accepted[c["row"]]]
        extra = sum(len(set(accepted[c["row"]]) - c["known"]) for c in todo)
        CACHE.with_name("vaderlore-match-pilot.jsonl").write_text("".join(
            json.dumps({"row": c["row"], "claim": c["claim"], "text": text_of[s]}, ensure_ascii=False) + "\n"
            for c in todo for s in accepted[c["row"]] if s not in c["known"]), encoding="utf-8")
        print(f"{len(todo)} claims, {len(known)} known claim-saying pairs")
        print(f"bge-m3 top {TOP}: {len(retrieved)} found, {len(known) - len(retrieved)} missed")
        print(f"Gemini accepted {len(kept)} of those {len(retrieved)}; {extra} other sayings accepted")
        for c, s in known:
            if (c, s) not in kept:
                where = "rejected by Gemini" if (c, s) in retrieved else "not retrieved"
                print(f"  {where}: {c['row']} {c['claim'][:80]} | {text_of[s][:80]}")
    else:
        lines = [json.dumps({"row": c["row"], "claim": c["claim"], "keys": c["keys"], "saying": s,
                             "text": text_of[s]}, ensure_ascii=False)
                 for c, _ in pairs for s in accepted[c["row"]]]
        OUT.write_text("".join(x + "\n" for x in lines), encoding="utf-8", newline="\n")
        print(f"{len(todo)} claims against {int(open_rows.sum())} sayings: {len(lines)} proposals for "
              f"{len({json.loads(x)['row'] for x in lines})} claims, written to {OUT.name}")
    print(f"Gemini tokens: {tokens[0]} in, {tokens[1]} out")
    return 0


if __name__ == "__main__":
    sys.exit(main())
