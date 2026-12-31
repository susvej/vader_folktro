"""Put the picked saint, plant and animal pictures on the saying pages.

    uv run --with httpx python tools/saying-pictures/apply.py --fetch
    uv run --with httpx python tools/saying-pictures/apply.py

Reads candidates.json and animal-candidates.json, choices.txt and choices-animals.txt (the line
copied from each pick page, "row:choice", 0 = no picture) and captions.json ({key: {"sv": caption, "alt": alt text}}) in research/saying-images.
--fetch only saves the pictures, so they can be looked at. Without it, graph/images/sayings.ttl
is written: one picture per name, linked from every saying that names it. A saying shows at
most one saint, one plant and one animal, the ones it names first. A bird with a painting on
"Om sajten" uses that painting."""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote

import httpx
from rdflib import RDF, Literal

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "event-images"))
sys.path.insert(1, str(Path(__file__).parent))
sys.path.insert(2, str(ROOT / "tools" / "animal-pictures"))
from download import HEADERS, PICTURES, fetch, licence_iri, literal  # noqa: E402
from find_plants_saints import OTHER, PLANT_P, SAINT_P  # noqa: E402
from vaderlore.graph import load, vocab  # noqa: E402
from vaderlore import about  # noqa: E402
from find_animals import PATTERNS as ANIMAL_P  # noqa: E402
from animal_candidates import HAVE_PAINTING  # noqa: E402

HERE = ROOT / "_bmad-output/initiative-vaderlore-och-historia/research/saying-images"
TTL = ROOT / "graph" / "images" / "sayings.ttl"
SAME = {"Denis": "Dionysius"}  # one saint under two names
# picked, but not shown (checked 2026-12-31)
LEFT_OUT = {"saint:Leonard": "the saying names the town St. Leonard's, not the saint",
            "saint:Matrona": "the picture is Matrona of Moscow (20th century); the saying means an early saint",
            "saint:Tichons": "the picture is Tikhon of Zadonsk; the saying's June day is Tikhon of Amathus",
            "saint:Hilarius": "the picture is a book's title page, not the saint"}
TITLE = r"(?:\b[Ss]:ta?|\b[Ss]t\.|\b[Ss]an[kc]ta?)\s*"


def slug(key: str) -> str:
    kind, name = key.split(":", 1)
    plain = unicodedata.normalize("NFD", name.split(" (")[0].lower()).encode("ascii", "ignore").decode()
    return f"{kind}-" + re.sub(r"[^a-z0-9]+", "-", plain).strip("-")


def picked(candidates: str, choices: str) -> list[tuple[str, dict]]:
    """(key, the picked candidate) for each row of one pick page that got a picture."""
    rows = json.loads((HERE / candidates).read_text(encoding="utf-8"))
    picks = dict(map(int, p.split(":")) for p in (HERE / choices).read_text(encoding="utf-8").split())
    if sorted(picks) != list(range(1, len(rows) + 1)):
        raise SystemExit(f"{choices} has {len(picks)} picks, expected {len(rows)}")
    return [(r["slug"], r["candidates"][picks[n] - 1]) for n, r in enumerate(rows, 1) if picks[n]]


def paintings() -> dict[str, dict]:
    """The paintings already on the site, for all sayings naming that bird. Copied to the
    other pictures' folder, from where the site serves them."""
    out = {}
    for animal, picture in HAVE_PAINTING.items():
        _, _, _, credit, commons = next(b for b in about.BIRDS if b[0] == picture)
        target = PICTURES / f"{slug('animal:' + animal)}.jpg"
        if not target.exists():
            target.write_bytes((about.PICTURES / f"{picture}.jpg").read_bytes())
        out[f"animal:{animal}"] = {"artist": credit.split(",")[0], "licence": "Public domain",
                                   "page": "https://commons.wikimedia.org/wiki/File:" + quote(commons.replace(" ", "_"))}
    return out


def chosen() -> dict[str, dict]:
    """key ("kind:name") -> the picked picture."""
    names = {k: c for k, c in picked("candidates.json", "choices.txt")
             if k.split(":")[1] not in SAME and k not in LEFT_OUT}
    return names | dict(picked("animal-candidates.json", "choices-animals.txt")) | paintings()


