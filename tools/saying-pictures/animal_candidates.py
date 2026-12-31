"""Picture candidates for every animal named in the sayings, and the page to pick from.

    uv run --with httpx python tools/saying-pictures/animal_candidates.py

Reads tools/animal-pictures/animals.csv (from find_animals.py) and writes animal-candidates.json
and pick-animals.html in research/saying-images. Pictures come from each animal's Commons page
and Wikipedia article. An animal with a painting on "Om sajten" is left out: that painting is
used for all its sayings."""

from __future__ import annotations

import collections
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "event-images"))
from candidates import HEADERS, INFO, files, get, pick_page  # noqa: E402

HERE = ROOT / "_bmad-output/initiative-vaderlore-och-historia/research/saying-images"

# animal (as in animals.csv) -> (Commons page, the Latin name; English Wikipedia article)
# animals that keep the painting they have (owner, 2026-12-31)
HAVE_PAINTING = {"svala": "svala", "skata": "skata", "trana": "trana", "domherre": "domherre",
                 "sidensvans": "sidensvans", "orre och tjäder": "vinterfaglar"}
ANIMALS = {
    "svala": ("Hirundo rustica", "Barn swallow"), "skata": ("Pica pica", "Eurasian magpie"),
    "kråka": ("Corvus cornix", "Hooded crow"), "korp": ("Corvus corax", "Common raven"),
    "kaja": ("Corvus monedula", "Western jackdaw"), "trana": ("Grus grus", "Common crane"),
    "gås": ("Anser anser", "Greylag goose"), "and och svan": ("Cygnus olor", "Mute swan"),
    "lom": ("Gavia arctica", "Black-throated loon"), "gök": ("Cuculus canorus", "Common cuckoo"),
    "lärka": ("Alauda arvensis", "Eurasian skylark"), "stare": ("Sturnus vulgaris", "Common starling"),
    "sädesärla": ("Motacilla alba", "White wagtail"), "tofsvipa": ("Vanellus vanellus", "Northern lapwing"),
    "spov": ("Numenius arquata", "Eurasian curlew"), "stork": ("Ciconia ciconia", "White stork"),
    "orre och tjäder": ("Lyrurus tetrix", "Black grouse"), "rapphöna och ripa": ("Perdix perdix", "Grey partridge"),
    "hackspett": ("Picus viridis", "European green woodpecker"), "domherre": ("Pyrrhula pyrrhula", "Eurasian bullfinch"),
    "talgoxe och mes": ("Parus major", "Great tit"), "sparv": ("Passer domesticus", "House sparrow"),
    "sidensvans": ("Bombycilla garrulus", "Bohemian waxwing"), "trast": ("Turdus merula", "Common blackbird"),
    "bofink": ("Fringilla coelebs", "Common chaffinch"), "uggla": ("Strix aluco", "Tawny owl"),
    "mås": ("Larus canus", "Common gull"), "duva": ("Columba palumbus", "Common wood pigeon"),
    "höna och tupp": ("Gallus gallus domesticus", "Chicken"), "katt": ("Felis catus", "Cats in art"),
    "hund": ("Canis familiaris", "Dogs in art"), "ko och oxe": ("Bos taurus", "Cattle"),
    "häst": ("Equus caballus", "Horses in art"), "får och get": ("Ovis aries", "Sheep"),
    "svin": ("Sus domesticus", "Pig"), "räv": ("Vulpes vulpes", "Red fox"), "varg": ("Canis lupus", "Wolf"),
    "björn": ("Ursus arctos", "Brown bear"), "hare": ("Lepus europaeus", "European hare"),
    "ekorre": ("Sciurus vulgaris", "Red squirrel"), "igelkott": ("Erinaceus europaeus", "European hedgehog"),
    "grävling": ("Meles meles", "European badger"), "mus och råtta": ("Mus musculus", "House mouse"),
    "mullvad": ("Talpa europaea", "European mole"), "älg och hjort": ("Alces alces", "Moose"),
    "groda och padda": ("Rana temporaria", "Common frog"), "orm": ("Vipera berus", "Vipera berus"),
    "fisk": ("Esox lucius", "Northern pike"), "spindel": ("Araneus diadematus", "European garden spider"),
    "myra": ("Formica rufa", "Formica rufa"), "bi och humla": ("Apis mellifera", "Western honey bee"),
    "mygg och fluga": ("Culex pipiens", "Mosquito"), "mask och snigel": ("Arion ater", "Arion ater"),
}
OLD = re.compile(r"(?i)naturgeschichte|naumann|keulemans|von wright|gould|brehm|sturm|illustration|painting|liljefors|audubon")


def fold(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))


def main() -> None:
    pages: dict[str, set[str]] = collections.defaultdict(set)
    with (ROOT / "tools/animal-pictures/animals.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            pages[row["animal"]].add(row["page"])
    path = HERE / "animal-candidates.json"
    done = {r["slug"]: r for r in json.loads(path.read_text(encoding="utf-8"))} if path.exists() else {}
    out = []
    with httpx.Client(headers=HEADERS, timeout=60) as client:
        for name in sorted(pages.keys() - HAVE_PAINTING.keys(), key=lambda n: (-len(pages[n]), n)):
            row = done.get(f"animal:{name}")
            if not row:
                latin, article = ANIMALS[name]
                found = []
                for host, title in (("commons.wikimedia.org", latin), ("en.wikipedia.org", article)):
                    found += files(get(client, host, INFO | {"generator": "images", "gimlimit": 50,
                                                             "redirects": 1, "titles": title}))
                # the animal itself first, then paintings and old plates before photos
                words = [fold(w)[:5] for w in (latin.split()[0], article.split()[-1])]
                found.sort(key=lambda c: (not any(w in fold(c["title"]) for w in words),
                                          not (OLD.search(c["title"]) or c["painted"])))
                unique = list({c["title"]: c for c in found}.values())[:8]
                row = {"slug": f"animal:{name}", "sv": "Djur: " + name, "date": f"{len(pages[name])} ordspråk",
                       "candidates": unique}
                done[row["slug"]] = row
                path.write_text(json.dumps(list(done.values()), ensure_ascii=False, indent=1), encoding="utf-8")
                print(name, len(unique), flush=True)
            out.append(row)
    (HERE / "pick-animals.html").write_text(
        pick_page(out).replace("Välj en bild per händelse", "Välj en bild per djur"), encoding="utf-8")
    print(len(out), "animals; without:", [r["slug"] for r in out if not r["candidates"]])


if __name__ == "__main__":
    main()
