"""Story 3.10: the sayings to explain, in compact batches, numbered as in full-flagged.json.

    uv run python tools/modern-swedish/explain_input.py <folder for the batches>

Gemini's flags, plus the lines of the Twelve Days series that it did not flag."""
import json
import re
import sys
from pathlib import Path

from pilot import OUT, read

SERIES = re.compile(r"\b(?:första|andra|[a-zåäö]+[djt]e)\s?(?:natt|dag)(?:en)?\s?[.:]", re.I)
SIZE = 110


def main(folder):
    text = {s["id"]: s for s in read(OUT / "full-input.jsonl")}
    rows = read(OUT / "full-gemini.jsonl")
    flagged = [r for r in rows if r["explain"] or SERIES.match(r["modern"] or text[r["id"]]["text"])]
    (OUT / "full-flagged.json").write_text(json.dumps([r["id"] for r in flagged]), encoding="utf-8")
    lines = []
    for n, r in enumerate(flagged):
        s = text[r["id"]]
        day = " ".join(x for x in (s.get("day", ""), s.get("date", "").lstrip("-")) if x)
        lines.append(f"{n} {(r['modern'] or s['text'])[:240]}" + (f" [{day[:50]}]" if day else "")
                     + (f" ? {r['explain_what'][:90]}" if r["explain_what"] else ""))
    Path(folder).mkdir(parents=True, exist_ok=True)
    for b in range(0, len(lines), SIZE):
        Path(folder, f"e{b // SIZE:02}.txt").write_text("\n".join(lines[b:b + SIZE]), encoding="utf-8")
    print(len(flagged), "to explain,", (len(lines) + SIZE - 1) // SIZE, "batches,", sum(map(len, lines)), "characters")


if __name__ == "__main__":
    main(sys.argv[1])