def patterns() -> list[tuple[str, re.Pattern]]:
    out = [(f"plant:{n}", p) for n, p in PLANT_P]
    out += [(f"saint:{n}", p) for n, p in SAINT_P if n != "Helige övrig"]
    for entry in OTHER.replace("\n", "").split("|"):
        names = entry.split(":")[0].split(",")
        key = SAME.get(names[0], names[0])
        out.append((f"saint:{key}", re.compile(f"{TITLE}(?i:{'|'.join(names)})\\b")))
    out += [(f"animal:{name}", p) for _, name, p in ANIMAL_P]
    return out


def main(only_fetch: bool) -> None:
    picks = chosen()
    PICTURES.mkdir(exist_ok=True)
    with httpx.Client(headers=HEADERS, timeout=60) as client:
        names = {}
        for key, c in picks.items():
            try:
                names[key] = fetch(client, slug(key), c, None)
                print(names[key], flush=True)
            except Exception as error:
                print("FAILED", key, str(error)[:200], flush=True)
    if only_fetch:
        return
    captions = json.loads((HERE / "captions.json").read_text(encoding="utf-8"))
    if missing := sorted(set(picks) - set(captions) | set(picks) - set(names)):
        raise SystemExit(f"no caption or picture for: {', '.join(missing)}")

    loaded = load()
    g, v = loaded.data, vocab(loaded.base)
    wanted = [(k, p) for k, p in patterns() if k in picks]
    links = {}
    painted = {b[2] for b in about.BIRDS}  # these pages show their painting already
    for saying in sorted(g.subjects(RDF.type, v.Saying)):
        first: dict[str, tuple[int, int, str]] = {}  # kind -> (which text, position, key)
        order = 0
        for pred in (v.swedishText, v.modernText, v.hasText):
            for text in sorted(str(t) for t in g.objects(saying, pred) if isinstance(t, Literal) and t.language == "sv"):
                order += 1
                for key, pattern in wanted:
                    if m := pattern.search(text):
                        kind = key.split(":")[0]
                        first[kind] = min(first.get(kind, (order, m.start(), key)), (order, m.start(), key))
        if first:
            name = str(saying)[len(loaded.base) + len("saying/"):]
            if name in painted:
                first.pop("animal", None)
            if first:
                links[name] = [first[k][2] for k in ("saint", "plant", "animal") if k in first]

    used = {key for keys in links.values() for key in keys}
    blocks = ["# Saint, plant and animal pictures on the saying pages. Written by tools/saying-pictures/apply.py.\n\n"
              "@prefix :       <https://example.org/vaderlore/> .\n"
              "@prefix saying: <https://example.org/vaderlore/saying/> .\n"
              "@prefix image:  <https://example.org/vaderlore/picture/> .\n"
              "@prefix dct:    <http://purl.org/dc/terms/> .\n"
              "@prefix xsd:    <http://www.w3.org/2001/XMLSchema#> .\n"]
    for key in sorted(used):
        c, text, name = picks[key], captions[key], slug(key)
        artist = "" if "unknown" in c["artist"].lower() else c["artist"]
        maker = f"    dct:creator {literal(artist, 'und')} ;\n" if artist else ""
        blocks.append(f"\nimage:{name}\n    a :Picture ;\n    :fileName {literal(names[key])}^^xsd:anyURI ;\n"
                      f"    :hasText {literal(text['sv'], 'sv')} ;\n    :altText {literal(text['alt'], 'sv')} ;\n"
                      f"{maker}    dct:license <{licence_iri(c['licence'], c['page'])}> ;\n"
                      f"    dct:source <{c['page']}> .\n")
    blocks.append("\n")
    blocks += [f"saying:{s} :hasPicture {', '.join('image:' + slug(k) for k in keys)} .\n" for s, keys in links.items()]
    TTL.write_text("".join(blocks), encoding="utf-8", newline="\n")
    print(len(used), "pictures on", len(links), "sayings")


if __name__ == "__main__":
    main(sys.argv[1:] == ["--fetch"])
