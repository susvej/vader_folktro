"""The sentences around every Korp saying, so that cut-off sayings can be seen and repaired.

    uv run python tools/korp-repair/context.py

The first harvest kept only sentences with a weather word. This asks Korp for the same hits
with three sentences on each side and writes context.jsonl in research/korp-repair/: one row
per Korp attestation of a Swedish saying (saying, row, record, before, sentence, after).
"""
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "_bmad-output" / "initiative-vaderlore-och-historia" / "research"
OUT = RUN / "korp-repair"
sys.path.insert(0, str(RUN / "swedish-sayings-sources" / "harvest" / "scripts"))

from korp_harvest import BATCH, STRUCTS, TOPICS, WORDS, call  # noqa: E402


def wanted():
    """{record: [(saying, row id), ...]} for every Korp attestation in the Swedish sayings."""
    with (RUN / "content-volume" / "sayings.jsonl").open(encoding="utf-8") as f:
        records = {r["id"]: r["record"] for r in map(json.loads, f) if r["source"] == "korp-fragelistor-weather"}
    out = {}
    for path in sorted((ROOT / "graph" / "sayings" / "sv").glob("*.ttl")):
        for row in re.findall(r"^attestation:\S+-(a\d+)$", path.read_text(encoding="utf-8"), re.M):
            if row in records:
                out.setdefault(records[row], []).append((path.stem, row))
    return out


def around(tokens, sentence):
    """(before, after) of ``sentence`` inside the joined ``tokens``."""
    text = f" {' '.join(tokens)} "
    at = text.find(f" {sentence} ")
    if at < 0:
        return None
    return text[:at].strip(), text[at + len(sentence) + 2:].strip()


def main():
    records = wanted()
    with (ROOT / "corpus" / "korp-fragelistor-weather" / "korp-fragelistor-weather.jsonl").open(encoding="utf-8") as f:
        sentences = {"|".join((r["topic_id"], r["document_id"], r["page"], r["sentence_id"])): r["sentence"]
                     for r in map(json.loads, f)}
    found = {}
    for topic in TOPICS:
        start, total = 0, None
        while total is None or start < total:
            data = call("query", {
                "corpus": "FRAGELISTOR", "cqp": f'[word = "{WORDS}" %c & _.topic_topic_id = "{topic}"]',
                "start": start, "end": start + BATCH - 1,
                "default_context": "3 sentence", "show_struct": STRUCTS,
            })
            total = data.get("hits", 0)
            for k in data.get("kwic", []):
                st = k.get("structs", {})
                record = "|".join(str(st.get(n)) for n in
                                  ("topic_topic_id", "text_document_id", "page_n", "sentence_id"))
                if record in records and record not in found:
                    sides = around([t["word"] for t in k["tokens"]], sentences[record])
                    if sides:
                        found[record] = sides
            start += BATCH
            time.sleep(1)
        print(f"{topic}: {total} hits, {len(found)} of {len(records)} found", flush=True)
    rows = [{"saying": saying, "row": row, "record": record, "before": found.get(record, ("", ""))[0],
             "sentence": sentences.get(record, ""), "after": found.get(record, ("", ""))[1], "found": record in found}
            for record, uses in sorted(records.items()) for saying, row in uses]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "context.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")
    print(f"{len(rows)} attestations, {sum(r['found'] for r in rows)} with context")


if __name__ == "__main__":
    main()
