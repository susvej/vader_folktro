"""Pick the 50 sayings of the sorting trial: half with a clear garble sign, half without.

    uv run python tools/korp-repair/sample.py

Reads research/korp-repair/context.jsonl and writes sample.jsonl beside it.
"""
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "_bmad-output" / "initiative-vaderlore-och-historia" / "research" / "korp-repair"

# Signs that a wording is garbled. They miss misread words, which is why Gemini reads every saying.
GARBLE = re.compile(r"_|[a-zåäö][A-ZÅÄÖ]|[|\\^~{}<>#*=+@§¤•■]|\.\s*,|,\s*\.|,,|;;|::|\?\.|(?<!\.)\.\.(?!\.)|[^\W\d_]\d|\d[^\W\d_]")


def sayings():
    """{saying: record} of the context rows, with the wording the site shows."""
    # The wording as imported, also after a correction: the same input gives the cached replies.
    repaired = OUT.parent / "content-volume" / "digests" / "corrections-korp.jsonl"
    was = {r["text"]: r["was"] for r in map(json.loads, repaired.read_text(encoding="utf-8").splitlines())} if repaired.exists() else {}
    out = {}
    for line in (OUT / "context.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r["saying"] in out or not r["found"]:
            continue
        path = ROOT / "graph" / "sayings" / "sv" / f"{r['saying']}.ttl"
        if not path.exists():  # removed since
            continue
        ttl = path.read_text(encoding="utf-8")
        if ":hasPrimarySource source:korp-fragelistor-weather" not in ttl:
            continue
        text = json.loads('"' + re.search(r':hasText "((?:[^"\\]|\\.)*)"', ttl).group(1) + '"')
        if ":textCorrectedBy" in ttl:
            text = was.get(text, text)
        out[r["saying"]] = {"saying": r["saying"], "text": text, "before": r["before"],
                            "sentence": r["sentence"], "after": r["after"]}
    return out


def main():
    all_ = [s for _, s in sorted(sayings().items())]
    flagged = [s for s in all_ if GARBLE.search(s["text"])]
    plain = [s for s in all_ if not GARBLE.search(s["text"])]
    rng = random.Random(1230)
    picked = [s | {"flagged": True} for s in rng.sample(flagged, 25)]
    picked += [s | {"flagged": False} for s in rng.sample(plain, 25)]
    rng.shuffle(picked)
    (OUT / "sample.jsonl").write_text(
        "".join(json.dumps({"n": n} | s, ensure_ascii=False) + "\n" for n, s in enumerate(picked, 1)),
        encoding="utf-8", newline="\n")
    print(f"{len(all_)} Korp sayings, {len(flagged)} flagged")
    for n, s in enumerate(picked, 1):
        # Only the near context, to keep the reading short.
        print(f"\n[{n}] TEXT: {s['text']}\n    BEFORE: {s['before'][-160:]}\n    AFTER: {s['after'][:220]}")
        if s["text"].replace(" ", "") != s["sentence"].replace(" ", ""):
            print(f"    SENT: {s['sentence'][:400]}")


if __name__ == "__main__":
    main()
