"""Validate extractor JSONL rows against the spike-6 contract (brief.md)."""
import json, sys
KEYS = ["source","page","label","record","place","year","text","lang","origin","translation","gloss",
        "theme","feast","month","day","season","precision","observable","figurative","strand","note"]
THEMES = {"calendar","rain","wind","snow","frost-cold","heat-drought","thunder","clouds-sky","sun-moon-stars",
          "animals","plants","seasons","crops-harvest","general"}
PREC = {"day","movable","month","season","none"}
SEAS = {"","winter","spring","summer","autumn"}
bad = n = 0
for path in sys.argv[1:]:
    for i, line in enumerate(open(path, encoding="utf8"), 1):
        if not line.strip(): continue
        n += 1
        try: r = json.loads(line)
        except Exception as e: print(f"{path}:{i}: bad JSON: {e}"); bad += 1; continue
        errs = [f"missing {k}" for k in KEYS if k not in r]
        if not errs:
            if not str(r["text"]).strip(): errs.append("empty text")
            if r["theme"] not in THEMES: errs.append(f"theme {r['theme']!r}")
            if r["precision"] not in PREC: errs.append(f"precision {r['precision']!r}")
            if r["season"] not in SEAS: errs.append(f"season {r['season']!r}")
            if r["month"] is not None and not (isinstance(r["month"], int) and 1 <= r["month"] <= 12): errs.append("month")
            if r["day"] is not None and not (isinstance(r["day"], int) and 1 <= r["day"] <= 31): errs.append("day")
            if r["precision"] == "day" and (r["month"] is None or r["day"] is None): errs.append("precision day needs month+day")
            if r["precision"] == "month" and r["month"] is None: errs.append("precision month needs month")
            if not isinstance(r["observable"], bool) or not isinstance(r["figurative"], bool): errs.append("bool fields")
        if errs: print(f"{path}:{i}: " + "; ".join(errs)); bad += 1
print(f"{n} rows, {bad} with problems")
sys.exit(1 if bad else 0)
