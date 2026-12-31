"""Which sayings name a particular plant or a saint: ``uv run python tools/saying-pictures/find_plants_saints.py``.

Word matching on each saying's Swedish texts, as ``tools/animal-pictures/find_animals.py``.
General words (träd, gräs, blommor) are left out: only a named plant gets a picture."""

from __future__ import annotations

import csv
import re
from pathlib import Path

from rdflib import RDF, Literal

from vaderlore.graph import load, vocab

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "_bmad-output/initiative-vaderlore-och-historia/research/saying-images"

END = r"(?:n|en|et|t|r|ar|er|or|arna|erna|orna|na|ns|s|ens|ars|ers|arnas|ernas|ornas)?"


def tree(*stems: str) -> str:
    """A tree or bush, alone or in a compound such as "eklöv" or "björkarna"."""
    parts = "löv|blad|skog|träd|knopp|sav|blom|ollon|bär|kvist|lund|buske|rönn"
    return rf"\b(?:{'|'.join(stems)})(?:{END}\b|e?s?(?:{parts})\w*)"


PLANTS = (
    ("ek", r"\bek(?:en|ar|arna|ens)?\b|\bek(?:e)?(?:löv|träd|skog|ollon|blad|knopp)\w*"),
    ("björk", tree("björk")),
    ("bok", r"\bbok(?:en|ar|arna)? (?:får|spricker|slår|grönskar|står)|\bbok(?:e)?(?:löv|skog|träd|ollon)\w*"),
    ("ask", r"\bask(?:en|ar|arna)? (?:får|spricker|slår|grönskar|står|knoppas|lövas)|\bask(?:e)?(?:löv|träd|knopp)\w*|\b(?:före|än) asken\b"),
    ("al", r"\b(?:alen|alar|alarna|alens|al(?:löv|träd|knopp|skog)\w*)\b"),
    ("asp", tree("asp", "aspe")),
    ("lind", r"\blind(?:en|ar|arna|ens|löv\w*|blom\w*)?\b"),
    ("lönn", r"\blönn(?:en|ar|arna|löv\w*)?\b"),
    ("alm", tree("alm")),
    ("rönn", tree("rönn")),
    ("hägg", tree("hägg")),
    ("sälg och vide", r"\b(?:sälg|vide|pil(?:träd|en|arna))\w*"),
    ("hassel", r"\bhass(?:el|eln|lar|larna|elnöt\w*|elhäng\w*)\b|\bhasselnöt\w*"),
    ("gran", r"\bgran(?:en|ar|arna|arnas|ens|kott\w*|skog\w*)?\b"),
    ("tall och fur", r"\btall(?:en|ar|arna|kott\w*|skog\w*)?\b|\bfur(?:a|an|or|orna)\b"),
    ("en", r"\b(?:enbär\w*|enen|enar|enarna|enbusk\w*)\b"),
    ("fläder", tree("fläder")),
    ("törne och slån", r"\b(?:slån\w*|hagtorn\w*|törn(?:e|en|ros\w*|busk\w*))\b"),
    ("äpple", r"\b(?:äpple|äppel|apel|apla)\w*"),
    ("päron", r"\bpäron\w*"),
    ("plommon", r"\bplommon\w*"),
    ("körsbär", r"\bkörsbär\w*"),
    ("vinranka", r"\b(?:vin(?:rank|stock|druv|skörd|berg|gård)\w*|druv(?:a|an|or|orna))\b"),
    ("råg", r"\b(?:höst|vår)?råg(?:en|ens|ax\w*|skörd\w*)?\b"),
    ("vete", r"\bvete(?:t|ts|ax\w*|skörd\w*)?\b"),
    ("korn (sädesslaget)", r"\bkorn(?:et|sådd\w*|skörd\w*)\b|\bså(?:r|s|dde)? (?:ditt )?korn(?:et)?\b"),
    ("havre", r"\bhavre(?:n|ns|skörd\w*|sådd\w*)?\b"),
    ("lin", r"\blin(?:et|ets|sådd\w*|frö\w*|skörd\w*)?\b"),
    ("ärtor och bönor", r"\b(?:ärt(?:er|or|erna|orna)|bön(?:a|an|or|orna))\b"),
    ("potatis", r"\bpotatis\w*"),
    ("kål och rovor", r"\b(?:kål(?:en|huvud\w*)?|rov(?:a|an|or|orna))\b"),
    ("lök", r"\blök(?:en|ar|arna)?\b"),
    ("humle", r"\bhumle(?:n)?\b"),
    ("maskros", r"\bmaskros\w*"),
    ("vitsippa och blåsippa", r"\b(?:vit|blå)sipp\w*"),
    ("ros", r"\b(?:ros(?:en|or|orna)|törnros\w*)\b"),
    ("viol", r"\bviol(?:en|er|erna)?\b"),
    ("klöver", r"\bklöver\w*"),
    ("tistel", r"\btist(?:el|eln|lar|larna)\b"),
    ("ljung", r"\bljung(?:en)?\b"),
)

