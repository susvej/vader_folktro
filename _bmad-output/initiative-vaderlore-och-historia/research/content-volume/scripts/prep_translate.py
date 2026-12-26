"""Prepare work lists for story 3.2: the sayings to translate, and the sayings to group
into variant groups.

Run from the repository root with the project environment, so the main text is resolved
by the importer itself (``vaderlore.import_sayings``) and is exactly the text the import
will look up:

    uv run python _bmad-output/initiative-vaderlore-och-historia/research/content-volume/scripts/prep_translate.py \
        --out <folder> [--day 02-02] [--slice-size 700] [--variants]

Translate mode (default) writes ``<folder>/translate-NN.jsonl``: one line per non-Swedish
saying that has no translation of its current main text in ``digests/translations-*.jsonl``
yet, with ``unique_id``, ``lang``, ``text`` (the exact main text to translate), the
English ``gloss`` and any ``translation`` the source printed (main row), and the saying's
date. A translator returns ``digests/translations-<slice>.jsonl`` lines with
``unique_id``, ``text`` (copied unchanged) and ``swedish``.

Variants mode (``--variants``) writes ``<folder>/variants-NN.jsonl``: every dated saying,
and every saying tied to a weekday, in every language, Swedish included, with ``unique_id``, ``lang``, ``text``,
``swedish`` (the translation, for non-Swedish sayings), ``gloss``, ``precision`` and
date. A grouper returns ``digests/variants-<slice>.jsonl`` lines, one per motif, with a stable
``motif`` id, ``anchor``, a Swedish ``label`` naming the prediction and ``unique_ids``.

Never filters on truth. By default every saying is listed; ``--day`` only narrows the
work list to one (month, day), as the story 3.2 Candlemas tracer did.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from vaderlore import import_sayings as imp


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", required=True, help="folder for the work lists")
    p.add_argument("--day", default=None, help="MM-DD: only the sayings of this day (default: every saying)")
    p.add_argument("--slice-size", type=int, default=700)
    p.add_argument("--variants", action="store_true", help="write the variant-grouping list instead")
    args = p.parse_args(argv)

    scope = None
    if args.day:
        month, day = (int(x) for x in args.day.split("-"))
        scope = (month, day)

    rows = imp.read_rows(imp.DEFAULT_INPUT)
    translations = imp.read_translations(imp.DIGESTS_DIR)
    other_rows = [r for r in rows if r.get("lang") != "sv" and imp.taken(r)]
    other = imp._resolve(rows, other_rows, 0, imp.CORPUS_DIR).sayings
    if scope is not None:
        other = [s for s in other if s.month_day == scope]

    def main_row(s: imp.Saying) -> dict:
        return min((a.row for a in s.attestations if (a.row.get("text_norm") or a.row["text"]) == s.text),
                   key=lambda r: r["id"])

    def date(s: imp.Saying) -> str:
        return f"--{s.month_day[0]:02d}-{s.month_day[1]:02d}" if s.month_day else ""

    items = []
    if args.variants:
        swedish = imp.resolve(rows).sayings
        if scope is not None:
            swedish = [s for s in swedish if s.month_day == scope]
        for s in swedish + other:
            if not s.groupable:  # dated, or tied to a weekday
                continue
            r = main_row(s)
            items.append({"unique_id": s.unique_id, "lang": s.lang, "text": s.text,
                          "swedish": translations.get((s.unique_id, s.text), s.text if s.lang == "sv" else ""),
                          "gloss": r.get("gloss", ""), "precision": s.precision, "date": date(s),
                          "day_name": s.day_name or "", "feast": r.get("feast", ""),
                          "month": r.get("month"), "season": r.get("season", ""),
                          "n_attestations": len(s.attestations)})
        prefix = "variants"
    else:
        for s in other:
            if (s.unique_id, s.text) in translations:
                continue
            r = main_row(s)
            items.append({"unique_id": s.unique_id, "lang": s.lang, "text": s.text,
                          "gloss": r.get("gloss", ""), "translation": r.get("translation", ""),
                          "origin": r.get("origin", ""), "date": date(s), "feast": r.get("feast", "")})
        prefix = "translate"

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for i in range(0, len(items), args.slice_size):
        n += 1
        path = out / f"{prefix}-{n:02d}.jsonl"
        path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items[i:i + args.slice_size]),
                        encoding="utf-8")
        print(f"{path}: {len(items[i:i + args.slice_size])} sayings")
    if not items:
        print("nothing to do")
    return 0


if __name__ == "__main__":
    sys.exit(main())
