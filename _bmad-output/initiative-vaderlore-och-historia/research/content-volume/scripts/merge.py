# /// script
# requires-python = ">=3.11"
# dependencies = ["rapidfuzz>=3.6"]
# ///
"""Spike 6 merge: digests/extract-*.jsonl + digests/events.jsonl ->
sayings.jsonl (attestations), unique-sayings.jsonl, counts.md, day-coverage.csv.

Run from the run folder:  uv run --no-project --with rapidfuzz python -I scripts/merge.py .
"""
import json, re, sys, unicodedata, collections, pathlib, datetime
from rapidfuzz import fuzz
from rapidfuzz.process import cdist
import numpy as np

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
DIG = ROOT / "digests"

# ---------------------------------------------------------------- load
rows = []
for p in sorted(DIG.glob("extract-*.jsonl")) + [DIG / "events.jsonl"]:
    if not p.exists():
        continue
    for i, line in enumerate(p.open(encoding="utf8"), 1):
        if line.strip():
            try:
                r = json.loads(line)
            except Exception:
                print(f"skip bad json {p.name}:{i}", file=sys.stderr); continue
            r["_file"] = p.name
            rows.append(r)

SOURCE_LANG_FIX = {}
OLD_STYLE_SOURCES = {"bondepraktikan-1662": "Julian (Sweden 1662: +10 days to Gregorian)",
                     "hellmann-bauernpraktik-1508": "Julian (1508 print: +9/+10 days to Gregorian)"}

# ---------------------------------------------------------------- normalise
def clean(t: str) -> str:
    t = t.replace("ſ", "s").replace("*", "").replace("\u00ad", "")
    t = re.sub(r"(\w)- / (\w)", r"\1\2", t)          # end-of-line hyphen
    t = re.sub(r"(\w)-\s+(\w)", r"\1\2", t) if False else t
    t = t.replace(" / ", " ")
    return re.sub(r"\s+", " ", t).strip()

SV_SPELL = [(r"hv", "v"), (r"fv", "v"), (r"w", "v"), (r"qv", "kv"), (r"q", "k"), (r"dh", "d"), (r"gh", "g"),
            (r"th", "t"), (r"ck", "k"), (r"ä", "e"), (r"æ", "e"), (r"aa", "å"), (r"z", "s"), (r"ph", "f"), (r"c", "k")]
DE_SPELL = [(r"th", "t"), (r"ä", "e"), (r"ae", "e"), (r"ö", "o"), (r"oe", "o"), (r"ü", "u"), (r"ue", "u"), (r"ß", "ss"),
            (r"dt", "t"), (r"y", "i"), (r"c", "k"), (r"ck", "k")]
NL_SPELL = [(r"ij", "y"), (r"ae", "a"), (r"oo", "o"), (r"ee", "e"), (r"uy", "ui"), (r"gh", "g"), (r"ck", "k"), (r"c", "k")]
DA_SPELL = [(r"aa", "å"), (r"æ", "e"), (r"ø", "o"), (r"w", "v"), (r"ck", "k"), (r"c", "k"), (r"q", "k"), (r"x", "ks")]
SPELL = {"sv": SV_SPELL, "de": DE_SPELL, "nl": NL_SPELL, "da": DA_SPELL, "no": DA_SPELL}

def key(t: str, lang: str) -> str:
    t = clean(t).lower()
    t = re.sub(r"\[\?\]", " ", t)
    t = re.sub(r"[^\w\s]", " ", t)
    for a, b in SPELL.get(lang, []):
        t = re.sub(a, b, t)
    t = re.sub(r"(\w)\1+", r"\1", t)                  # collapse doubled letters
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", t).strip()