# (saint, pattern). A saint counts when named as one ("S:t Göran"), by their feast
# ("Mickelsmäss", "Larsmässan") or, for names that mean little else here, by name alone.
TITLE = r"(?:\bs:t|\bs:ta|\bst\.|\bsankt|\bsankta|\bsanct)\s*"
MASS = r"(?:e)?(?:s)?-?(?:mäss|mess|dag|natt|afton|tid)\w*"


def saint(titled: str, feast: str = "", alone: str = "") -> str:
    parts = [rf"{TITLE}(?:{titled})\w*"]
    if feast:
        parts.append(rf"\b(?:{feast}){MASS}")
    if alone:
        parts.append(rf"\b(?:{alone})\b")
    return "|".join(parts)


SAINTS = (
    ("Mikael", saint("mikael|michael|mickel", "mickel|mikael|michael|mikaeli|mickels", "mickelsmäss\\w*")),
    ("Mårten", saint("mårten|martin", "mårten|mårtens|mårtins|martin|mort")),
    ("Bartolomeus", saint("bart", "bartolome|bartholome|bertil|bartel|bartholomei|bartels", "bartolomeus|bartholomeus")),
    ("Laurentius (Lars)", saint("lars|laur|lavr", "lars|laurenti|larsmess", "laurentius|larsmäss\\w*")),
    ("Petrus (Per)", saint("per|petr|peter", "per|peters|petri|pers|peder|per och pauls?", "persmäss\\w*")),
    ("Paulus (Pål)", saint("paul|pål", "pauli|pauls|pål|påls", "paulus")),
    ("Johannes döparen", saint("johan|hans", "johannes|hanse", "johannes döparen")),
    ("Olof", saint("olof|olav|olaf", "olofs|ols|olavs|olsmäss", "olsmäss\\w*")),
    ("Jakob", saint("jakob|jacob", "jakobs|jacobs|jacobi|jakobi|jakob", "jakob|jacob")),
    ("Margareta", saint("marg|greta", "margareta|margarete|greta|margretes|margrethe", "margareta")),
    ("Maria Magdalena", saint("maria magdalena", "magdalena|magdalene|magdalenas", "magdalena")),
    ("Jungfru Maria", r"\bjungfru maria\w*|\b(?:vårfru|marie bebådelse|marie besök|marie himmelsfärd|kyndelsmäss|vårfrudag)\w*"),
    ("Göran (Georg)", saint("göran|georg|jörg|jürgen", "görans|georgs|georgi|göran", "görandag\\w*")),
    ("Valborg", saint("valborg|walburg", "valborgs|valborg|walburgis", "valborg")),
    ("Erik", saint("erik|eric", "eriks|erics|ers|erik")),
    ("Henrik", saint("henrik|henric", "henriks|hindrik")),
    ("Birgitta", saint("birgit|brigit|britt|brita", "brittmäss|birgitta|brigitte|britte|brittas")),
    ("Gertrud", saint("gertr|gertrud", "gertruds|gertrud|gertruda", "gertrud|gertruda")),
    ("Matteus", saint("matteus|matthäus|matheus", "matteus|matthæi|mattei|matthei", "matteus")),
    ("Mattias (Matts)", saint("mattias|matthias|matts|mats", "matts|mattias|matthias|mathias", "mattias|matthias|mattsmäss\\w*")),
    ("Markus", saint("mark", "markus|marcus|marks", "markus|marcus")),
    ("Lukas", saint("luk|luc(?!ia)", "lukas|lucas", "lukas|lucas")),
    ("Lucia", saint("lucia", "lucia|lucie|lusse", "lucia|lusse\\w*")),
    ("Knut", saint("knut|knud", "knuts|knut|knuds", "knut")),
    ("Stefan (Staffan)", saint("stefan|staffan|stephan|stefanus", "stefans|staffans", "stefanus|staffan")),
    ("Tomas", saint("tomas|thomas|tomá", "tomas|thomas|tomasmäss", "tomasmäss\\w*")),
    ("Andreas (Anders)", saint("andre|anders", "anders|andreas|andersmäss", "andersmäss\\w*")),
    ("Nikolaus", saint("nikol|nicol|nils", "niklas|nikolaus|nils", "nikolaus")),
    ("Katarina", saint("katarina|katharina|catharina|karin|katrin", "katarina|katharina|karins|katrine|kathrein", "katarina|katharina")),
    ("Barbara", saint("barbara", "barbara", "barbara")),
    ("Klemens", saint("klemens|clemens|clement", "klemens|clemens", "klemens|clemens")),
    ("Simon och Judas", saint("simon|juda", "simons|simonis|judas|simon och judas", "simon och judas")),
    ("Gallus", saint("gall", "galli|gallus|galls", "gallus")),
    ("Ursula", saint("ursula", "ursula", "ursula")),
    ("Egidius", saint("egid|ägid|egidius|giles|gilles", "egidi|egidius", "egidius|ägidius")),
    ("Medardus", saint("medard", "medardus|medard", "medardus|medard")),
    ("Vitus", saint("vit(?:us|i)", "viti|vitus|veits", "vitus")),
    ("Urban", saint("urban", "urbans|urban|urbani", "urban|urbanus")),
    ("Pankratius, Servatius, Bonifatius", saint("pankra|serva|bonifa|mamert", "pankratius|servatius", "pankratius|servatius|mamertus|bonifatius|isheligon\\w*")),
    ("Sjusovarna", r"\bsjusov\w*"),
    ("Swithin", saint("swithin|swithun", "swithin|swithun", "swithin|swithun")),
    ("Vincent", saint("vincen|vinzen", "vincent|vincenti|vinzenz", "vincent|vincentius|vinzenz")),
    ("Agnes", saint("agnes", "agnes", "agnes")),
    ("Dorotea", saint("dorot", "dorothea|dorotea|dorothe", "dorotea|dorothea")),
    ("Gregorius", saint("greg", "gregorii|gregorius|gregers|gregors", "gregorius|gregorii")),
    ("Benedictus (Bengt)", saint("benedi|bengt|benedikt", "bengts|benedikts|bengt", "benedictus|benediktus")),
    ("Tiburtius", saint("tiburti", "tiburtius|tibur|tiburti", "tiburtius")),
    ("Filip och Jakob", saint("filip|philip", "filip|philip", "filip och jakob")),
    ("Franciskus", saint("franci|franz|frans", "frans|francisci", "franciskus|franciscus")),
    ("Helige övrig", TITLE + r"[a-zåäö]+"),
)

