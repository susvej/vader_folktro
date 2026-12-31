"""New modern Swedish for the sayings whose wording was corrected.

    uv run python tools/korp-repair/modern.py

Asks Gemini with the prompt of story 3.10 and writes korp-modern.json in research/modern-swedish/,
which tools/modern-swedish/full_build.py reads. Old-word lines are kept only for word pairs that
passed the story 3.10 check. Replies are cached in research/korp-repair/.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# modern-swedish first: both folders have a full.py.
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modern-swedish"))

import pilot  # noqa: E402
from full import ask  # noqa: E402  (tools/modern-swedish/full.py)
from full_build import modern_text, word_notes  # noqa: E402
from pairs_bad import BAD  # noqa: E402
from pairs_ok import OK  # noqa: E402
from sample import OUT, ROOT  # noqa: E402

MODERN = pilot.OUT


def main():
    corrected = {p.stem for p in (ROOT / "graph" / "sayings" / "sv").glob("*.ttl")
                 if ":textCorrectedBy" in p.read_text(encoding="utf-8")}
    items = [{k: v for k, v in s.items() if k not in ("kinds", "test", "native")}
             for i, s in sorted(pilot.sayings().items()) if i in corrected]
    pairs = json.loads((MODERN / "full-pairs.json").read_text(encoding="utf-8"))
    passed = {(pairs[int(n)][1], pairs[int(n)][2]) for n in OK} - BAD
    pilot.OUT = OUT  # the reply cache
    batches = [items[n:n + pilot.BATCH] for n in range(0, len(items), pilot.BATCH)]
    with ThreadPoolExecutor(6) as pool:
        rows = [r for answered, _ in pool.map(ask, batches) for r in answered]
    texts = {s["id"]: s["text"] for s in items}
    out = {}
    for row in rows:
        text = texts[row["id"]]
        modern = modern_text(text, row["modern"])
        out[row["id"]] = {"modern": modern, "wordNotes": word_notes(row, text, modern or text, passed)}
    (MODERN / "korp-modern.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(out)} of {len(items)} answered, {sum(bool(v['modern']) for v in out.values())} with a modern text")


if __name__ == "__main__":
    main()