for n, r in enumerate(rows):
    r["id"] = f"a{n:05d}"
    r["text_norm"] = clean(str(r.get("text", "")))
    r["lang"] = (r.get("lang") or "").lower().strip() or "und"
    r["_key"] = key(r["text"], r["lang"])
    r["calendar_flag"] = ""
    # printed-page fixes found in image spot-checks (2026-12-24)
    if r["source"] == "hildebrandsson-1883" and isinstance(r.get("page"), int):
        r["label"] = str(r["page"] - 106)          # article p.1 = canvas 107 (sources.toml)
    if r["source"] == "reinsberg-1864":
        r["note"] = ((r.get("note") or "") + "; label from host metadata is unreliable (canvas 153 = printed 140); cite canvas N").lstrip("; ")
    note = (r.get("note") or "")
    m_j = re.search(r"julian[^;,.]*", note, re.I)
    if r.get("month") or r.get("precision") == "movable":
        if m_j:
            r["calendar_flag"] = m_j.group(0).strip()
        elif re.search(r"old style|\bO\.\s?S\.|gamla stil", note + " " + r["text_norm"]):
            r["calendar_flag"] = "Old Style noted in source"
    # language groups: dialect codes counted under their language
    r["lang_group"] = {"nds": "de", "gsw": "de", "ksh": "de", "sco": "en", "vec": "it", "lmo": "it"}.get(r["lang"], r["lang"])
    # exclusions: not weather
    r["excluded"] = ""
    if note.lower().startswith("not weather"):
        r["excluded"] = "marked not weather by extractor"
    if "PHENOLOGY-CALENDAR" in note:
        r["excluded"] = "flower calendar, not weather"
    # precision sanity
    if r.get("precision") == "day" and not (r.get("month") and r.get("day")):
        r["precision"] = "month" if r.get("month") else "none"
    if r.get("precision") in ("month",) and not r.get("month"):
        r["precision"] = "none"

# ---------------------------------------------------------------- unique sayings (within language)
parent = list(range(len(rows)))
def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]; i = parent[i]
    return i
def union(a, b):
    a, b = find(a), find(b)
    if a != b: parent[max(a, b)] = min(a, b)

bylang = collections.defaultdict(list)
for i, r in enumerate(rows):
    if r.get("strand") == "saying" and len(r["_key"]) >= 6 and not r["excluded"]:
        bylang[r["lang_group"]].append(i)

# exact key first
seen = {}
for i, r in enumerate(rows):
    if r.get("strand") != "saying" or r["excluded"]: continue
    k = (r["lang_group"], r["_key"])
    if k in seen: union(seen[k], i)
    else: seen[k] = i

for lang, idx in bylang.items():
    keys = [rows[i]["_key"] for i in idx]
    if len(idx) < 2: continue
    for start in range(0, len(idx), 2000):
        block = keys[start:start + 2000]
        m = cdist(block, keys, scorer=fuzz.ratio, score_cutoff=84, dtype=np.uint8, workers=-1)
        a, b = np.nonzero(m)
        for x, y in zip(a, b):
            i, j = idx[start + x], idx[y]
            if i < j:
                # guard: very short sayings need near-identity
                if min(len(keys[start + x]), len(keys[y])) < 25 and m[x, y] < 92: continue
                # guard: dated sayings must share the anchor
                ri, rj = rows[i], rows[j]
                if ri.get("month") and rj.get("month") and (ri.get("month"), ri.get("day")) != (rj.get("month"), rj.get("day")):
                    continue
                union(i, j)

groups = collections.defaultdict(list)
for i, r in enumerate(rows):
    if r.get("strand") == "saying" and not r["excluded"]:
        groups[find(i)].append(i)
uid_of = {}
for n, (root, members) in enumerate(sorted(groups.items(), key=lambda kv: kv[0])):
    for i in members: uid_of[i] = f"u{n:05d}"

# ---------------------------------------------------------------- motifs (across languages) from glosses
def gkey(g):
    g = (g or "").lower()
    g = re.sub(r"[^\w\s]", " ", g)
    stop = set("the a an if it is on of to in will be there then and or that this when day weather".split())
    return " ".join(w for w in g.split() if w not in stop)

reps = {}
for i, u in uid_of.items():
    reps.setdefault(u, i)
ulist = sorted(reps)
uparent = {u: u for u in ulist}
def ufind(u):
    while uparent[u] != u:
        uparent[u] = uparent[uparent[u]]; u = uparent[u]
    return u
def uunion(a, b):
    a, b = ufind(a), ufind(b)
    if a != b: uparent[max(a, b)] = min(a, b)

def anchor(r):
    if r.get("precision") == "day": return f"d{r['month']:02d}-{r['day']:02d}"
    if r.get("precision") == "movable": return "mv:" + key(r.get("feast", ""), "en")[:12]
    if r.get("precision") == "month": return f"m{r['month']:02d}"
    if r.get("precision") == "season": return "s:" + (r.get("season") or "")
    return "none"

