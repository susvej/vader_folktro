"""Which sayings mention which animal: ``uv run python tools/animal-pictures/find_animals.py``.

For choosing more pictures for the saying pages: one painting per animal can be shown on every
saying that names it. Plain word matching on each saying's Swedish texts (its Swedish wording,
its translation and its modern Swedish), so no model and no cost. Writes ``animals.md`` (counts,
examples) and ``animals.csv`` (one row per saying and animal) beside this script.

Word matching errs both ways: a dialect or old spelling that is not listed is missed, and a
figure of speech ("röd som en räv") counts. Read a saying before giving it a picture."""

from __future__ import annotations

import csv
import re
from pathlib import Path

from rdflib import RDF, Literal

from vaderlore import about
from vaderlore.graph import load, vocab

HERE = Path(__file__).parent
SITE = "https://vader.vejdemo.se/"

# Endings of Swedish nouns, old plurals and genitive included.
END = r"(?:n|en|et|t|r|ar|er|or|arna|erna|orna|na|nas|ns|s|ens|ars|ors|ers|arnas|ernas|ornas)?"


def noun(*stems: str) -> str:
    """Whole words: a stem with an optional ending. No compounds, so "ko" is not "kom"."""
    return rf"\b(?:{'|'.join(stems)}){END}\b"


# (group, animal, pattern). Stems are spelled out where a short one would catch other words.
ANIMALS = (
    ("Fåglar", "svala", r"\b(?:lad[uo]|hus|back|torn)?[sw]val(?:a|an|or|orna|ans|ornas|ona|er|erna)\b(?! famn)"),
    ("Fåglar", "skata", r"\bskat(?:a|an|or|orna|ans|ornas)\b"),
    ("Fåglar", "kråka", r"\bkråk(?:a|an|or|orna|ans|ornas)\b"),
    ("Fåglar", "korp", noun("korp", "korpe")),
    ("Fåglar", "kaja", r"\bkaj(?:a|an|or|orna)\b"),
    ("Fåglar", "trana", r"\btran(?:a|an|or|orna|ans|ornas)\b|\btran(?:e)?(?:dans|flock)\w*"),
    ("Fåglar", "gås", r"\b(?:vild|grå)?(?:gås|gåsen|gäss|gässen|gässens|gåsens|gjäss|gjässen)\b"),
    ("Fåglar", "and och svan", r"\b(?:vild|gräs)?(?:änder|änderna|anden och|svan|svanen|svanar|svanarna)\b"),
    ("Fåglar", "lom", r"\b(?:små|stor)?lom(?:men|mar|marna|mens)?\b"),
    ("Fåglar", "gök", r"\b(?:gök|göken|gökar|gökarna|gökens|gjöken|gjök)\b"),
    ("Fåglar", "lärka", r"\b(?:sång)?lärk(?:a|an|or|orna|ans)\b"),
    ("Fåglar", "stare", r"\bstar(?:e|en|ar|arna)\b"),
    ("Fåglar", "sädesärla", r"\b(?:säde?s|säd)?ärl(?:a|an|or|orna)\b"),
    ("Fåglar", "tofsvipa", r"\b(?:tofs)?vip(?:a|an|or|orna)\b"),
    ("Fåglar", "spov", noun("spov", "storspov")),
    ("Fåglar", "stork", noun("stork")),
    ("Fåglar", "orre och tjäder", r"\b(?:orr(?:e|en|ar|arna|tupp\w*|spel\w*)|tjäd(?:er|ern|rar|rarna)\w*)\b"),
    ("Fåglar", "rapphöna och ripa", r"\b(?:rapphön\w*|rip(?:a|an|or|orna))\b"),
    ("Fåglar", "hackspett", r"\b(?:hackspett\w*|gröngöling\w*|spillkråk\w*)"),
    ("Fåglar", "domherre", r"\bdomherr\w*"),
    ("Fåglar", "talgoxe och mes", r"\b(?:talgox\w*|talgtit\w*|mes(?:en|ar|arna))\b"),
    ("Fåglar", "sparv", r"\b(?:grå|gul|snö)?sparv(?:en|ar|arna|ens)?\b"),
    ("Fåglar", "sidensvans", r"\bsidensvans\w*"),
    ("Fåglar", "trast", r"\b(?:kol|tal|björk|rödving)?trast(?:en|ar|arna)?\b"),
    ("Fåglar", "bofink", r"\b(?:bo)?fink(?:en|ar|arna)?\b"),
    ("Fåglar", "uggla", r"\b(?:katt)?uggl(?:a|an|or|orna)\b"),
    ("Fåglar", "mås", r"\b(?:fisk)?(?:mås(?:en|ar|arna)?|måk(?:e|en|ar|arna))\b"),
    ("Fåglar", "duva", r"\b(?:skogs|ring)?duv(?:a|an|or|orna)\b"),
    ("Fåglar", "höna och tupp", r"\b(?:höns\w*|höna|hönan|hönor|hönorna|tupp|tuppen|tuppar|tupparna|tuppens|kyckling\w*)\b"),
    ("Husdjur", "katt", r"\b(?:katt|katten|katter|katterna|kattan|kattor|kattens|kissen|misse|missen)\b"),
    ("Husdjur", "hund", noun("hund")),
    ("Husdjur", "ko och oxe", r"\b(?:ko|kon|kor|korna|kons|kornas|kossa\w*|kreatur\w*|boskap\w*|oxe|oxen|oxar|oxarna|tjur|tjuren|tjurar|kalv|kalven|kalvar|kalvarna)\b"),
    ("Husdjur", "häst", r"\b(?:häst(?:en|ar|arna|ens)?|märr(?:en|ar)?|föl|fölet)\b"),
    ("Husdjur", "får och get", r"\b(?:fåren|fårets|fårskock\w*|lamm|lammet|lammen|tacka|tackan|get|geten|getter|getterna|bock|bocken)\b|\bfår och (?:lamm|getter)\b"),
    ("Husdjur", "svin", r"\b(?:svin|svinen|svinet|gris|grisen|grisar|grisarna|suggan)\b"),
    ("Vilda djur", "räv", r"\b(?:räv|räven|rävar|rävarna|rävens|räf|räfven|räfvar)\b"),
    ("Vilda djur", "varg", r"\b(?:varg|vargen|vargar|vargarna|ulv|ulven|ulvar)\b"),
    ("Vilda djur", "björn", r"\b(?:björn|björnen|björnar|björnarna|björnens)\b"),
    ("Vilda djur", "hare", r"\bhar(?:e|en|ar|arna|ens)\b"),
    ("Vilda djur", "ekorre", r"\b(?:ekorr\w*|ickorn\w*)"),
    ("Vilda djur", "igelkott", r"\bigelkott\w*"),
    ("Vilda djur", "grävling", r"\b(?:gräv|gräf)ling\w*"),
    ("Vilda djur", "mus och råtta", r"\b(?:mus|musen|möss|mössen|råtta|råttan|råttor|råttorna|sork\w*)\b"),
    ("Vilda djur", "mullvad", r"\b(?:mullvad\w*|mullsork\w*)"),
    ("Vilda djur", "älg och hjort", r"\b(?:älg|älgen|älgar|älgarna|hjort|hjorten|hjortar|rådjur\w*)\b"),
    ("Småkryp och vattendjur", "groda och padda", r"\b(?:(?:löv)?grod(?:a|an|or|orna|ans)|padd(?:a|an|or|orna))\b"),
    ("Småkryp och vattendjur", "orm", noun("orm", "huggorm", "snok")),
    ("Småkryp och vattendjur", "fisk", r"\b(?:fisk|fisken|fiskar|fiskarna|gädd(?:a|an|or|orna)|abborr\w*|lax|laxen|sill|sillen|ål|ålen)\b"),
    ("Småkryp och vattendjur", "spindel", r"\b(?:spind(?:el|eln|lar|larna|elns|elväv\w*|elnät\w*)|dvärgsnät\w*)\b"),
    ("Småkryp och vattendjur", "myra", r"\b(?:myr(?:an|or|orna|stack\w*)|pissmyr\w*)\b"),
    ("Småkryp och vattendjur", "bi och humla", r"\b(?:bin|bina|binas|bisvärm\w*|bikup\w*|humla|humlan|humlor|humlorna|geting\w*)\b"),
    ("Småkryp och vattendjur", "mygg och fluga", r"\b(?:mygg(?:an|or|orna|en)?|knott|knotten|flug(?:a|an|or|orna)|broms(?:ar|arna)|fjäril\w*)\b"),
    ("Småkryp och vattendjur", "mask och snigel", r"\b(?:daggmask\w*|mask|masken|maskar|maskarna|snig(?:el|eln|lar|larna)|snäck(?:a|an|or|orna))\b"),
)
PATTERNS = [(group, animal, re.compile(p, re.I)) for group, animal, p in ANIMALS]


