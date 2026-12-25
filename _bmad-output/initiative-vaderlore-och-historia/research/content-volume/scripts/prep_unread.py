"""Story 3.4: cut the three unread pools into extractor slices under imports/filtered/.

    uv run --no-project python -I scripts/prep_unread.py <repo root> <run folder>

* folke-c-<n>.jsonl -- the Folke records spike 6 did not read: found only by the bare word
  "väder" and with no weather title (only_bare_vader and not weather_title), in corpus
  order; a slice ends before the record that would take it past 150 kB of text. Each has a
  reading view folke-c-<n>.txt: a "### RECORD" header line per record, then its text line
  by line (a line over 1,200 characters is wrapped, continuations marked "↪ ").
* korp-c-<n>.jsonl -- the Korp sentences the spike 6 pre-filter rejected (sentence_id not
  in korp-a/korp-b), in corpus order, 8 slices of equal size. Reading view korp-c-<n>.txt:
  one sentence per line, "<corpus index> | <record> | <year> | <sentence>", over the
  slice's corpus range; sentences spike 6 already read are shown for context, marked
  "[done]".
* wander0X.taken.txt -- per Wander volume, the rows already extracted (spike 6 digests
  extract-wander-*.jsonl), each located in the filtered file where it can be found
  (line, headword, entry number), so that extractors of the commentary never take one
  twice; and wander-slices.txt, the line ranges of the 8 Wander slices (cut at headwords).

Reads corpus/ and the digests; writes only under imports/filtered/.
"""
import json, re, sys, pathlib, collections, unicodedata

REPO = pathlib.Path(sys.argv[1])
RUN = pathlib.Path(sys.argv[2])
OUT = RUN / "imports" / "filtered"
CORPUS = REPO / "corpus"

FOLKE_KEYS = ["id", "url", "title", "year", "parish", "harad", "province", "archive", "archive_id", "collector",
              "informant", "licence", "transcription_type", "only_bare_vader", "weather_title", "text"]


def jl(path):
    with open(path, encoding="utf8") as f:
        return [json.loads(l) for l in f if l.strip()]