byanchor = collections.defaultdict(list)
for u in ulist:
    byanchor[anchor(rows[reps[u]])].append(u)
for anc, us in byanchor.items():
    if len(us) < 2: continue
    gl = [gkey(rows[reps[u]].get("gloss")) for u in us]
    tk = [rows[reps[u]]["_key"] for u in us]
    lg = [rows[reps[u]]["lang_group"] for u in us]
    kind = anc[0] if anc != "none" else "n"          # d=day, m=month/movable(mv), s=season, n=none
    if anc.startswith("mv:"): kind = "d"
    scorer, cut = (fuzz.token_set_ratio, 88) if kind == "d" else ((fuzz.token_set_ratio, 85) if kind in "ms" else (fuzz.token_sort_ratio, 88))
    for start in range(0, len(us), 2000):
        m = cdist(gl[start:start + 2000], gl, scorer=scorer, score_cutoff=cut, dtype=np.uint8, workers=-1)
        a, b = np.nonzero(m)
        for x, y in zip(a, b):
            if start + x < y and min(len(gl[start + x]), len(gl[y])) >= 12:
                if kind in "ms" and fuzz.token_sort_ratio(gl[start + x], gl[y]) < 75: continue
                uunion(us[start + x], us[y])
        if kind == "d":   # same day, same language: text set-similarity also counts
            m2 = cdist(tk[start:start + 2000], tk, scorer=fuzz.token_set_ratio, score_cutoff=80, dtype=np.uint8, workers=-1)
            a, b = np.nonzero(m2)
            for x, y in zip(a, b):
                if start + x < y and lg[start + x] == lg[y] and min(len(tk[start + x]), len(tk[y])) >= 20:
                    uunion(us[start + x], us[y])
motif_of = {}
mroots = sorted({ufind(u) for u in ulist})
mid = {r: f"m{n:05d}" for n, r in enumerate(mroots)}
for u in ulist: motif_of[u] = mid[ufind(u)]

# unique saying = same motif within one language (variant groups by text are always inside one)
variant_of = dict(uid_of)
ukey = {}
for i, v in variant_of.items():
    k = (motif_of[v], rows[i]["lang_group"])
    ukey.setdefault(k, f"u{len(ukey):05d}")
    uid_of[i] = ukey[k]
motif_by_variant = motif_of
motif_of = {u: k[0] for k, u in ukey.items()}
reps = {}
for i, u in sorted(uid_of.items()):
    reps.setdefault(u, i)
ulist = sorted(reps)

# ---------------------------------------------------------------- write attestations
out_rows = []
for i, r in enumerate(rows):
    r2 = {k: v for k, v in r.items() if not k.startswith("_")}
    r2["variant_id"] = variant_of.get(i, "")
    r2["unique_id"] = uid_of.get(i, "")
    r2["motif_id"] = motif_of.get(uid_of.get(i, ""), "")
    r2["digest_file"] = r["_file"]
    out_rows.append(r2)
with (ROOT / "sayings.jsonl").open("w", encoding="utf8") as f:
    for r in out_rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")

# unique sayings
U = []
for u in ulist:
    mem = [i for i, x in uid_of.items() if x == u]
    rep = rows[reps[u]]
    dated = [rows[i] for i in mem if rows[i].get("precision") in ("day", "movable", "month", "season")]
    best = min(dated or [rep], key=lambda r: ["day", "movable", "month", "season", "none"].index(r.get("precision") or "none"))
    U.append({"unique_id": u, "motif_id": motif_of[u], "lang": rep["lang_group"], "text": rep["text_norm"], "gloss": rep.get("gloss", ""),
              "theme": rep.get("theme", ""), "figurative": all(rows[i].get("figurative") for i in mem),
              "observable": any(rows[i].get("observable") for i in mem),
              "precision": best.get("precision") or "none", "month": best.get("month"), "day": best.get("day"),
              "season": best.get("season", ""), "feast": best.get("feast", ""),
              "calendar_flag": next((rows[i]["calendar_flag"] for i in mem if rows[i]["calendar_flag"]), ""),
              "n_attestations": len(mem), "sources": sorted({rows[i]["source"] for i in mem}),
              "attestations": [rows[i]["id"] for i in mem]})
with (ROOT / "unique-sayings.jsonl").open("w", encoding="utf8") as f:
    for u in U: f.write(json.dumps(u, ensure_ascii=False) + "\n")