# saints outside the list: name in the sayings (and genitives) -> search
OTHER = """Josef:Saint Joseph|Valentin,Valentins:Saint Valentine|Barnabas:Saint Barnabas|Antonius:Saint Anthony the Great|Blasius:Saint Blaise
|Gorgonius:Saint Gorgonius|Adalbert,Adalberts:Saint Adalbert of Prague|Anna,Annas:Saint Anne|Sebastian:Saint Sebastian|Dionysius:Saint Denis bishop
|Agata,Agatas:Saint Agatha|Eulalias:Saint Eulalia|Kasimir:Saint Casimir|Gervasius:Saints Gervasius and Protasius|Ambrosius:Saint Ambrose
|Rochus:Saint Roch|Simeon:Saint Simeon|Julianus:Saint Julian the Hospitaller|Priska,Priskas:Saint Prisca|Eudokia,Eudoxias:Saint Eudokia
|Lambert:Saint Lambert of Maastricht|Homobonus:Saint Homobonus|Augustinus:Saint Augustine|Elias:Prophet Elijah|Pharaildis:Saint Pharaildis
|Florian:Saint Florian|Domicela:Saint Domitilla|Scholastikas:Saint Scholastica|Vitalis:Saint Vitalis|Bernhard:Saint Bernard of Clairvaux
|Dominicus:Saint Dominic|Calixtus:Pope Callixtus I|Fortunatus:Saint Fortunatus|Mokius:Saint Mocius|Hilarius:Saint Hilary of Poitiers
|Hyacint,Hyacints:Saint Hyacinth|Teresa,Teresas:Saint Teresa of Avila|Denis:Saint Denis|Elmos:Saint Elmo|Norbert:Saint Norbert
|Ludvig:Saint Louis king of France|Karl:Charlemagne|Niketas:Saint Nicetas|Cyriacus:Saint Cyriacus|Carilefus:Saint Calais|Maiolus:Saint Majolus
|Aubin:Saint Aubin|Cyricus:Saint Cyricus|Gengulfs:Saint Gangulf|Clarus:Saint Clarus|Crispinus:Saints Crispin and Crispinian|Patricks:Saint Patrick
|Alexander:Saint Alexander|Kilian:Saint Kilian|Kjelds:Saint Kjeld|Bibiana:Saint Bibiana|Victors:Saint Victor|Chad:Saint Chad
|David,Davids:Saint David of Wales|Dunstan,Dunstans:Saint Dunstan|Isidor:Saint Isidore the Farmer|Matrona:Saint Matrona
|Wenzels,Wenzelssommar:Saint Wenceslaus|Sofia:Saint Sophia martyr|Tichons:Saint Tikhon|Hedvig:Saint Hedwig|Leonard:Saint Leonard"""

