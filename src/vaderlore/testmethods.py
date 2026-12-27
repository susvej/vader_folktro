"""Test recipes and observation protocols (story 4.2): ``uv run vaderlore-testmethods``.

Fills Swedish templates from the codes in ``research/testing/method-codes.jsonl`` (made by
``tools/testmethods/classify.py``) and the saying's day, month or season, and writes
``graph/outcomes/test-methods.ttl``. A saying of testability class 1 without our own test gets
a recipe naming data and method (FR-TST-08); a class-2 saying gets an observation protocol
stating season and age (FR-TST-06). Sayings with the same text share one method node.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from rdflib import RDF, URIRef

from vaderlore.graph import GRAPH_DIR, PLACEHOLDER_BASE, LoadedGraph, load, verdicts_of, vocab
from vaderlore.import_verdicts import RESEARCH_DIR

CODES = RESEARCH_DIR.parent / "testing" / "method-codes.jsonl"
ROWS = RESEARCH_DIR.parent / "content-volume" / "unique-sayings.jsonl"

MONTHS = ["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti", "september",
          "oktober", "november", "december"]
SEASON_ANCHOR = {"spring": "på våren", "summer": "på sommaren", "autumn": "på hösten", "winter": "på vintern"}
NO_ANCHOR = "vid den tid som ordspråket nämner"

# --- recipes (class 1) ------------------------------------------------------------------------

TEMPERATURE = "temperatur"
RAIN = "nederbörd"
SMHI = "smhi"  # measurements SMHI publishes that this project does not hold
NOTES = "notes"
DESCRIBED = "described"  # what a saying without a sign says about its time
HARVEST = "harvest"
PHENOLOGY = "phenology"

# sign code: (what must have happened, data needed to tell)
SIGNS = {
    "rain": ("det regnade", [RAIN]),
    "dry": ("det var uppehåll", [RAIN]),
    "clear": ("det var klart väder", [SMHI]),
    "cloudy": ("det var mulet", [SMHI]),
    "cold": ("det var kallt", [TEMPERATURE]),
    "warm": ("det var milt eller varmt", [TEMPERATURE]),
    "wind": ("det blåste hårt", [SMHI]),
    "thunder": ("det åskade", [SMHI]),
    "snow": ("det snöade eller låg snö", [SMHI]),
    "frost": ("det var frost", [SMHI]),
    "fog": ("det var dimma", [SMHI]),
    "animals_plants": ("djuren eller växterna betedde sig som ordspråket säger", [NOTES]),
    "sky": ("himlen såg ut som ordspråket säger", [NOTES]),
    "other": ("tecknet som ordspråket nämner syntes", [NOTES]),
}
# outcome code: (what to compare, data needed)
OUTCOMES = {
    "temperature": ("temperaturen", [TEMPERATURE]),
    "frost": ("frosten", [SMHI]),
    "rain": ("regnet", [RAIN]),
    "snow": ("snön", [SMHI]),
    "wind": ("vinden", [SMHI]),
    "thunder": ("åskan", [SMHI]),
    "harvest": ("skördens storlek", [HARVEST]),
    "nature": ("när djuren syntes och växterna blommade", [PHENOLOGY]),
    "weather": ("temperaturen och nederbörden", [TEMPERATURE, RAIN]),
}
DATA = {
    TEMPERATURE: "Dygnsmedeltemperatur från Uppsala (från 1722) eller Stockholm (från 1756), som finns bland projektets mätserier.",
    RAIN: "Dygnsnederbörd från Uppsala, som finns bland projektets mätserier.",
    SMHI: "Observationer från SMHI:s öppna data. Projektet har inte hämtat dem.",
    HARVEST: "Skördestatistik från Jordbruksverket eller SCB. Projektet har ingen skördestatistik.",
    PHENOLOGY: "Anteckningar om när växter och djur visar sig år för år. Projektet har inga sådana.",
    NOTES: "Egna anteckningar, år för år, om tecknet. Det finns inga mätdata om det.",
    DESCRIBED: ("Uppgifter, år för år, om det som ordspråket beskriver. Handlar det om temperatur eller nederbörd finns "
                "de bland projektets mätserier."),
}
DATASETS = {
    TEMPERATURE: ["uppsala-temperature", "stockholm-temperature"],
    RAIN: ["uppsala-precipitation-97520"],
}
BEFORE = "Bestäm före räkningen vad som ska räknas som att ordspråket slog in."


def recipe(sign: str, outcome: str, when: str) -> tuple[str, str, list[str]]:
    """(method, data, dataset slugs)."""
    if outcome == "rain_same_day":  # "goes in with rain, goes out with rain": one day, morning and evening
        method = (f"Dela upp så många år som möjligt efter om det regnade på morgonen {when} eller inte. Jämför sedan "
                  f"hur ofta det regnade på kvällen samma dag i de två grupperna. {BEFORE}")
        return method, DATA[SMHI], []
    measure, needs = OUTCOMES[outcome]
    if sign == "date_only" and outcome == "harvest":  # one harvest a year, not one a day
        method = (f"Skriv upp hur det som ordspråket beskriver var {when}, för så många år som möjligt, och jämför "
                  f"med skördens storlek samma år. {BEFORE}")
        needs = [DESCRIBED] + needs
    elif sign == "date_only" and outcome == "nature":
        method = (f"Skriv upp år för år när djuren eller växterna som ordspråket nämner visar sig, och jämför med "
                  f"vad ordspråket säger om tiden {when}. {BEFORE}")
    elif sign == "date_only" and (when == NO_ANCHOR or when in SEASON_ANCHOR.values()):  # no weeks around it
        method = (f"Ta fram uppgifter om {measure} {when} för så många år som möjligt och räkna hur ofta det blev "
                  f"som ordspråket säger. {BEFORE}")
    elif sign == "date_only":
        method = (f"Ta fram uppgifter om {measure} {when} för så många år som möjligt och jämför med veckorna "
                  f"före och efter. {BEFORE}")
    elif sign == "any_weather":
        method = (f"Notera vädret {when} för så många år som möjligt. Jämför sedan {measure} under den tid "
                  f"ordspråket nämner och se om vädret höll i sig eller kom tillbaka oftare än andra år. {BEFORE}")
    else:
        happened, sign_needs = SIGNS[sign]
        needs = sign_needs + needs
        method = (f"Dela upp så många år som möjligt efter om {happened} {when} eller inte. Jämför sedan "
                  f"{measure} efteråt i de två grupperna. {BEFORE}")
    kinds = list(dict.fromkeys(needs))
    return method, " ".join(DATA[k] for k in kinds), [d for k in kinds for d in DATASETS.get(k, [])]


# --- protocols (class 2) ----------------------------------------------------------------------

SKY_LIGHTS = "Stjärnor och norrsken syns bäst från höst till vår, regnbågar och blixtar mest från vår till höst."
ALL_YEAR = "Går att göra året om."
# type: (what to watch, season feasibility when the sign has no season of its own, children)
PROTOCOLS = {
    "evening_sky": ("hur himlen ser ut när solen går ner", ALL_YEAR,
                    "Ja, från höst till tidig vår. Inte på sommaren: solen går ner efter att barn har gått och lagt sig."),
    "morning_sky": ("hur himlen ser ut när solen går upp", ALL_YEAR,
                    "Ja, höst och vinter, när solen går upp sent. På sommaren går solen upp innan barn har vaknat."),
    "sun_moon_look": ("hur solen eller månen ser ut, till exempel om det syns en ring runt den", ALL_YEAR,
                      "Ja, men titta aldrig rakt på solen. Månen går bäst att se på höst- och vinterkvällar."),
    "moon_phase": ("vilken fas månen har", ALL_YEAR, "Ja. Det går bäst på höst- och vinterkvällar."),
    "stars_lights": ("stjärnor, norrsken, regnbågar eller andra ljus på himlen", SKY_LIGHTS,
                     "Ja. Stjärnor och norrsken på höst- och vinterkvällar, regnbågar på dagen, blixtar inifrån huset."),
    "clouds": ("molnen: hur de ser ut och vart de rör sig", ALL_YEAR, "Ja."),
    "fog_dew": ("dimma, dagg eller rimfrost", ALL_YEAR, "Ja, på morgonen före skolan eller på helger."),
    "wind": ("varifrån vinden blåser och hur hårt", ALL_YEAR, "Ja, men gå inte ut i storm."),
    "weather_now": ("vädret som ordspråket nämner", ALL_YEAR, "Ja."),
    "birds": ("hur fåglarna beter sig", ALL_YEAR, "Ja."),
    "small_animals": ("hur insekter, spindlar, grodor och andra smådjur beter sig", "Smådjuren syns bäst från vår till höst.",
                      "Ja."),
    "mammals_fish": ("hur djuren eller människorna som ordspråket nämner beter sig", ALL_YEAR,
                     "Ja, tillsammans med en vuxen nära stora eller vilda djur."),
    "plants": ("växterna som ordspråket nämner", "Växterna går att följa från vår till höst.",
               "Ja, men smaka inte på något."),
    "home_body_sound": ("tecknet inomhus, i kroppen eller bland ljuden", ALL_YEAR,
                        "Ja, men eld och spis bara tillsammans med en vuxen."),
    "other": ("tecknet som ordspråket nämner", "Beror på tecknet. Se efter när det går att se.",
              "Bara tillsammans med en vuxen, eftersom det beror på vad tecknet är."),
}
SEASONS = {
    "spring": "Tecknet går att se på våren.",
    "summer": "Tecknet går att se på sommaren.",
    "autumn": "Tecknet går att se på hösten.",
    "winter": "Tecknet går att se på vintern.",
}


# the sun rises and sets outside children's hours in these seasons, whatever the type's default says
CHILDREN_BY_SEASON = {
    ("evening_sky", "summer"): "Nej. Solen går ner efter att barn har gått och lagt sig.",
    ("evening_sky", "spring"): "Ja, men bara tidigt på våren. Senare går solen ner efter att barn har lagt sig.",
    ("morning_sky", "summer"): "Nej. Solen går upp innan barn har vaknat.",
    ("morning_sky", "spring"): "Ja, men bara tidigt på våren. Senare går solen upp innan barn har vaknat.",
}


def protocol(kind: str, horizon: str, season: str) -> tuple[str, str, str]:
    """(method, season feasibility, age feasibility)."""
    watch, all_year, children = PROTOCOLS[kind]
    if horizon == "days":
        method = (f"Följ {watch} varje dag i 30 dagar. Skriv upp varje gång tecknet syns och hur vädret blev "
                  "de följande dagarna. Skriv också upp vädret efter dagar utan tecknet, och jämför.")
    else:
        method = (f"Följ {watch} och skriv upp vad du ser och när. Skriv senare upp hur årstiden eller skörden "
                  "blev. Gör om det flera år och jämför år med tecknet och år utan.")
    return method, SEASONS.get(season, all_year), CHILDREN_BY_SEASON.get((kind, season), children)


# --- the graph ---------------------------------------------------------------------------------

def anchor(graph, saying: URIRef, v, row: dict) -> str:
    day = graph.value(saying, v.calendarDay)
    name = graph.value(saying, v.dayName)
    if day is not None:
        _, _, month, number = str(day).split("-")
        date = f"den {int(number)} {MONTHS[int(month) - 1]}"
        return f"{date} ({name})" if name else date
    if name:
        return f"vid {name}"
    if str(row.get("month") or "").isdigit():
        return f"i {MONTHS[int(row['month']) - 1]}"
    return SEASON_ANCHOR.get(row.get("season"), NO_ANCHOR)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def own_test(graph, saying: URIRef, base: str) -> bool:
    v = vocab(base)
    return any((verdict, v.hasBasis, URIRef(base + "basis/own-test")) in graph
               for verdict in verdicts_of(graph, saying, base))


def methods(loaded: LoadedGraph, codes: dict[str, dict], rows: dict[str, dict]) -> tuple[dict, dict, Counter]:
    """({method slug: node}, {saying slug: method slug}, count of what was left out)."""
    g, v, base = loaded.data, vocab(loaded.base), loaded.base
    nodes, links, left = {}, {}, Counter()
    for saying in sorted(g.subjects(RDF.type, v.Saying), key=str):
        slug = str(saying).rsplit("/", 1)[-1]
        cls = str(g.value(saying, v.hasTestabilityClass)).rsplit("/", 1)[-1]
        if cls not in ("historical-data", "observation") or (cls == "historical-data" and own_test(g, saying, base)):
            continue
        code = codes.get(slug)
        if code is None or code["cls"] != cls or "none" in (code.get("outcome"), code.get("type")):
            left["not coded" if code is None or code["cls"] != cls else "coded as impossible to test"] += 1
            continue
        if cls == "historical-data":
            when = anchor(g, saying, v, rows.get(code.get("uid"), {}))
            method, data, datasets = recipe(code["sign"], code["outcome"], when)
            node = {"kind": "TestRecipe", "hasDescription": method, "hasDataDescription": data, "datasets": datasets}
            prefix = "recipe"
        else:
            method, season, children = protocol(code["type"], code["horizon"], code["season"])
            node = {"kind": "ObservationProtocol", "hasDescription": method, "hasSeasonFeasibility": season,
                    "hasChildFeasibility": children}
            prefix = "protocol"
        name = f"{prefix}-{hashlib.sha1(json.dumps(node, sort_keys=True).encode()).hexdigest()[:10]}"
        nodes[name], links[slug] = node, name
    return nodes, links, left


def turtle(nodes: dict, links: dict, base: str) -> str:
    lines = [
        "# Generated by vaderlore-testmethods (story 4.2). Do not edit by hand: run it again.",
        "",
        f"@prefix :        <{base}> .",
        f"@prefix saying:  <{base}saying/> .",
        f"@prefix method:  <{base}method/> .",
        f"@prefix dataset: <{base}dataset/> .",
        "",
    ]
    for name, node in sorted(nodes.items()):
        pairs = [f"a :TestMethod , :{node['kind']}"]
        pairs += [f":{key} {json.dumps(value, ensure_ascii=False)}@sv" for key, value in node.items()
                  if key not in ("kind", "datasets")]
        pairs += [":usesDataset " + " , ".join(f"dataset:{d}" for d in node["datasets"])] if node.get("datasets") else []
        lines.append(f"method:{name}\n    " + " ;\n    ".join(pairs) + " .\n")
    lines += [f"saying:{slug} :hasPossibleTestMethod method:{name} ." for slug, name in sorted(links.items())]
    return "\n".join(lines) + "\n"


def write(graph_dir: Path | str = GRAPH_DIR, codes: Path = CODES, rows: Path = ROWS) -> tuple[dict, dict, Counter]:
    loaded = load(graph_dir)
    nodes, links, left = methods(loaded, {c["id"]: c for c in read_jsonl(codes)},
                                 {r["unique_id"]: r for r in read_jsonl(rows)})
    out = Path(graph_dir) / "outcomes" / "test-methods.ttl"
    out.parent.mkdir(exist_ok=True)
    # Written with the placeholder base, as every graph file is (OQ-09).
    out.write_text(turtle(nodes, links, PLACEHOLDER_BASE), encoding="utf-8", newline="\n")
    return nodes, links, left


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="vaderlore-testmethods", description=__doc__.splitlines()[0])
    parser.add_argument("graph_dir", nargs="?", default=str(GRAPH_DIR), help="graph directory (default: graph/)")
    args = parser.parse_args(argv)
    nodes, links, left = write(args.graph_dir)
    kinds = Counter(nodes[n]["kind"] for n in links.values())
    print(f"recipes: {kinds['TestRecipe']} sayings; protocols: {kinds['ObservationProtocol']} sayings; "
          f"{len(nodes)} distinct methods; left without: {dict(left) or 'none'}")
    return 0
