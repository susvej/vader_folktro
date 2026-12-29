"""Story 3.10: Gemini looks for errors in the modern Swedish and the explanations; it only flags.

    uv run python tools/modern-swedish/verify.py trial   the 160 sayings Claude checked by hand
    uv run python tools/modern-swedish/verify.py full    every saying that shows something

Writes verify-<trial|full>.jsonl in research/modern-swedish/: the flagged sayings only."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

from full_build import WRONG, WRONG_SAMPLE, explanations, modern_text
from pilot import BATCH, OUT, read, reply, write

PROMPT = """You proofread texts that help modern Swedish readers understand old Swedish weather sayings.
Each input line has the original saying ("original", never to be changed), and our "modern" Swedish
version and/or our "explanation". Compare them with the original and report only real errors:
- translation: the modern version says something else than the original, gets a word wrong (old,
  dialect or regional words are the usual trap), reverses or loses a condition or a day, adds or drops
  content.
- explanation: the explanation contradicts the saying, misreads a word, or states a wrong fact (a
  wrong date for a named day, the wrong plant or animal).
Do not report style, spelling taste, old-fashioned but understandable Swedish, or something merely
unexplained. Give one object per faulty line and nothing for correct lines. problem: what is wrong, in
English, one sentence."""

ITEM = {"type": "object", "properties": {
    "i": {"type": "integer"}, "where": {"type": "string", "enum": ["translation", "explanation"]},
    "problem": {"type": "string"}}, "required": ["i", "where", "problem"]}


def ask(batch):
    """(flags, tokens in, tokens out) for ``batch``."""
    lines = "\n".join(json.dumps({"i": n} | {k: v for k, v in s.items() if k != "id"}, ensure_ascii=False)
                      for n, s in enumerate(batch))
    data = reply({"systemInstruction": {"parts": [{"text": PROMPT}]},
                  "contents": [{"role": "user", "parts": [{"text": lines}]}],
                  "generationConfig": {"responseMimeType": "application/json",
                                       "responseJsonSchema": {"type": "array", "items": ITEM},
                                       "thinkingConfig": {"thinkingLevel": "medium"}}})
    parts = data["candidates"][0]["content"]["parts"]  # fails loudly: an unread batch is not a clean one
    found = json.loads("".join(p.get("text", "") for p in parts if not p.get("thought")))
    usage = data["usageMetadata"]
    return ([{"id": batch[f["i"]]["id"], "where": f["where"], "problem": f["problem"]} for f in found],
            usage["promptTokenCount"], usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0))


def main(mode):
    source = {r["id"]: r for r in read(OUT / "full-input.jsonl")}
    gemini = {r["id"]: r["modern"] for r in read(OUT / "full-gemini.jsonl")}
    sample = json.loads((OUT / "full-sample.json").read_text(encoding="utf-8"))
    wrong = {sample[n] for n in WRONG_SAMPLE} | {i for i in source if i.startswith(tuple(WRONG))}
    found, _ = explanations(json.loads((OUT / "full-flagged.json").read_text(encoding="utf-8")))
    ids = sample if mode == "trial" else [i for i in source if i not in wrong]
    items = []
    for i in ids:
        row = source[i]
        shown = {"modern": modern_text(row["text"], gemini.get(i, "")), "explanation": found.get(i, ("",))[0]}
        if any(shown.values()):
            items.append({"id": i, "original": row["text"]}
                         | {k: row[k] for k in ("day", "date", "motif") if k in row}
                         | {k: v for k, v in shown.items() if v})
    batches = [items[n:n + BATCH] for n in range(0, len(items), BATCH)]
    with ThreadPoolExecutor(6) as pool:
        answers = list(pool.map(ask, batches))
    flags = [f for a in answers for f in a[0]]
    write(OUT / f"verify-{mode}.jsonl", flags)
    print(f"{len(items)} sayings checked, {len({f['id'] for f in flags})} flagged; "
          f"tokens in {sum(a[1] for a in answers)}, out {sum(a[2] for a in answers)}")
    if mode == "trial":
        known = wrong & set(sample)
        hit = {f["id"] for f in flags if f["where"] == "translation"}
        print(f"known translation errors: {len(known)}, found {len(known & hit)}; missed {sorted(known - hit)}")
        for f in flags:
            row = next(s for s in items if s["id"] == f["id"])
            print(json.dumps(f | {k: row.get(k) for k in ("original", "modern" if f["where"] == "translation"
                  else "explanation")} | {"known": f["id"] in known}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
