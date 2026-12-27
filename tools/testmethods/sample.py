# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx"]
# ///
"""Print coded sayings for a person or Claude to check (story 4.2).

    uv run tools/testmethods/sample.py --n 50 --seed 1          random coded sayings, both classes
    uv run tools/testmethods/sample.py --none --n 100 --seed 1  sayings coded as impossible to test
"""
import argparse
import json
import random
import sys

from classify import CODES, is_none, sayings


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--n", type=int, default=50)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--none", action="store_true")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    text = {s["id"]: s for s in sayings()}
    codes = [json.loads(x) for x in CODES.read_text(encoding="utf-8").splitlines()]
    pool = sorted((c for c in codes if is_none(c) == args.none and c["id"] in text), key=lambda c: c["id"])
    print(f"{len(pool)} in pool, {len(codes)} coded")
    rng = random.Random(args.seed)
    for n, c in enumerate(rng.sample(pool, min(args.n, len(pool))), 1):
        shown = [c.get(k) for k in ("sign", "outcome", "type", "horizon", "season", "reason") if c.get(k)]
        print(f"{n}. {'/'.join(shown)} | {text[c['id']]['text'][:170]}")


if __name__ == "__main__":
    main()
