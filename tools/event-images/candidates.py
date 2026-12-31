"""Image candidates for every event, and a page where the owner picks one (story 6.5).

    uv run --with httpx python tools/event-images/candidates.py OUT_DIR

Writes OUT_DIR/candidates.json and OUT_DIR/pick.html. OUT_DIR/hints.json, if present, adds
searches and chooses the first suggestion. Only freely licensed files are
offered: public domain, CC0, CC BY, CC BY-SA and GFDL.
"""
import html, json, re, sys, time, urllib.parse
from pathlib import Path

import httpx
from rdflib import Graph, Namespace, RDFS
from rdflib.namespace import DCTERMS

ROOT = Path(__file__).resolve().parents[2]
V = Namespace("https://example.org/vaderlore/")
HEADERS = {"User-Agent": "vaderlore-images/1.0"}
FREE = re.compile(r"(?i)^(public domain|pd|cc0|cc by(-sa)? [\d.]+|gfdl|no restrictions)")
SKIP = re.compile(r"(?i)flag|logo|icon|locator|\bmap\b|_map|map_|karta|coat[ _]of[ _]arms|signature|commons-|wiki|"
                  r"symbol|\.svg|\.ogg|\.webm|\.pdf|\.gif|\.djvu|question|edit-|graph|chart|diagram")
PAINTED = re.compile(r"(?i)painting|oil on|engraving|lithograph|woodcut|drawing|sketch|illustrat|målning")
EXTRA = {"1872-zanzibarcyklonen": [{
    "title": "Effects of the Hurricane at Zanzibar (Lieut. Henn, Illustrated London News, 1 June 1872)",
    "thumb": None, "url": "https://www.pdavis.nl/jpg/Storm.jpg", "page": "https://www.pdavis.nl/Storm.htm", "licence": "Public domain",
    "artist": "Lieutenant Henn, Livingstone expedition", "description": "Sketch published 1872"}]}


def events():
    g = Graph()
    for folder in ("events", "sources"):
        for path in (ROOT / "graph" / folder).glob("*.ttl"):
            g.parse(path)
    out = []
    for event in g.subjects(predicate=V.hasDatePrecision):
        labels = {x.language: str(x) for x in g.objects(event, RDFS.label)}
        urls = [str(u) for s in g.objects(event, DCTERMS.source) for u in g.objects(s, DCTERMS.source)]
        date = str(g.value(event, V.hasDate))
        out.append({"slug": str(event).rsplit("/", 1)[-1], "sv": labels.get("sv"), "en": labels.get("en"),
                    "date": date, "year": int(re.match(r"-?\d+", date)[0]), "urls": sorted(urls)})
    return sorted(out, key=lambda e: (e["year"], e["date"]))


def get(client, host, params):
    for wait in (2, 30, 90, 180):
        time.sleep(wait)
        r = client.get(f"https://{host}/w/api.php", params=params | {"action": "query", "format": "json"})
        if r.status_code != 429:
            r.raise_for_status()
            data = r.json()
            # a busy search answers 200 with an error: not the same as finding nothing
            if "error" not in data:
                return data
    raise RuntimeError(f"{host} keeps refusing: {r.status_code} {r.text[:200]}")


