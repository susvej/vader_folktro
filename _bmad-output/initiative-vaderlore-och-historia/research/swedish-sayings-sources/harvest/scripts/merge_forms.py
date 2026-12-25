import json, sys, shutil
from pathlib import Path
H, C = Path(sys.argv[1]), Path(sys.argv[2])
out = C/"isof-ifgh-forms"; (out/"records").mkdir(parents=True, exist_ok=True)
forms = {json.loads(l)["id"]: json.loads(l) for l in open(H/"forms.jsonl", encoding="utf-8")}
says, seen, dup = [], set(), 0
for b in range(1,5):
    for l in open(H/f"sayings-batch{b}.jsonl", encoding="utf-8"):
        if not l.strip(): continue
        r = json.loads(l); r["record_id"] = str(r["record_id"])
        key = (r["saying"].strip(), r.get("parish"))
        r["duplicate_scan"] = key in seen; dup += r["duplicate_scan"]; seen.add(key)
        r["url"] = forms.get(r["record_id"], {}).get("url")
        says.append(r)
with open(out/"sayings.jsonl","w",encoding="utf-8") as f:
    for r in says: f.write(json.dumps(r, ensure_ascii=False)+"\n")
texts = sorted((H/"text").glob("*.txt"))
with open(out/"isof-ifgh-forms.text.txt","w",encoding="utf-8") as f:
    for t in texts:
        shutil.copy(t, out/"records"/t.name)
        f.write(f"=== record {t.stem} ===\n{t.read_text(encoding='utf-8').strip()}\n\n")
missing = [i for i in forms if not (H/"text"/f"{i}.txt").exists()]
json.dump(dict(id="isof-ifgh-forms", title="ISOF untranscribed weather forms (IFGH, VFF, LiU; 1927–1940s), read from the page images by Claude",
  kind="api", ref="https://ull.isof.se/folkeservice/api/es/documents/ (transcriptionstatus untranscribed/readytotranscribe)", lang="sv",
  script="handwriting", pages="", engine="claude-vision", records=len(texts), sayings=len(says), sayings_duplicate_scan=dup,
  sheet_row="swedish-sayings-sources, not yet measured [1][4]",
  notes="Read 2026-12-24 by Claude (no Gemini) from ISOF's public page JPEGs. records/<id>.txt = diplomatic transcription with the form header; [?] = unreadable, word[?] = doubtful. sayings.jsonl = one weather saying per line (record_id, image, item, saying, date_or_day, parish, province, year, uncertain, duplicate_scan, url). duplicate_scan=true marks a repeat of the same saying and parish, usually a second scan of the same page: skip it when counting. Place and year follow Folke; where the form header disagrees, the record file says so. Many records linked to weather titles hold other topics and give no sayings. Not checked by a human. Credit: Institutet för språk och folkminnen (ISOF). Scripts: research/swedish-sayings-sources/harvest/scripts/."),
  open(out/"source.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(texts), "records;", len(says), "sayings;", dup, "duplicate_scan;", sum(1 for r in says if r.get("uncertain")), "uncertain; missing:", missing)
