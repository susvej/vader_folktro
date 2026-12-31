"""Sort and correct every Korp saying with Gemini, with the prompt tried on 50 in trial.py.

    uv run python tools/korp-repair/full.py

Writes full-gemini.jsonl in research/korp-repair/. Its answers are proposals: nothing reaches
the site before a check. Replies are cached, so a rerun sends only what is missing.
"""
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from trial import BATCH, OUT, ask, pilot
from sample import sayings

WORKERS = 6


def answered(batch):
    """Rows for ``batch``; a batch that lacks sayings is asked again in halves."""
    try:
        rows, usage = ask(batch)
    except (KeyError, IndexError, ValueError):
        rows, usage = [], {}
    by_n = {r["i"]: r for r in rows}
    out = [{"saying": s["saying"]} | {k: v for k, v in by_n[s["n"]].items() if k != "i"}
           for s in batch if s["n"] in by_n]
    spent = [usage]
    missing = [s for s in batch if s["n"] not in by_n]
    if missing and len(batch) > 1:
        half = (len(missing) + 1) // 2
        for part in (missing[:half], missing[half:]):
            if part:
                more, used = answered(part)
                out += more
                spent += used
    return out, spent


def main():
    items = [{"n": n} | s for n, (_, s) in enumerate(sorted(sayings().items()), 1)]
    batches = [items[i:i + BATCH] for i in range(0, len(items), BATCH)]
    rows, tokens = [], Counter()
    with ThreadPoolExecutor(WORKERS) as pool:
        for out, spent in pool.map(answered, batches):
            rows += out
            for u in spent:
                tokens.update({k: v for k, v in u.items() if isinstance(v, int)})
    pilot.write(OUT / "full-gemini.jsonl", rows)
    print(f"{len(rows)} of {len(items)} answered; tokens {dict(tokens)}")
    print(Counter(r["label"] for r in rows), "with a day:", sum(bool(r.get("day")) for r in rows))


if __name__ == "__main__":
    main()
