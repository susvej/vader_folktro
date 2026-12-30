"""Fetch the pictures the owner picked and describe them in the graph (story 6.5).

    uv run --with httpx python tools/event-images/download.py OUT_DIR

Reads OUT_DIR/candidates.json, OUT_DIR/choices.txt (the line copied from pick.html,
"event:choice" pairs, 0 = no picture) and OUT_DIR/captions.json ({slug: {"sv": caption,
"alt": alt text}}, plus "url" for a picture that is not on Wikimedia). Writes the resized
copies to src/vaderlore/eventimg/ and graph/images/events.ttl. A picture already fetched is
not fetched again.
"""
import json, re, sys, urllib.parse
from pathlib import Path

import httpx

from candidates import HEADERS, ROOT, events, get

PICTURES = ROOT / "src" / "vaderlore" / "eventimg"
TTL = ROOT / "graph" / "images" / "events.ttl"
WIDTH = 960  # one of the widths Wikimedia serves


def chosen(out):
    """(event, candidate) for every pick, numbered as in pick.html."""
    rows = {r["slug"]: r for r in json.loads((out / "candidates.json").read_text(encoding="utf-8"))}
    picks = dict(map(int, p.split(":")) for p in (out / "choices.txt").read_text(encoding="utf-8").split())
    ordered = events()
    if sorted(picks) != list(range(1, len(ordered) + 1)):
        raise SystemExit(f"choices.txt has {len(picks)} picks, expected one for each of {len(ordered)} events")
    for n, event in enumerate(ordered, 1):
        if picks[n]:
            yield event, rows[event["slug"]]["candidates"][picks[n] - 1]


def licence_iri(name, url):
    """The licence's IRI from its short name and the URL Commons gives, if any."""
    low = name.lower()
    if low.startswith("cc0"):
        return "https://creativecommons.org/publicdomain/zero/1.0/"
    if m := re.match(r"cc (by(?:-sa)?) ([\d.]+)(?: (\w\w))?$", low):
        return f"https://creativecommons.org/licenses/{m[1]}/{m[2]}/" + (f"{m[3]}/" if m[3] else "")
    if low.startswith("gfdl"):
        return "https://www.gnu.org/licenses/fdl-1.3.html"
    if low.startswith(("public domain", "pd", "no restrictions")):
        return "https://creativecommons.org/publicdomain/mark/1.0/"
    raise SystemExit(f"unknown licence {name!r} ({url})")


def fetch(client, slug, candidate, override):
    """Save the resized copy of one picture and return its file name."""
    for old in PICTURES.glob(f"{slug}.*"):
        return old.name
    url = override
    if not url:
        host = urllib.parse.urlparse(candidate["page"]).netloc
        title = urllib.parse.unquote(candidate["page"].rsplit("/", 1)[-1])
        data = get(client, host, {"prop": "imageinfo", "iiprop": "url", "iiurlwidth": WIDTH, "titles": title})
        info = next(iter(data["query"]["pages"].values()))["imageinfo"][0]
        url = info.get("thumburl") or info["url"]
    r = client.get(url, follow_redirects=True)
    r.raise_for_status()
    kind = {"image/jpeg": "jpg", "image/png": "png"}.get(r.headers.get("content-type", "").split(";")[0])
    if not kind:
        raise SystemExit(f"{slug}: {url} is not a jpg or png ({r.headers.get('content-type')})")
    name = f"{slug}.{kind}"
    (PICTURES / name).write_bytes(r.content)
    return name


def literal(value, lang=""):
    return json.dumps(value, ensure_ascii=False) + (f"@{lang}" if lang else "")


def main(out):
    captions = json.loads((out / "captions.json").read_text(encoding="utf-8"))
    picks = list(chosen(out))
    if missing := [e["slug"] for e, _ in picks if e["slug"] not in captions]:
        raise SystemExit(f"captions.json lacks: {', '.join(missing)}")
    PICTURES.mkdir(exist_ok=True)
    blocks = ["# Pictures on the event pages (story 6.5). Written by tools/event-images/download.py.\n\n"
              "@prefix :      <https://example.org/vaderlore/> .\n"
              "@prefix event: <https://example.org/vaderlore/event/> .\n"
              "@prefix image: <https://example.org/vaderlore/picture/> .\n"
              "@prefix dct:   <http://purl.org/dc/terms/> .\n"
              "@prefix xsd:   <http://www.w3.org/2001/XMLSchema#> .\n"]
    with httpx.Client(headers=HEADERS, timeout=60) as client:
        for event, c in picks:
            slug, text = event["slug"], captions[event["slug"]]
            name = fetch(client, slug, c, text.get("url"))
            maker = f"    dct:creator {literal(c['artist'], 'und')} ;\n" if c["artist"] else ""
            blocks.append(f"\nevent:{slug} :hasPicture image:{slug} .\n\n"
                          f"image:{slug}\n    a :Picture ;\n    :fileName {literal(name)}^^xsd:anyURI ;\n"
                          f"    :hasText {literal(text['sv'], 'sv')} ;\n    :altText {literal(text['alt'], 'sv')} ;\n"
                          f"{maker}    dct:license <{licence_iri(c['licence'], c['page'])}> ;\n"
                          f"    dct:source <{c['page']}> .\n")
    TTL.parent.mkdir(exist_ok=True)
    TTL.write_text("".join(blocks), encoding="utf-8", newline="\n")
    print(len(picks), "pictures")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