# ---------------------------------------------------------------- counts
L = []
def table(header, data):
    L.append("| " + " | ".join(header) + " |"); L.append("|" + "---|" * len(header))
    for row in data: L.append("| " + " | ".join(str(x) for x in row) + " |")
    L.append("")

S = [r for r in rows if r.get("strand") == "saying" and not r["excluded"]]
Sw = [r for r in S if not r.get("figurative")]
Uw = [u for u in U if not u["figurative"]]
motifs_w = {u["motif_id"] for u in Uw}
EV = [r for r in rows if r.get("strand") == "event"]
L.append(f"# Spike 6 counts (generated {datetime.date.today()} by scripts/merge.py)\n")
L.append("## Totals\n")
table(["measure", "weather sayings", "figurative (weather as metaphor)", "all"], [
    ["attestations (rows)", len(Sw), len(S) - len(Sw), len(S)],
    ["text variants (near-identical wording within a language; upper bound)", len({variant_of[i] for i, r in enumerate(rows) if i in variant_of and not r.get("figurative")}), "", len(set(variant_of.values()))],
    ["unique sayings (variants grouped within a language)", len(Uw), len(U) - len(Uw), len(U)],
    ["motifs (same idea across languages)", len(motifs_w), "", len({u['motif_id'] for u in U})],
    ["events (history seeds, all verdicts)", "", "", len(EV)]])

LANGN = {"sv": "Swedish", "en": "English", "de": "German", "nl": "Dutch", "da": "Danish", "no": "Norwegian", "fr": "French",
         "la": "Latin", "et": "Estonian", "pl": "Polish", "fi": "Finnish", "is": "Icelandic", "it": "Italian",
         "es": "Spanish", "oc": "Occitan", "eu": "Basque", "grc": "Ancient Greek", "hi": "Hindi", "pt": "Portuguese", "ca": "Catalan", "sc": "Sardinian", "csb": "Kashubian", "fur": "Friulian", "rm": "Romansh", "br": "Breton", "cy": "Welsh", "ga": "Irish", "gd": "Scottish Gaelic", "zun": "Zuni"}
L.append("## By language (weather sayings, figurative excluded)\n")
cA = collections.Counter(r["lang_group"] for r in Sw); cU = collections.Counter(u["lang"] for u in Uw)
cD = collections.Counter(u["lang"] for u in Uw if u["precision"] != "none")
table(["language", "attestations", "unique", "unique dated"], [[f"{LANGN.get(k, k)} ({k})", cA[k], cU[k], cD[k]] for k, _ in cU.most_common()] +
      [["**Swedish vs others**", f"{cA['sv']} / {sum(cA.values()) - cA['sv']}", f"{cU['sv']} / {sum(cU.values()) - cU['sv']}", f"{cD['sv']} / {sum(cD.values()) - cD['sv']}"]])

L.append("## By source (weather sayings, figurative excluded)\n")
cs = collections.Counter(r["source"] for r in Sw); csf = collections.Counter(r["source"] for r in S if r.get("figurative"))
csd = collections.Counter(r["source"] for r in Sw if r.get("precision") != "none")
cso = collections.Counter(r["source"] for r in Sw if r.get("observable"))
uniq_only = collections.Counter()
for u in Uw:
    if len(u["sources"]) == 1: uniq_only[u["sources"][0]] += 1
table(["source", "attestations", "dated", "observable", "unique sayings found only here", "figurative (extra)"],
      [[k, v, csd[k], cso[k], uniq_only[k], csf[k]] for k, v in cs.most_common()])

L.append("## By theme (unique weather sayings)\n")
ct = collections.Counter(u["theme"] for u in Uw)
table(["theme", "unique", "of which dated"], [[k, v, sum(1 for u in Uw if u["theme"] == k and u["precision"] != "none")] for k, v in ct.most_common()])

L.append("## Precision (unique weather sayings)\n")
cp = collections.Counter(u["precision"] for u in Uw)
table(["precision", "unique sayings", "observable"], [[p, cp[p], sum(1 for u in Uw if u["precision"] == p and u["observable"])] for p in ["day", "movable", "month", "season", "none"]])

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SEASON_MONTHS = {"winter": (12, 1, 2), "spring": (3, 4, 5), "summer": (6, 7, 8), "autumn": (9, 10, 11)}
def month_table(items, strand):
    data = []
    for m in range(1, 13):
        d = sum(1 for x in items if x["precision"] == "day" and x["month"] == m)
        mo = sum(1 for x in items if x["precision"] == "month" and x["month"] == m)
        days = len({x["day"] for x in items if x["precision"] == "day" and x["month"] == m})
        se = sum(1 for x in items if x["precision"] == "season" and m in SEASON_MONTHS.get(x.get("season") or "", ()))
        data.append([MON[m - 1], d, days, mo, se])
    return data