def write_jl(path, rows):
    with open(path, "w", encoding="utf8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- Folke
records = jl(CORPUS / "isof-folke-weather" / "folke-weather.jsonl")
read_before = {r["id"] for name in ("folke-a.jsonl", "folke-b.jsonl") for r in jl(OUT / name)}
unread = [r for r in records if r.get("only_bare_vader") and not r.get("weather_title")]
assert not read_before & {r["id"] for r in unread}, "an unread record was read before"
slices, cur, size = [], [], 0
for r in unread:   # a slice ends before the record that would take it past 150 kB
    n_text = len(r.get("text") or "")
    if cur and size + n_text > 150_000:
        slices.append(cur); cur, size = [], 0
    cur.append({k: r.get(k) for k in FOLKE_KEYS})
    size += n_text
if cur:
    slices.append(cur)
def wrap(line, width=1200):
    out = []
    while len(line) > width:
        cut = line.rfind(" ", 0, width)
        cut = cut if cut > 2 else width  # no space past the "↪ " mark: cut at width
        out.append(line[:cut]); line = "↪ " + line[cut:].lstrip()
    return out + [line]


for n, s in enumerate(slices, 1):
    write_jl(OUT / f"folke-c-{n}.jsonl", s)
    view = []
    for r in s:
        place = ", ".join(x for x in (r.get("parish"), r.get("province")) if x)
        view.append(f"### RECORD {r['id']} | title: {r.get('title') or ''} | year: {r.get('year') or ''} | "
                    f"place: {place} | licence: {r.get('licence') or ''}")
        for line in re.split(r"\r?\n", r.get("text") or ""):
            view += wrap(line)
        view.append("")
    (OUT / f"folke-c-{n}.txt").write_text("\n".join(view) + "\n", encoding="utf8")
print(f"folke: {len(records)} records, {len(read_before)} read in spike 6, {len(unread)} unread -> "
      f"{len(slices)} slices ({', '.join(str(len(s)) for s in slices)} records; "
      f"{', '.join(str(sum(len(r['text'] or '') for r in s) // 1000) + ' kB' for s in slices)})")

# ---------------------------------------------------------------- Korp
sents = jl(CORPUS / "korp-fragelistor-weather" / "korp-fragelistor-weather.jsonl")
kept = {r["sentence_id"] for name in ("korp-a.jsonl", "korp-b.jsonl") for r in jl(OUT / name)}
rejected = [r for r in sents if r["sentence_id"] not in kept]
K = 8
step = -(-len(rejected) // K)
pos = {r["sentence_id"]: i for i, r in enumerate(sents)}
for n in range(K):
    part = rejected[n * step:(n + 1) * step]
    write_jl(OUT / f"korp-c-{n + 1}.jsonl", part)
    a, b = pos[part[0]["sentence_id"]], pos[part[-1]["sentence_id"]]
    view = []
    for i in range(a, b + 1):
        r = sents[i]
        rec = f"{r['topic_id']}|{r['document_id']}|{r['page']}|{r['sentence_id']}"
        mark = "[done] " if r["sentence_id"] in kept else ""
        view.append(f"{i} | {rec} | {r.get('topic_year') or ''} | {mark}{r['sentence']}")
    (OUT / f"korp-c-{n + 1}.txt").write_text("\n".join(view) + "\n", encoding="utf8")
print(f"korp: {len(sents)} sentences, {len(kept)} passed the spike 6 pre-filter, {len(rejected)} rejected -> "
      f"{K} slices of up to {step}")

# ---------------------------------------------------------------- Wander
VOLS = {"wander-1867-v1": "wander01_1867", "wander-1870-v2": "wander02_1870", "wander-1873-v3": "wander03_1873",
        "wander-1876-v4": "wander04_1876", "wander-1880-v5": "wander05_1880"}


def fix(t):
    if "Ã" in t or "Â" in t:   # some spike 6 rows hold UTF-8 read as Latin-1
        for codec in ("cp1252", "latin-1"):
            try:
                return t.encode(codec).decode("utf8")
            except (UnicodeEncodeError, UnicodeDecodeError):
                pass
    return t


def norm(t):
    t = unicodedata.normalize("NFKD", fix(t).lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", t.replace("ſ", "s"))


taken = collections.defaultdict(list)
for p in sorted((RUN / "digests").glob("extract-wander-*.jsonl")):
    for r in jl(p):
        taken[r["source"]].append((p.name, r))

slice_lines = []
for source, stem in VOLS.items():
    lines = (OUT / f"{stem}.f.txt").read_text(encoding="utf8").splitlines()
    head, entry, info = "", "", []
    for i, line in enumerate(lines, 1):
        m = re.match(r"^##### HEADWORD (.*?)\s+\[", line)
        if m:
            head, entry = m.group(1).rstrip("."), ""
        e = re.match(r"^(\d+)\s", line)
        if e:
            entry = e.group(1)
        info.append((i, head, entry, norm(line)))
    out = [f"# Rows already extracted from {stem}.f.txt in spike 6 (source {source}); do not take these again.",
           "# line | headword | entry | page | digest | text (as extracted)"]
    located = 0
    for name, r in taken[source]:
        key = norm(r["text"])[:40]
        hit = next((x for x in info if key and key in x[3]), None) if len(key) >= 8 else None
        if hit:
            located += 1
            out.append(f"{hit[0]} | {hit[1]} | {hit[2] or '-'} | {r['page']} | {name} | {fix(r['text'])}")
        else:
            out.append(f"? | | | {r['page']} | {name} | {fix(r['text'])}")
    out[2:] = sorted(out[2:], key=lambda s: (s.startswith("?"), int(s.split(" | ")[0]) if not s.startswith("?") else 0))
    (OUT / f"{stem}.taken.txt").write_text("\n".join(out) + "\n", encoding="utf8")
    # slices: one per volume, two for the long volumes 3, 4 and 5, cut at the headword nearest the middle
    heads = [i for i, line in enumerate(lines, 1) if line.startswith("##### HEADWORD")]
    if len(lines) > 2500:
        mid = min(heads, key=lambda h: abs(h - len(lines) / 2))
        slice_lines += [(stem, 1, mid - 1), (stem, mid, len(lines))]
    else:
        slice_lines.append((stem, 1, len(lines)))
    print(f"wander {stem}: {len(lines)} lines, {len(taken[source])} rows taken, {located} located in the file")
(OUT / "wander-slices.txt").write_text(
    "".join(f"{stem}.f.txt lines {a}-{b}\n" for stem, a, b in slice_lines), encoding="utf8")
print("wander slices: " + "; ".join(f"{s} {a}-{b}" for s, a, b in slice_lines))