INFO = {"prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 330}


def plain(meta, key, length=200):
    value = re.sub(r"<[^>]+>", " ", str(meta.get(key, {}).get("value", "")))
    return re.sub(r"\s+", " ", html.unescape(value)).strip()[:length]


def files(data):
    """Freely licensed pictures in an imageinfo answer."""
    for page in sorted(data.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        info = (page.get("imageinfo") or [None])[0]
        if not info or SKIP.search(page["title"]) or info.get("width", 0) < 300:
            continue
        meta = info.get("extmetadata", {})
        licence = plain(meta, "LicenseShortName")
        if not FREE.match(licence):
            continue
        yield {"title": page["title"].removeprefix("File:"), "thumb": info.get("thumburl"), "url": info["url"],
               "page": info["descriptionurl"], "licence": licence, "artist": plain(meta, "Artist", 120),
               "description": plain(meta, "ImageDescription"),
               "painted": bool(PAINTED.search(page["title"] + plain(meta, "Categories", 2000)
                                              + plain(meta, "ImageDescription", 500)))}


def candidates(client, event):
    found, lead = [], None
    articles = [m for u in event["urls"] if (m := re.match(r"https://(\w+)\.wikipedia\.org/wiki/(.+)$", u))]
    for m in articles[:2]:
        host, title = f"{m[1]}.wikipedia.org", urllib.parse.unquote(m[2]).replace("_", " ")
        d = get(client, host, {"prop": "pageimages", "piprop": "name", "redirects": 1, "titles": title})
        name = next(iter(d["query"]["pages"].values())).get("pageimage")
        lead = lead or (name and name.replace("_", " "))
        found += files(get(client, host, INFO | {"generator": "images", "gimlimit": 50, "redirects": 1,
                                                  "titles": title}))
    if len(found) < 3 and event["en"]:
        words = re.sub(r"^(The|A) ", "", event["en"])
        found += files(get(client, "commons.wikimedia.org",
                           INFO | {"generator": "search", "gsrsearch": words, "gsrnamespace": 6, "gsrlimit": 10}))
    unique = list({c["title"]: c for c in found}.values())
    unique.sort(key=lambda c: (c["title"] != lead, not c["painted"]))
    return EXTRA.get(event["slug"], []) + unique[:5]


def hinted(client, row, hint):
    """Second pass from hints.json: extra Commons searches, added after the pictures already
    there, so that a number the owner has picked keeps meaning the same picture."""
    extra = []
    for words in hint.get("search", []):
        extra += list(files(get(client, "commons.wikimedia.org",
                                INFO | {"generator": "search", "gsrsearch": words, "gsrnamespace": 6, "gsrlimit": 8})))[:3]
    unique = list({c["title"]: c for c in row["candidates"] + extra}.values())
    return row | {"candidates": unique[:max(8, len(row["candidates"]))], "hint": hint}


def preselected(row):
    """The number of the suggestion shown as chosen: the first title matching the hint."""
    first = row.get("hint", {}).get("first", "").lower()
    return next((i for i, c in enumerate(row["candidates"], 1) if first and first in c["title"].lower()), 1)


def pick_page(rows):
    e = html.escape
    parts = ['<!DOCTYPE html>\n<html lang="sv"><head><meta charset="utf-8"><title>Välj bilder</title><style>'
             "body{font:15px/1.4 system-ui;margin:1rem auto;max-width:80rem;padding:0 1rem}"
             "fieldset{border:0;border-top:1px solid #ccc;display:flex;flex-wrap:wrap;gap:.8rem;margin:0 0 1rem}"
             "legend{font-weight:600}label{width:14rem;font-size:.8rem;border:2px solid transparent;padding:.3rem}"
             "label:has(:checked){border-color:#06c;background:#eef5ff}img{max-width:100%;max-height:11rem;display:block}"
             "#bar{position:sticky;top:0;background:#fff;padding:.5rem 0;border-bottom:1px solid #999}"
             "textarea{width:100%;height:3rem}</style></head><body>"
             f"<h1>Välj en bild per händelse ({len(rows)})</h1><div id=bar><button id=go>Kopiera mina val</button> "
             "<span id=msg></span><textarea id=out readonly></textarea></div>"]
    for n, row in enumerate(rows, 1):
        parts.append(f"<fieldset data-n={n}><legend>{n}. {e(row['sv'])} ({e(row['date'])})</legend>")
        for i, c in enumerate(row["candidates"], 1):
            pic = f'<img loading=lazy src="{e(c["thumb"])}" alt="">' if c["thumb"] else "<b>(skiss på källsidan)</b>"
            parts.append(f'<label><input type=radio name=e{n} value={i}{" checked" if i == preselected(row) else ""}> {i}{pic}'
                         f'{e(c["title"][:90])}<br>{e(c["licence"])} · <a href="{e(c["page"])}" target=_blank>källa</a></label>')
        parts.append(f'<label><input type=radio name=e{n} value=0{"" if row["candidates"] else " checked"}> '
                     "Ingen bild</label></fieldset>")
    parts.append("<script>document.getElementById('go').onclick=()=>{const t=[...document.querySelectorAll('fieldset')]"
                 ".map(f=>f.dataset.n+':'+f.querySelector(':checked').value).join(' ');"
                 "const o=document.getElementById('out');o.value=t;o.select();"
                 "navigator.clipboard.writeText(t).then(()=>msg.textContent='Kopierat. Klistra in i chatten.',"
                 "()=>msg.textContent='Markera texten och kopiera den.')};</script></body></html>")
    return "\n".join(parts)


def main(out):
    path = out / "candidates.json"
    done = {r["slug"]: r for r in json.loads(path.read_text(encoding="utf-8"))} if path.exists() else {}
    hint_path = out / "hints.json"
    hints = json.loads(hint_path.read_text(encoding="utf-8")) if hint_path.exists() else {}
    rows = []
    with httpx.Client(headers=HEADERS, timeout=60) as client:
        for event in events():
            row = done.get(event["slug"]) or event | {"candidates": candidates(client, event)}
            hint = hints.get(row["slug"])
            if hint and row.get("hint") != hint:
                row = hinted(client, row, hint)
            rows.append(row)
            done[row["slug"]] = row
            # saved after every event, so a stopped run continues where it was
            path.write_text(json.dumps(list(done.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "pick.html").write_text(pick_page(rows), encoding="utf-8")
    print(len(rows), "events;", sum(not r["candidates"] for r in rows), "without any candidate")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