def mentions(texts: list[str]) -> list[str]:
    return [animal for _, animal, p in PATTERNS if any(p.search(t) for t in texts)]


def main() -> None:
    loaded = load()
    g, v = loaded.data, vocab(loaded.base)
    pictured = {f"{loaded.base}saying/{b[2]}" for b in about.BIRDS}
    found: dict[str, list[tuple[str, str]]] = {}  # animal -> (path, Swedish wording)
    total = 0
    for saying in sorted(g.subjects(RDF.type, v.Saying)):
        total += 1
        swedish = []
        for pred in (v.swedishText, v.modernText, v.hasText):
            swedish += sorted(str(t) for t in g.objects(saying, pred)
                              if isinstance(t, Literal) and t.language == "sv")
        for animal in mentions(swedish):
            found.setdefault(animal, []).append((str(saying)[len(loaded.base):], swedish[0]))

    paths = {path for rows in found.values() for path, _ in rows}
    out = [f"# Animals named in the sayings\n\n{len(paths)} of {total} sayings name an animal from the list. "
           "A saying with two animals counts for both. Found by word matching (`find_animals.py`); "
           "it can miss old or dialect spellings and counts figures of speech.\n"]
    for group in dict.fromkeys(group for group, _, _ in ANIMALS):
        out.append(f"\n## {group}\n\n| Animal | Sayings | Examples |\n|---|---:|---|\n")
        names = [a for gr, a, _ in ANIMALS if gr == group and a in found]
        for animal in sorted(names, key=lambda a: -len(found[a])):
            rows = found[animal]
            has = " (has a painting)" if any(loaded.base + p in pictured for p, _ in rows) else ""
            examples = " · ".join(f"[{t[:70].replace('|', '/').strip()}{'…' if len(t) > 70 else ''}]({SITE}{p})"
                                  for p, t in sorted(rows, key=lambda r: len(r[1]))[len(rows) // 3:][:3])
            out.append(f"| {animal}{has} | {len(rows)} | {examples} |\n")
    (HERE / "animals.md").write_text("".join(out), encoding="utf-8")
    with (HERE / "animals.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(("animal", "saying", "page"))
        w.writerows((a, t, SITE + p) for a in sorted(found) for p, t in found[a])
    print(f"{len(paths)} of {total} sayings; " + ", ".join(
        f"{a} {len(r)}" for a, r in sorted(found.items(), key=lambda x: -len(x[1]))))


if __name__ == "__main__":
    main()
