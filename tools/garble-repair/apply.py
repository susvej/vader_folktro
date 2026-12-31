"""The second round of garbled sayings: the 35 suspects outside Korp (2026-12-31).

    uv run python tools/garble-repair/apply.py

Claude read the flagged wordings and checked the damaged ones against the scan of the card or
page. Most were false alarms (old punctuation, dialect, "=" glosses). Writes corrections-scans.jsonl
and comments-scans.jsonl in content-volume/digests/ and adds to research/modern-swedish/verify-fixes.json.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "_bmad-output" / "initiative-vaderlore-och-historia" / "research"
DIGESTS = RUN / "content-volume" / "digests"
MODERN = RUN / "modern-swedish" / "verify-fixes.json"
BY = {"by": "claude", "date": "2026-12-31"}

# (unique_id, saying ID prefix, [(damaged, as on the scan), ...])
FIXES = [
    ("u13260", "da-bad-bannt-om-ovader", [("2I:sta", "21:sta")]),
    ("u06561", "ibland-star-nyet-ratt-upp", [(" (#)", "")]),
    ("u06562", "men-sa-finns-det-ett-annat", [(" (#)", "")]),
    ("u06541", "nar-adalsbleka-visar-sig", [(" (#########)", "")]),
    ("u06533", "om-det-blir-regn-i-standdygnen", [(" (#########)", "")]),
    ("u06759", "nar-inte-bartolomeus-far-huden", [("###", "torr")]),
    ("u13167", "nar-jag-var-barn-horde-jag", [("###", "skrek")]),
    ("u04368", "nar-det-om-sommaren-regnar-medan", [("«{ daff", "«i dag"), ("gästahud i htmmelen", "gästabud i himmelen")]),
    ("u13151", "galer-han-pa-bar-kvist", [("årCt", "året")]),
    ("u06668", "a-gror-solen-lyser-svagt", [("Ä gror”", "”Ä gror”")]),
]
MOON = "På uppteckningskortet står här en liten teckning av månskäran."
SOUNDS = "På uppteckningskortet står här också det lokala uttalet i ljudskrift, som inte kan återges."
COMMENTS = {"u06561": MOON, "u06562": MOON, "u06541": SOUNDS, "u06533": SOUNDS}

# Modern Swedish and explanations of the same suspects: {saying ID prefix: fields}
TEXTS = {
    "men-sa-finns-det-ett-annat": {"modern": "Men så finns det ett annat slags nymåne som ligger mer på kant och inte har några horn; det ska ha med sig mulen och regnig väderlek."},
    "om-det-blir-regn-i-standdygnen": {"modern": "Om det blir regn under stånddygnen, så kommer det rost på kornet (säden)."},
    "nar-adalsbleka-visar-sig": {"explanation": "Ådalsbleka är enligt uppteckningen ett ljust moln som ibland stiger upp i riktning mot Ådalsliden.", "interpretation": False},
    "nar-jag-var-barn-horde-jag": {"explanation": "Gasten var enligt berättaren en konstig fågel som man sällan fick se."},
    "a-gror-solen-lyser-svagt": {"modern": "”Det gror” (solen lyser svagt och grumligt genom molnen). ”Det väntas nederbörd.”"},
    "a-om-roten-rotmanaden-gar-torr": {"modern": "Och om rötmånaden går torr in, så går den våt ut, sade alltid de gamla."},
    "om-roken-slor-ner-ot-backen": {"modern": "Om röken slår ner mot marken, blir det oväder."},
    "taga-pa-ny-ger-skidda": {"modern": "Dimma vid nymåne ger uselt väder och regn."},
    "mars-kajrar-tade": {"modern": "”Mars kör gödsel” (snön göder)."},
}


def saying(prefix):
    """(ID, wording) of the one Swedish saying whose ID starts with ``prefix``."""
    path, = (ROOT / "graph" / "sayings" / "sv").glob(f"{prefix}*.ttl")
    text = re.search(r':hasText "((?:[^"\\]|\\.)*)"', path.read_text(encoding="utf-8")).group(1)
    return path.stem, json.loads(f'"{text}"')


def write(name, rows):
    (DIGESTS / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                                encoding="utf-8", newline="\n")


def main():
    path = DIGESTS / "corrections-scans.jsonl"
    if not path.exists():  # "was" is the imported wording, gone from the graph after an import
        rows = []
        for uid, prefix, changes in FIXES:
            _, was = saying(prefix)
            text = was
            for old, new in changes:
                assert text.count(old) == 1, (prefix, old)
                text = text.replace(old, new)
            rows.append({"unique_id": uid, "was": was, "text": text} | BY)
        write(path.name, rows)
    write("comments-scans.jsonl", [{"unique_id": u, "comment": c} | BY for u, c in COMMENTS.items()])
    fixes = json.loads(MODERN.read_text(encoding="utf-8"))
    for prefix, fields in TEXTS.items():
        fixes.setdefault(saying(prefix)[0], {}).update(fields)
    MODERN.write_text(json.dumps(fixes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
