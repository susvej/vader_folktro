"""Download weather-word sentences from Språkbanken Korp corpus FRAGELISTOR
(Nordiska museet questionnaire answers, CC BY 4.0) for chosen questionnaires.

usage: python korp_harvest.py <out_dir>
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://ws.spraakbanken.gu.se/ws/korp/v8/"
TOPICS = ["Nm_072", "Nm_008", "Nm_021", "Nm_027", "Nm_028", "Nm_041",
          "Nm_212", "ULMA_25", "ULMA_M_150"]
WORDS = ("regn|regnar|regnet|regnade|regnväder|regna|oväder|väder|vädret|"
         "väderlek|väderleken|storm|stormar|åska|åskan|åskväder|snö|snön|snöar|"
         "frost|frosten|kallt|kall|köld|vackert|vacker|blåst|blåsa|blåser|torka|"
         "torrt|vått|blida|töväder|tö|dimma|dimman|mulet|solsken|vind|vinden|"
         "regnbåge|regnbågen|hagel")
STRUCTS = ("topic_topic_id,topic_topic_name,topic_year,text_document_id,"
           "page_n,sentence_id")
BATCH = 500


def call(endpoint, params):
    url = API + endpoint + "?" + urllib.parse.urlencode(params)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=300) as r:
                body = r.read().decode("utf-8")
            if body.strip():
                data = json.loads(body)
                if "ERROR" not in data:
                    return data
                print("korp error", data["ERROR"], file=sys.stderr)
        except Exception as e:  # noqa: BLE001
            print("retry", attempt, e, file=sys.stderr)
        time.sleep(10 * (attempt + 1))
    raise SystemExit("failed: " + url)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    seen = set()
    path = out / "korp-fragelistor-weather.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for topic in TOPICS:
            cqp = f'[word = "{WORDS}" %c & _.topic_topic_id = "{topic}"]'
            start, total, kept = 0, None, 0
            while total is None or start < total:
                data = call("query", {
                    "corpus": "FRAGELISTOR", "cqp": cqp,
                    "start": start, "end": start + BATCH - 1,
                    "default_context": "1 sentence", "show_struct": STRUCTS,
                })
                total = data.get("hits", 0)
                kwic = data.get("kwic", [])
                if not kwic:
                    break
                for k in kwic:
                    st = k.get("structs", {})
                    sid = (st.get("text_document_id"), st.get("page_n"),
                           st.get("sentence_id"))
                    if sid in seen:
                        continue
                    seen.add(sid)
                    toks = k.get("tokens", [])
                    m = k.get("match", {})
                    row = {
                        "topic_id": st.get("topic_topic_id"),
                        "topic_name": st.get("topic_topic_name"),
                        "topic_year": st.get("topic_year"),
                        "document_id": st.get("text_document_id"),
                        "page": st.get("page_n"),
                        "sentence_id": st.get("sentence_id"),
                        "match_word": " ".join(t["word"] for t in
                                               toks[m.get("start", 0):m.get("end", 0)]),
                        "sentence": " ".join(t["word"] for t in toks),
                    }
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    kept += 1
                start += BATCH
                time.sleep(2)
            print(f"{topic}: {total} hits, {kept} new sentences", file=sys.stderr)
    print("done:", len(seen), "sentences", file=sys.stderr)


if __name__ == "__main__":
    main()