L.append("## Dated subset by month × precision (unique weather sayings, strand: sayings)\n")
L.append("`day` = sayings tied to a fixed day; `distinct days` = calendar days in that month with at least one; `season` counts a season saying in each of its three months (so the column doesn't sum). Movable feasts (Easter-based, weekday-based) have no fixed month and are counted below.\n")
table(["month", "day", "distinct days", "month", "season (shared)"], month_table(Uw, "saying"))
mv = collections.Counter(key(u["feast"], "en") or "?" for u in Uw if u["precision"] == "movable")
L.append(f"Movable-feast sayings (unique): **{sum(mv.values())}**. Top feasts: " + ", ".join(f"{k} {v}" for k, v in mv.most_common(12)) + "\n")

L.append("## Dated subset by month × precision (strand: events, all verdicts)\n")
EVd = [{"precision": r["precision"], "month": r.get("month"), "day": r.get("day"), "season": r.get("season", "")} for r in EV]
table(["month", "day", "distinct days", "month", "season (shared)"], month_table(EVd, "event"))
okv = [r for r in EV if re.search(r"verdict: (confirmed|revised)", r["note"])]
L.append(f"Events: {len(EV)} rows; signed-off (confirmed or revised): {len(okv)}; of those dated to a day: {sum(1 for r in okv if r['precision']=='day')}.\n")

# day coverage
daymap = collections.defaultdict(list)
for u in Uw:
    if u["precision"] == "day": daymap[(u["month"], u["day"])].append(u)
for r in okv:
    if r["precision"] == "day": daymap[(r["month"], r["day"])].append({"unique_id": "event", "lang": "en"})
alld = [(datetime.date(2001, 1, 1) + datetime.timedelta(n)) for n in range(365)]
covered = [d for d in alld if (d.month, d.day) in daymap]
sv_cov = [d for d in alld if any(u.get("lang") == "sv" for u in daymap.get((d.month, d.day), []))]
def within(d, k):
    for o in range(-k, k + 1):
        e = d + datetime.timedelta(o)
        if (e.month, e.day) in daymap: return True
    return False
w3 = [d for d in alld if within(d, 3)]
L.append("## Day coverage (365-day year, 29 Feb ignored)\n")
table(["measure", "days"], [
    ["calendar days with ≥1 day-dated unique weather saying or signed-off event", len(covered)],
    ["  of which with a Swedish saying", len(sv_cov)],
    ["days with ≥1 day-dated item within ±3 days", len(w3)],
    ["days with ≥3 day-dated unique sayings", sum(1 for d in alld if len(daymap.get((d.month, d.day), [])) >= 3)]])
gaps, run = [], []
for d in alld:
    if (d.month, d.day) in daymap:
        if len(run) >= 7: gaps.append((run[0], run[-1], len(run)))
        run = []
    else: run.append(d)
if len(run) >= 7: gaps.append((run[0], run[-1], len(run)))
L.append("Runs of 7+ consecutive days with no day-dated item: " + ("; ".join(f"{a:%d %b}–{b:%d %b} ({n})" for a, b, n in gaps) or "none") + "\n")

with (ROOT / "day-coverage.csv").open("w", encoding="utf8") as f:
    f.write("date,month,day,n_unique_day_sayings,n_swedish,languages,example_unique_ids\n")
    for d in alld:
        us = daymap.get((d.month, d.day), [])
        f.write(f"{d:%m-%d},{d.month},{d.day},{len(us)},{sum(1 for u in us if u.get('lang')=='sv')},"
                f"{'|'.join(sorted({u.get('lang','') for u in us}))},{'|'.join(u['unique_id'] for u in us[:5])}\n")

(ROOT / "counts.md").write_text("\n".join(L), encoding="utf8")
print(f"rows {len(rows)} sayings {len(S)} weather {len(Sw)} unique {len(Uw)} motifs {len(motifs_w)} days {len(covered)}")
