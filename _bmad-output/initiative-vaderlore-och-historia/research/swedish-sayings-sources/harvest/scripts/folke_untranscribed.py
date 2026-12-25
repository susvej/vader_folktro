"""List untranscribed single-page Folke weather records with their page images.

usage: python folke_untranscribed.py <out_jsonl>
"""
import json
import sys
import time
import urllib.parse
import urllib.request

API = "https://ull.isof.se/folkeservice/api/es/documents/"
IMG = "https://www4.isof.se/Folkminnen/Svenska_sagor_filer/"
TERMS = ["väderleksmärken", "väderleksmärke", "väderlek", "väderspådom",
         "väderspådomar", "märkesdag", "märkesdagar"]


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


def main():
    out = {}
    for term in TERMS:
        for status in ("readytotranscribe", "untranscribed"):
            resp = fetch({"search": term, "transcriptionstatus": status,
                          "recordtype": "one_record", "size": 1000})
            data = resp.get("data", [])
            for h in data:
                s = h.get("_source", h)
                imgs = [m.get("source") for m in s.get("media") or []
                        if m.get("type") == "image" and m.get("source")]
                if not imgs or s.get("id") in out:
                    continue
                place = (s.get("places") or [{}])[0]
                out[s["id"]] = {
                    "id": s["id"],
                    "url": f"https://sok.folke.isof.se/records/{s['id']}",
                    "title": s.get("title"),
                    "year": (s.get("year") or "")[:4],
                    "parish": place.get("name"),
                    "province": place.get("landskap"),
                    "archive_id": (s.get("archive") or {}).get("archive_id"),
                    "status": status,
                    "licence": s.get("copyrightlicense") or "",
                    "images": [IMG + i for i in imgs],
                }
            print(term, status, len(data), file=sys.stderr)
            time.sleep(1)
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        for row in out.values():
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("records:", len(out), "images:",
          sum(len(r["images"]) for r in out.values()), file=sys.stderr)


if __name__ == "__main__":
    main()
