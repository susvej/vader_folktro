"""Download transcribed weather records from ISOF Folke (open ES API) to JSONL.

usage: python folke_harvest.py <out_dir>
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://ull.isof.se/folkeservice/api/es/documents/"
TERMS = [
    "väderleksmärken", "väderleksmärke", "väderlek", "väderspådom",
    "väderspådomar", "märkesdag", "märkesdagar", "väder",
]
WEATHER_TITLE_HINTS = ("väder", "himla", "natur", "märkesdag", "tyd", "halvår",
                       "tro", "regn", "åska", "vind", "sol", "mån", "stjärn")


def fetch(params):
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            print("retry", attempt, e, file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    raise SystemExit("failed: " + url)


def hits(resp):
    data = resp.get("data", resp.get("hits", []))
    if isinstance(data, dict):
        data = data.get("hits", [])
    for h in data:
        yield h.get("_source", h)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    records, found_by = {}, {}
    for term in TERMS:
        start, n_term = 0, 0
        while True:
            resp = fetch({"search": term, "transcriptionstatus": "published",
                          "size": 500, "from": start})
            batch = list(hits(resp))
            for s in batch:
                rid = s.get("id")
                if not rid:
                    continue
                records.setdefault(rid, s)
                found_by.setdefault(rid, []).append(term)
            n_term += len(batch)
            total = (resp.get("metadata", {}).get("total", {}) or {}).get("value", 0)
            start += len(batch)
            if not batch or start >= total:
                break
            time.sleep(1)
        print(f"{term}: {n_term} published hits", file=sys.stderr)
        time.sleep(1)

    kept = 0
    with (out / "folke-weather.jsonl").open("w", encoding="utf-8") as f:
        for rid, s in records.items():
            text = (s.get("text") or "").strip()
            if not text:
                continue
            terms = found_by[rid]
            title = s.get("title") or ""
            only_vader = terms == ["väder"]
            weather_title = any(h in title.lower() for h in WEATHER_TITLE_HINTS)
            place = (s.get("places") or [{}])[0]
            collector = [p.get("name") for p in s.get("persons") or []
                         if p.get("relation") == "collector"]
            informant = [p.get("name") for p in s.get("persons") or []
                         if p.get("relation") in ("informant", "berättare")]
            row = {
                "id": rid,
                "url": f"https://sok.folke.isof.se/records/{rid}",
                "title": title,
                "year": (s.get("year") or "")[:4],
                "parish": place.get("name"),
                "harad": place.get("harad"),
                "province": place.get("landskap"),
                "lat": (place.get("location") or {}).get("lat"),
                "lon": (place.get("location") or {}).get("lon"),
                "archive": (s.get("archive") or {}).get("archive"),
                "archive_id": (s.get("archive") or {}).get("archive_id"),
                "collector": collector,
                "informant": informant,
                "licence": s.get("copyrightlicense") or "",
                "transcription_type": s.get("transcriptiontype"),
                "transcribed_by": s.get("transcribedby"),
                "found_by_terms": terms,
                "only_bare_vader": only_vader,
                "weather_title": weather_title,
                "images": [m.get("source") for m in s.get("media") or []
                           if m.get("type") == "image"],
                "text": text,
            }
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            kept += 1
    print(f"unique published records: {len(records)}; with text: {kept}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
