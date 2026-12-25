import json, sys
from pathlib import Path
c = Path(sys.argv[1])
# Folke: joined text per record, plus source.json
recs = [json.loads(l) for l in open(c/"isof-folke-weather/folke-weather.jsonl", encoding="utf-8")]
with open(c/"isof-folke-weather/isof-folke-weather.text.txt", "w", encoding="utf-8") as f:
    for r in recs:
        f.write(f"=== record {r['id']} | {r.get('title','')} | {r.get('parish','')}, {r.get('province','')} | {r.get('year','')} | {r['url']} ===\n{(r.get('text') or '').strip()}\n\n")
json.dump(dict(id="isof-folke-weather", title="ISOF Folke, transcribed weather records (mostly IFGH Göteborg forms, 1927–1941)",
  kind="api", ref="https://ull.isof.se/folkeservice/api/es/documents/", lang="sv", script="handwriting (volunteer transcriptions)",
  pages="", engine="text", records=len(recs), sheet_row="swedish-sayings-sources rank 2 [1][5]",
  notes="Downloaded 2026-12-24 from the open Folke API (no key). folke-weather.jsonl = one record per line with id, url, place, year, collector, informant, licence, transcriber, text. Licence per record: CC BY 2.5 SE on 117 records, blank on the rest. Credit: Institutet för språk och folkminnen (ISOF) and the named volunteer transcriber. 296 core weather records, 98 found only by 'väder' with weather titles, 297 others. Script: research/swedish-sayings-sources/harvest/scripts/folke_harvest.py."),
  open(c/"isof-folke-weather/source.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
k = [json.loads(l) for l in open(c/"korp-fragelistor-weather/korp-fragelistor-weather.jsonl", encoding="utf-8")]
with open(c/"korp-fragelistor-weather/korp-fragelistor-weather.text.txt", "w", encoding="utf-8") as f:
    last = None
    for r in k:
        key = (r["topic_id"], r["document_id"], r["page"])
        if key != last:
            f.write(f"\n=== {r['topic_id']} {r['topic_name']} ({r['topic_year']}) | document {r['document_id']} | page {r['page']} ===\n"); last = key
        f.write(r["sentence"] + "\n")
json.dump(dict(id="korp-fragelistor-weather", title="Nordiska museet questionnaire answers 1926–1988, weather sentences (Språkbanken Korp corpus FRAGELISTOR)",
  kind="api", ref="https://ws.spraakbanken.gu.se/ws/korp/v8/ (corpus FRAGELISTOR)", lang="sv", script="typed transcripts, OCR'd",
  pages="", engine="text", records=len(k), sheet_row="swedish-sayings-sources rank 1 [10][12]",
  notes="Downloaded 2026-12-24 via the Korp API. Sentences that contain a weather word, from NM 72 (Kalendern och dess märkesdagar, 1943), NM 8, 21, 27, 28, 41, 212, ULMA 25, ULMA M150. One sentence per line in the jsonl, with topic, document, page, sentence id; tokens are space-separated as Korp gives them. No place attribute in the corpus. Licence CC BY 4.0; credit Nordiska museet and Språkbanken Text, DOI 10.23695/4WTF-AP88. Script: research/swedish-sayings-sources/harvest/scripts/korp_harvest.py."),
  open(c/"korp-fragelistor-weather/source.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(recs), len(k))