PLANT_P = [(n, re.compile(p, re.I)) for n, p in PLANTS]
SAINT_P = [(n, re.compile(p, re.I)) for n, p in SAINTS]


def main() -> None:
    loaded = load()
    g, v = loaded.data, vocab(loaded.base)
    found: dict[tuple[str, str], list[tuple[str, str]]] = {}
    total = 0
    for saying in sorted(g.subjects(RDF.type, v.Saying)):
        total += 1
        sv = []
        for pred in (v.swedishText, v.modernText, v.hasText):
            sv += sorted(str(t) for t in g.objects(saying, pred) if isinstance(t, Literal) and t.language == "sv")
        for kind, patterns in (("plant", PLANT_P), ("saint", SAINT_P)):
            names = [n for n, p in patterns if any(p.search(t) for t in sv)]
            if len(names) > 1 and "Helige övrig" in names:
                names.remove("Helige övrig")
            for name in names:
                found.setdefault((kind, name), []).append((str(saying)[len(loaded.base):], sv[0]))
    with (HERE / "plants-saints.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(("kind", "name", "saying", "page"))
        for (kind, name), rows in sorted(found.items()):
            w.writerows((kind, name, t, "https://vader.vejdemo.se/" + p) for p, t in rows)
    for kind in ("plant", "saint"):
        rows = {n: r for (k, n), r in found.items() if k == kind}
        pages = {p for r in rows.values() for p, _ in r}
        print(f"{kind}: {len(pages)} of {total} sayings, {len(rows)} names: " +
              ", ".join(f"{n} {len(r)}" for n, r in sorted(rows.items(), key=lambda x: -len(x[1]))))


if __name__ == "__main__":
    main()
