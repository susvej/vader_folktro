"""Our own tests of sayings on historical series: ``uv run vaderlore-owntests`` (story 4.4).

The claims, rules and thresholds are in ``research/own-tests/tests.toml``, committed before
anything was computed; an uncommitted change there stops the run. For every test and every
variant the script works out, year by year, whether the sign occurred and whether the
outcome followed, and compares the two groups of years. It writes:

* ``data/derived/own-tests/<test>[-<variant>].csv``: the per-year table;
* ``graph/results/own-tests.ttl``: one ``sosa:Observation`` per test, variant and period,
  with provenance to the run, the script and the raw dataset (INV-2);
* ``research/own-tests/results.json``: what our verdicts say, read by
  ``vaderlore-import-verdicts``.

A year with a missing day in one of its windows is left out and counted; nothing is filled
in (FR-TST-07). Raw series stay files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import tomllib
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from rdflib import URIRef

from vaderlore.check import check_graph
from vaderlore.graph import PLACEHOLDER_BASE, REPO_ROOT, SHAPES_SUBDIR, LoadedGraph, configured_base
from vaderlore.pipeline import (
    CF_AIR_TEMPERATURE, CF_PRECIPITATION, CSV_MEDIA_TYPE, DERIVED_SUBDIR, PipelineError, RawInput,
    ScriptState, _checksum, _graph_without, _iri, _join, _lang, _shapes, _typed, _unsupported, _write_all,
    raw_input, script_state, script_version, sha256_of,
)
from vaderlore.series import (
    SeriesError, parse_dwd_daily, parse_hadcet, parse_hadcet_min, parse_hadewp, parse_smhi_precipitation, parse_stockholm_minmax,
    parse_stockholm_temperature, parse_uppsala_temperature,
)

RESEARCH = REPO_ROOT / "_bmad-output" / "initiative-vaderlore-och-historia" / "research" / "own-tests"
DEFINITIONS = RESEARCH / "tests.toml"
RESULTS_JSON = RESEARCH / "results.json"
JANUARY_DEFINITIONS = RESEARCH / "tests-january.toml"
JANUARY_RESULTS_JSON = RESEARCH / "results-january.json"
RESULTS_TTL = "own-tests.ttl"
JANUARY_TTL = "own-tests-january.ttl"
FEBRUARY_DEFINITIONS = RESEARCH / "tests-february.toml"
FEBRUARY_RESULTS_JSON = RESEARCH / "results-february.json"
FEBRUARY_TTL = "own-tests-february.ttl"
CSV_SUBDIR = "own-tests"
UNIT_PERCENT = "http://qudt.org/vocab/unit/PERCENT"
Z95 = 1.959963984540054

PARSERS = {
    "uppsala-temperature": parse_uppsala_temperature,
    "stockholm-temperature": parse_stockholm_temperature,
    "uppsala-precipitation-97520": parse_smhi_precipitation,
    "stockholm-temperature-minmax": parse_stockholm_minmax,
    "dwd-potsdam-daily": parse_dwd_daily,
    "hadcet-daily-mean": parse_hadcet,
    "hadcet-daily-min": parse_hadcet_min,
    "hadewp-daily": parse_hadewp,
}
VALUE_SV = {"stammer": "stämmer", "stammer-delvis": "stämmer delvis", "stammer-inte": "stämmer inte",
            "kan-ej-avgoras": "går inte att avgöra"}


class OwnTestError(Exception):
    """The tests cannot be run as they stand."""


# --- Windows and yearly values ---------------------------------------------------------------

def _month_day(text: str) -> tuple[int, int]:
    month, day = text.split("-")
    return int(month), int(day)


def window_days(window: dict, year: int, shift: int = 0) -> list[date]:
    """The days of ``window`` for the tested ``year``. A ``from`` later in the calendar than
    ``to`` starts the year before; ``to = "02-29"`` is the last day of February."""
    (fm, fd), (tm, td) = _month_day(window["from"]), _month_day(window["to"])
    first = date(year - 1 if (fm, fd) > (tm, td) else year, fm, fd)
    last = date(year, 3, 1) - timedelta(days=1) if (tm, td) == (2, 29) else date(year, tm, td)
    first, last = first + timedelta(days=shift), last + timedelta(days=shift)
    return [first + timedelta(days=i) for i in range((last - first).days + 1)]


def yearly_values(daily: dict[date, float], window: dict, rain_day_mm: float, shift: int = 0
                  ) -> tuple[dict[int, float], list[int]]:
    """``(value by year, years left out)``. A year with any missing day is left out. Years
    in which the series has no day of the window at all are outside it, not left out."""
    values: dict[int, float] = {}
    incomplete: list[int] = []
    if not daily:
        return values, incomplete
    for year in range(min(daily).year, max(daily).year + 2):
        days = window_days(window, year, shift)
        present = [daily[d] for d in days if d in daily]
        if not present:
            continue
        if len(present) != len(days):
            incomplete.append(year)
            continue
        kind = window["kind"]
        if kind == "mean":
            values[year] = sum(present) / len(present)
        elif kind == "total":
            values[year] = sum(present)
        elif kind == "rain_days":
            values[year] = float(sum(1 for x in present if x >= rain_day_mm))
        elif kind == "any_rain":
            values[year] = float(any(x >= rain_day_mm for x in present))
        else:
            raise OwnTestError(f"unknown window kind {kind!r}")
    return values, incomplete


def normals(values: dict[int, float], n: int) -> dict[int, float]:
    """For each year, the mean of the ``n`` surrounding years that have a value: ``n/2``
    before and after, the year itself left out; at the ends, the nearest ``n``."""
    years = sorted(values)
    if len(years) <= n:
        raise OwnTestError(f"{len(years)} years are too few for a normal of {n} years")
    out = {}
    for i, year in enumerate(years):
        start = min(max(i - n // 2, 0), len(years) - n - 1)
        around = [values[y] for y in years[start:start + n + 1] if y != year]
        out[year] = math.fsum(around) / len(around)
    return out


def occurred(window: dict, values: dict[int, float], n: int) -> dict[int, tuple[float, float | None, bool]]:
    """year -> (value, normal, whether the sign or outcome occurred)."""
    if window["kind"] == "any_rain":
        return {y: (x, None, x == 1.0) for y, x in values.items()}
    normal = normals(values, n)
    direction = window["direction"]
    # Rounding keeps float noise from deciding a tie: a value equal to its normal is neither.
    def above(x: float, m: float) -> bool:
        return round(x - m, 9) > 0 if direction == "above" else round(m - x, 9) > 0
    return {y: (x, normal[y], above(x, normal[y])) for y, x in values.items()}


@dataclass(frozen=True)
class Row:
    year: int
    sign_value: float
    sign_normal: float | None
    sign: bool
    outcome_value: float
    outcome_normal: float | None
    outcome: bool


def per_year(sign_window: dict, outcome_window: dict, daily: dict[date, float], rules: dict, shift: int = 0
             ) -> tuple[list[Row], set[int]]:
    """The per-year table and the years left out for a missing day."""
    signs, gaps_a = yearly_values(daily, sign_window, rules["rain_day_mm"], shift)
    outs, gaps_b = yearly_values(daily, outcome_window, rules["rain_day_mm"], shift)
    s = occurred(sign_window, signs, rules["normal_years"])
    o = occurred(outcome_window, outs, rules["normal_years"])
    rows = [Row(y, *s[y], *o[y]) for y in sorted(s.keys() & o.keys())]
    left_out = {y for y in gaps_a if y in outs or y in gaps_b} | {y for y in gaps_b if y in signs or y in gaps_a}
    return rows, left_out


# --- Statistics ----------------------------------------------------------------------------

def wilson(k: int, n: int) -> tuple[float, float]:
    p = k / n
    d = 1 + Z95 ** 2 / n
    centre = (p + Z95 ** 2 / (2 * n)) / d
    half = Z95 * math.sqrt(p * (1 - p) / n + Z95 ** 2 / (4 * n * n)) / d
    return centre - half, centre + half


def newcombe(a: int, n1: int, c: int, n2: int) -> tuple[float, float, float]:
    """``(d, low, high)`` for d = a/n1 - c/n2 (Newcombe 1998, method 10)."""
    p1, p2 = a / n1, c / n2
    l1, u1 = wilson(a, n1)
    l2, u2 = wilson(c, n2)
    d = p1 - p2
    return d, d - math.hypot(p1 - l1, u2 - p2), d + math.hypot(u1 - p1, p2 - l2)


def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Exact p of the 2x2 table ``[[a, b], [c, d]]``: the sum of all tables with the same
    margins that are no more probable than the observed one."""
    row1, row2, col1 = a + b, c + d, a + c
    total = math.comb(row1 + row2, col1)
    def weight(x: int) -> int:
        return math.comb(row1, x) * math.comb(row2, col1 - x)
    observed = weight(a)
    return sum(weight(x) for x in range(max(0, col1 - row2), min(row1, col1) + 1) if weight(x) <= observed) / total


def holm(ps: list[float]) -> list[float]:
    order = sorted(range(len(ps)), key=ps.__getitem__)
    out, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = running
    return out


@dataclass
class Summary:
    n: int
    sign_years: int
    with_sign: float  # P(outcome | sign)
    without_sign: float
    d: float
    low: float
    high: float
    p: float
    left_out: int
    first_year: int
    last_year: int
    d_variance: float


def summarise(rows: list[Row], left_out: int) -> Summary:
    a = sum(1 for r in rows if r.sign and r.outcome)
    n1 = sum(1 for r in rows if r.sign)
    c = sum(1 for r in rows if not r.sign and r.outcome)
    n2 = len(rows) - n1
    if not n1 or not n2:
        raise OwnTestError("every year, or no year, has the sign: there is nothing to compare")
    d, low, high = newcombe(a, n1, c, n2)
    p1, p2 = a / n1, c / n2
    return Summary(len(rows), n1, p1, p2, d, low, high, fisher_two_sided(a, n1 - a, c, n2 - c), left_out,
                   rows[0].year, rows[-1].year, p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)


def difference_p(early: Summary, late: Summary) -> float:
    """Two-sided p of the difference between the two periods' d (z test, unpooled)."""
    se = math.sqrt(early.d_variance + late.d_variance)
    if se == 0:
        return 1.0 if early.d == late.d else 0.0
    return math.erfc(abs(early.d - late.d) / se / math.sqrt(2))


def verdict(d: float, p: float, p_corrected: float, high: float, rules: dict) -> str:
    """The fixed rule of tests.toml, checked in order."""
    alpha, effect = rules["alpha"], rules["min_effect"]
    if d >= effect - 1e-12 and p_corrected < alpha:
        return "stammer"
    if d > 0 and (p_corrected < alpha or p < alpha):
        return "stammer-delvis"
    if high < rules["max_top"] or (d < 0 and p_corrected < alpha):
        return "stammer-inte"
    return "kan-ej-avgoras"


# --- Running the definitions ----------------------------------------------------------------

@dataclass
class Variant:
    id: str  # "main" or the variant's id
    label: str
    series: str  # key in [series]
    sign: dict
    outcome: dict
    shift: int
    rows: list[Row] = field(default_factory=list)
    summary: Summary | None = None


@dataclass
class TestRun:
    definition: dict
    variants: list[Variant]
    early: Summary
    late: Summary
    p_corrected: float = 1.0
    period_p: float = 1.0
    period_p_corrected: float = 1.0
    value: str = ""
    history: Variant | None = None  # with today_from: main is today's, this the historical one
    p_history: float = 1.0
    history_value: str = ""

    @property
    def main(self) -> Variant:
        return self.variants[0]


def all_variants(run: TestRun) -> list[Variant]:
    """Today's result (or the only one), the historical one, then the side results."""
    return [run.variants[0], *([run.history] if run.history else []), *run.variants[1:]]


def variants_of_test(test: dict) -> list[Variant]:
    main = Variant("main", "Huvudprövningen", test["series"], test["sign"], test["outcome"], 0)
    out = [main]
    for v in test.get("variant", []):
        out.append(Variant(v["id"], v["label"], v.get("series", main.series), main.sign | v.get("sign", {}),
                           main.outcome | v.get("outcome", {}), v.get("shift_days", 0)))
    return out


def run_tests(definitions: dict, daily: dict[str, dict[date, float]]) -> list[TestRun]:
    """``daily`` holds one day -> value mapping per key of ``[series]``."""
    rules = definitions["rules"]
    runs = []
    for test in definitions["test"]:
        variants = variants_of_test(test)
        for v in variants:
            v.rows, left_out = per_year(v.sign, v.outcome, daily[v.series], rules, v.shift)
            v.summary = summarise(v.rows, len(left_out))
            if v.id == "main":
                gaps = left_out
        rows, history = variants[0].rows, None
        if "today_from" in rules:  # two verdicts: all years historically, the recent ones for today
            history = Variant("historiskt", "", test.get("history_series", test["series"]), test["sign"],
                              test["outcome"], 0)
            history.rows, gaps = per_year(history.sign, history.outcome, daily[history.series], rules)
            history.summary = summarise(history.rows, len(gaps))
            main, since = variants[0], rules["today_from"]
            history_gaps = gaps
            _, main_gaps = per_year(main.sign, main.outcome, daily[main.series], rules)
            main.rows = [r for r in main.rows if r.year >= since]
            main.summary = summarise(main.rows, sum(1 for y in main_gaps if y >= since))
            main.label = f"I dag: Sverige från {since}"
            rows, gaps = history.rows, history_gaps
        early = summarise([r for r in rows if r.year <= rules["early_to"]],
                          sum(1 for y in gaps if y <= rules["early_to"]))
        late = summarise([r for r in rows if r.year >= rules["late_from"]],
                         sum(1 for y in gaps if y >= rules["late_from"]))
        runs.append(TestRun(test, variants, early, late, history=history))
    for run, p in zip(runs, holm([r.main.summary.p for r in runs])):
        run.p_corrected = p
    histories = [r for r in runs if r.history]
    for run, p in zip(histories, holm([r.history.summary.p for r in histories])):
        run.p_history = p
    for run in runs:
        short = min(run.early.n, run.late.n) < rules.get("min_years", 0)
        run.period_p = 1.0 if short else difference_p(run.early, run.late)
    for run, p in zip(runs, holm([r.period_p for r in runs])):
        run.period_p_corrected = p
        s = run.main.summary
        run.value = verdict(s.d, s.p, run.p_corrected, s.high, rules)
        if run.history:
            h = run.history.summary
            run.history_value = verdict(h.d, h.p, run.p_history, h.high, rules)
    return runs


# --- Text filled with numbers (no copying by hand) -------------------------------------------

def percent(x: float) -> str:
    return f"{round(100 * x)}"


def points(x: float) -> str:
    value = round(100 * x)
    return f"+{value}" if value > 0 else (f"−{-value}" if value < 0 else "0")


def p_text(p: float) -> str:
    return "under 0,001" if p < 0.001 else f"{p:.3f}".replace(".", ",")


def verdict_texts(run: TestRun, rules: dict, place: str, tests_run: int) -> dict:
    """The Swedish comment, uncertainty and conditions of our verdict."""
    t, s = run.definition, run.main.summary
    significant = ("även efter korrektion för att vi har gjort flera test" if run.p_corrected < rules["alpha"]
                   else "men inte efter korrektion för att vi har gjort flera test" if s.p < rules["alpha"]
                   else "och skillnaden kan vara slump")
    p_value = p_text(s.p)
    p_value = f"p {p_value}" if p_value.startswith("under") else f"p = {p_value}"
    comment = (
        f"Vi räknade {s.n} år ({s.first_year}–{s.last_year}, {place}). När {t['sign']['sv']} "
        f"({s.sign_years} år) gällde det att {t['outcome']['sv']} i {percent(s.with_sign)} procent av åren, "
        f"annars i {percent(s.without_sign)} procent. Skillnaden är {points(s.d)} procentenheter "
        f"(95 % intervall {points(s.low)} till {points(s.high)}), {p_value}, {significant}."
    )
    if run.value == "stammer-inte" and s.d > 0:
        comment += (f" Intervallets övre gräns ligger under {percent(rules['max_top'])} procentenheter, "
                    "så något samband av betydelse finns inte.")
    uncertainty = (
        f"Intervallet för skillnaden är {points(s.low)} till {points(s.high)} procentenheter. "
        f"Ett test på en ort ({place}), med vår egen tolkning av ordspråket; {tests_run} test har gjorts."
    )
    # A result that depends on a choice says so: variants whose interval reaches zero.
    weaker = [v.label for v in run.variants
              if v.id != "main" and (s.low > 0 or s.high < 0) and v.summary.low <= 0 <= v.summary.high]
    if weaker:
        uncertainty += (" Med andra val är skillnaden inte längre säker (intervallet innehåller noll): "
                        + "; ".join(weaker) + ".")
    conditions = []
    if run.period_p_corrected < rules["alpha"]:
        conditions.append(
            f"Sambandet skiljer sig mellan perioderna: skillnaden var {points(run.early.d)} procentenheter "
            f"till och med {rules['early_to']} och {points(run.late.d)} från {rules['late_from']}.")
    return {"comment": comment, "uncertainty": uncertainty, "conditions": conditions}


def both_texts(run: TestRun, definitions: dict, tests_run: int) -> dict:
    """The texts of today's verdict, with the historical one under ``history``."""
    rules, series = definitions["rules"], definitions["series"]
    place = series[run.main.series]["place"].capitalize()
    if not run.history:
        return verdict_texts(run, rules, place, tests_run)
    # The difference between the periods belongs to the historical verdict; variants run on all years.
    today = verdict_texts(replace(run, variants=[run.main], period_p_corrected=1.0), rules, place, tests_run)
    history_place = series[run.history.series]["place"].capitalize()
    history = verdict_texts(replace(run, variants=[run.history, *run.variants[1:]], p_corrected=run.p_history,
                                    value=run.history_value), rules, history_place, tests_run)
    return today | {"history": {"value": run.history_value, "result": f"own-test-{run.definition['id']}-historiskt",
                                **history}}


def results_json(runs: list[TestRun], definitions: dict, drafted: str) -> str:
    tests = []
    for run in runs:
        t = run.definition
        tests.append({
            "id": t["id"], "saying": t["saying"], "value": run.value, "drafted": drafted,
            "literal_claim": t["literal_claim"], "testable_claim": t["testable_claim"],
            "result": f"own-test-{t['id']}",
            **both_texts(run, definitions, len(runs)),
        })
    return json.dumps({"tests": tests}, ensure_ascii=False, indent=1) + "\n"


def method_text(rules: dict, tests_run: int, note: str | None = None, changes: list[str] = ()) -> str:
    """How a test is computed, with the numbers of the fixed rules, for its page: what the test
    leaves out of the saying (``note``) and any rule changed after the rules were fixed."""
    effect, top = percent(rules["min_effect"]), percent(rules["max_top"])
    rain = f"{rules['rain_day_mm']:g}".replace(".", ",")
    before = f"{note} " if note else ""
    after = f" Ändrat efter att reglerna bestämdes: {' '.join(changes)}" if changes else ""
    return before + (
        "För varje år räknade vi fram tecknet och utfallet ur dygnsvärdena. Normalvärdet för ett år är "
        f"medelvärdet av de {rules['normal_years']} omgivande åren, utan året självt. Ett värde som är lika med "
        f"normalvärdet räknas varken som över eller under. En regndag är ett dygn med minst {rain} mm nederbörd. "
        "Ett år där någon dag saknas i en period lämnas utanför; inget fylls i. Vi jämför hur ofta utfallet "
        "inträffade år med tecknet och år utan. Osäkerheten är ett 95-procentigt intervall för skillnaden "
        f"(Newcombes metod), p-värdet kommer från Fishers exakta test, och eftersom vi har gjort {tests_run} test "
        "korrigeras p-värdena för det (Holms metod). Regeln bestämdes före räkningen. Stämmer: skillnaden är minst "
        f"{effect} procentenheter åt det håll ordspråket säger och håller efter korrektionen. Stämmer delvis: den "
        "går åt rätt håll men är mindre än så, eller håller bara före korrektionen. Stämmer inte: den går åt "
        f"motsatt håll och håller efter korrektionen, eller intervallets övre gräns ligger under {top} "
        "procentenheter. Annars: Kan ej avgöras. Vi jämför också åren till och med "
        f"{rules['early_to']} med åren från {rules['late_from']}."
        + (f" Varje ordspråk får två bedömningar: en för i dag (Sverige från {rules['today_from']}) och en "
           "historisk (alla år, där ordspråket sades); de två slagen korrigeras var för sig."
           if "today_from" in rules else "")
    ) + after


# --- CSV and Turtle -------------------------------------------------------------------------

def csv_name(test_id: str, variant_id: str) -> str:
    return f"{test_id}.csv" if variant_id == "main" else f"{test_id}-{variant_id}.csv"


def csv_bytes(rows: list[Row]) -> bytes:
    def num(x: float | None) -> str:
        return "" if x is None else f"{x:.3f}"
    lines = ["year,sign_value,sign_normal,sign,outcome_value,outcome_normal,outcome"]
    lines += [",".join([str(r.year), num(r.sign_value), num(r.sign_normal), str(int(r.sign)),
                        num(r.outcome_value), num(r.outcome_normal), str(int(r.outcome))]) for r in rows]
    return ("\n".join(lines) + "\n").encode("utf-8")


def _decimal(x: float, places: int) -> str:
    return _typed(f"{x:.{places}f}", "decimal")


def turtle_header(run_id: str, raws: dict[str, RawInput], base: str, state: ScriptState,
                  started: datetime, ended: datetime) -> list[str]:
    """Prefixes, the script and the run of one results file."""
    ended_lex = ended.strftime("%Y-%m-%dT%H:%M:%SZ")
    ex = PLACEHOLDER_BASE
    out = [
        "# Generated by `uv run vaderlore-owntests` (story 4.4). Do not edit by hand: rerun it.",
        "# Our own tests, with provenance; the per-year tables are in data/derived/own-tests/.",
        "",
        f"@prefix :          <{ex}> .",
    ]
    out += [f"@prefix {p}: <{ex}{p}/> ." for p in ("dataset", "script", "procedure", "run", "result", "place", "agent")]
    out += [
        "@prefix sosa:   <http://www.w3.org/ns/sosa/> .",
        "@prefix prov:   <http://www.w3.org/ns/prov#> .",
        "@prefix dcat:   <http://www.w3.org/ns/dcat#> .",
        "@prefix dct:    <http://purl.org/dc/terms/> .",
        "@prefix spdx:   <http://spdx.org/rdf/terms#> .",
        "@prefix time:   <http://www.w3.org/2006/time#> .",
        "@prefix qudt:   <http://qudt.org/schema/qudt/> .",
        "@prefix schema: <https://schema.org/> .",
        "@prefix rdfs:   <http://www.w3.org/2000/01/rdf-schema#> .",
        "@prefix xsd:    <http://www.w3.org/2001/XMLSchema#> .",
        "",
        "script:vaderlore-owntests",
        "    a schema:SoftwareSourceCode , prov:Entity ;",
        f"    rdfs:label {_lang('vaderlore-owntests (src/vaderlore/owntests.py)', 'en')} ;",
    ]
    if state.repository:
        out.append(f"    schema:codeRepository <{state.repository}> ;")
    used = [_iri(r.distribution, base) for r in raws.values()] + ["script:vaderlore-owntests"]
    out += [
        f"    schema:version {_typed(script_version(), 'token')} ;",
        f"    :gitCommit {_typed(state.commit, 'token')} .",
        "",
        run_id,
        "    a prov:Activity ;",
        f"    rdfs:label {_lang(f'Körning av vaderlore-owntests {ended_lex}', 'sv')} ;",
        f"    prov:used {_join(used)} ;",
        "    prov:wasAssociatedWith agent:vaderlore ;",
        f"    prov:startedAtTime {_typed(started.strftime('%Y-%m-%dT%H:%M:%SZ'), 'dateTime')} ;",
        f"    prov:endedAtTime {_typed(ended_lex, 'dateTime')} ;",
        f"    :uncommittedChanges {_typed('true' if state.dirty else 'false', 'boolean')} .",
    ]
    return out


def observation_lines(*, name: str, title: str, label: str, test_id: str, variant_id: str, place: str,
                      observed: str, s: Summary, source: str, ended_lex: str, run_id: str,
                      extra: list[str], p_places: int = 6) -> list[str]:
    """One result of a test as a sosa:Observation. ``extra`` holds further predicate lines,
    the last of which may state prov:wasDerivedFrom; without one, the source is stated."""
    pairs = [
        "    a sosa:Observation , prov:Entity ;",
        f"    rdfs:label {_lang(title + ': ' + label, 'sv')} ;",
        f"    :testId {_typed(test_id, 'token')} ;",
        f"    :testVariant {_typed(variant_id, 'token')} ;",
        f"    sosa:hasFeatureOfInterest place:{place} ;",
        f"    sosa:observedProperty <{observed}> ;",
        f"    sosa:usedProcedure procedure:own-test-{test_id} ;",
        "    sosa:phenomenonTime [",
        "        a time:Interval ;",
        f"        time:hasBeginning [ a time:Instant ; time:inXSDDate {_typed(f'{s.first_year}-01-01', 'date')} ] ;",
        f"        time:hasEnd [ a time:Instant ; time:inXSDDate {_typed(f'{s.last_year}-12-31', 'date')} ]",
        "    ] ;",
        f"    :sampleSize {_typed(str(s.n), 'integer')} ;",
        f"    :signYears {_typed(str(s.sign_years), 'integer')} ;",
        f"    :yearsLeftOut {_typed(str(s.left_out), 'integer')} ;",
        f"    :rateWithSign {_decimal(100 * s.with_sign, 1)} ;",
        f"    :rateWithoutSign {_decimal(100 * s.without_sign, 1)} ;",
        f"    :intervalLow {_decimal(100 * s.low, 1)} ;",
        f"    :intervalHigh {_decimal(100 * s.high, 1)} ;",
        f"    :pValue {_decimal(s.p, p_places)} ;",
    ]
    pairs += extra or [f"    prov:wasDerivedFrom {source} ;"]
    pairs += [
        "    sosa:hasResult [",
        "        a qudt:QuantityValue ;",
        f"        qudt:numericValue {_decimal(100 * s.d, 1)} ;",
        f"        qudt:unit <{UNIT_PERCENT}>",
        "    ] ;",
        f"    sosa:resultTime {_typed(ended_lex, 'dateTime')} ;",
        f"    prov:wasGeneratedBy {run_id} .",
    ]
    return ["", f"result:{name}", *pairs]


def operationalisation(test: dict, series_labels: list[str]) -> str:
    """What stands for the saying's words: the sign, the outcome and the series read."""
    sign = f"Tecken: {test['sign']['sv']}. " if "sign" in test else ""
    outcome = test["outcome"]["sv"]
    note = f" {test['note']}" if test.get("note") else ""
    return f"{sign}Utfall: {outcome}. Mätserier: {'; '.join(dict.fromkeys(series_labels))}.{note}"


def results_turtle(runs: list[TestRun], definitions: dict, raws: dict[str, RawInput], csvs: dict[str, bytes],
                   base: str, state: ScriptState, started: datetime, ended: datetime) -> str:
    stamp = ended.strftime("%Y%m%dT%H%M%SZ")
    run_id = f"run:own-tests-{stamp}"
    ended_lex = ended.strftime("%Y-%m-%dT%H:%M:%SZ")
    issued = ended.date().isoformat()
    ex = PLACEHOLDER_BASE
    out = turtle_header(run_id, raws, base, state, started, ended)
    for run in runs:
        t = run.definition
        out += [
            "",
            f"procedure:own-test-{t['id']}",
            "    a sosa:Procedure , prov:Plan ;",
            f"    rdfs:label {_lang(t['title'], 'sv')} ;",
            f"    rdfs:comment {_lang(t['testable_claim'], 'sv')} ;",
            f"    dct:description {_lang(method_text(definitions["rules"], len(runs), t.get("note"), definitions.get("changes", [])), 'sv')} ;",
            f"    :operationalisation {_lang(operationalisation(t, [definitions['series'][v.series]['label'] for v in (run.main, run.history) if v]), 'sv')} .",
        ]
        raw = raws[definitions["series"][run.main.series]["dataset"]]
        variants = all_variants(run)
        for v in variants:
            if v.id == "historiskt":
                v.label = f"Historiskt: {definitions['series'][v.series]['place'].capitalize()}, alla år"
        slug = f"own-test-{t['id']}"
        out += [
            "",
            f"dataset:{slug}",
            "    a dcat:Dataset ;",
            f"    dct:title {_lang('Egen prövning: ' + t['title'] + ', år för år', 'sv')} ;",
            f"    dct:description {_lang('En tabell per variant: värde, normalvärde och utfall för varje år.', 'sv')} ;",
            "    dct:publisher agent:vaderlore ;",
            "    dct:license " + _join(sorted({_iri(x, base) for v in variants for x in raws[definitions["series"][v.series]["dataset"]].licences})) + " ;",
            f"    dcat:landingPage dataset:{slug} ;",
            "    :creditText " + _join(sorted({_lang(str(x), x.language) for v in variants for x in raws[definitions["series"][v.series]["dataset"]].credits})) + " ;",
            "    :processingNote " + _lang(
                "Bearbetad av Väderlore: värden per år för prövningens perioder, jämförda med normalvärden. "
                "Rådata är oförändrade.", "sv") + " ;",
            "    prov:wasDerivedFrom " + _join(sorted({
                _iri(raws[definitions["series"][v.series]["dataset"]].dataset, base) for v in variants})) + " ;",
            f"    prov:wasGeneratedBy {run_id} ;",
            "    dcat:distribution " + _join([f"dataset:{slug}-{v.id}-csv" for v in variants]) + " .",
        ]
        for v in variants:
            name = csv_name(t["id"], v.id)
            path = f"{DERIVED_SUBDIR.as_posix()}/{CSV_SUBDIR}/{name}"
            out += [
                "",
                f"dataset:{slug}-{v.id}-csv",
                "    a dcat:Distribution ;",
                f"    dct:title {_lang(name, 'en')} ;",
                f"    dcat:accessURL <{ex}{path}> ;",
                f"    dcat:mediaType <{CSV_MEDIA_TYPE}> ;",
                f"    dct:issued {_typed(issued, 'date')} ;",
                f"    :localPath {_typed(path, 'anyURI')} ;",
                f"    spdx:checksum {_checksum(hashlib.sha256(csvs[name]).hexdigest())} .",
            ]
        results = [(v.id, v.label, v.series, v.summary) for v in variants]
        periods = (run.history or run.main).series
        if min(run.early.n, run.late.n) >= definitions["rules"].get("min_years", 0):
            results += [("period-early", f"Till och med {definitions['rules']['early_to']}", periods, run.early),
                        ("period-late", f"Från {definitions['rules']['late_from']}", periods, run.late)]
        for variant_id, label, series_key, s in results:
            series = definitions["series"][series_key]
            source = raws[series["dataset"]]
            name = slug if variant_id == "main" else f"{slug}-{variant_id}"
            observed = CF_PRECIPITATION if series["variable"] == "precipitation" else CF_AIR_TEMPERATURE
            extra = []
            if variant_id in ("main", "historiskt"):
                corrected = run.p_corrected if variant_id == "main" else run.p_history
                extra = [f"    :correctedPValue {_decimal(corrected, 6)} ;"]
                if variant_id == ("historiskt" if run.history else "main"):
                    extra += [f"    :periodPValue {_decimal(run.period_p, 6)} ;",
                              f"    :correctedPeriodPValue {_decimal(run.period_p_corrected, 6)} ;"]
                extra += [
                    f"    :testsRun {_typed(str(len(runs)), 'integer')} ;",
                    f"    prov:wasDerivedFrom {_iri(source.dataset, base)} , dataset:{slug} ;",
                ]
            out += observation_lines(name=name, title=t["title"], label=label, test_id=t["id"],
                                     variant_id=variant_id, place=series["place"], observed=observed, s=s,
                                     source=_iri(source.dataset, base), ended_lex=ended_lex, run_id=run_id,
                                     extra=extra)
    return "\n".join(out) + "\n"


# --- Running -------------------------------------------------------------------------------

def check_committed(path: Path, repo: Path) -> None:
    """The definitions must be committed before anything is computed (FR-TST-05)."""
    import subprocess

    def git(*args: str) -> str:
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                              check=True).stdout.strip()

    try:
        git("ls-files", "--error-unmatch", str(path))
        changed = git("status", "--porcelain", "--", str(path))
    except (OSError, subprocess.CalledProcessError):
        raise OwnTestError(f"{path.name} is not committed: commit the definitions before computing") from None
    if changed:
        raise OwnTestError(f"{path.name} has uncommitted changes: commit the definitions before computing")


def load_daily(definitions: dict, graph, base: str, root: Path
               ) -> tuple[dict[str, dict[date, float]], dict[str, RawInput]]:
    daily: dict[str, dict[date, float]] = {}
    raws: dict[str, RawInput] = {}
    for key, spec in definitions["series"].items():
        raw = raw_input(graph, base, spec["dataset"])
        path = root / raw.local_path
        if not path.is_file():
            raise SeriesError(raw.local_path, None, "file not found")
        if sha256_of(path) != raw.sha256:
            raise SeriesError(raw.local_path, None, f"SHA-256 does not match the distribution of dataset:{spec['dataset']}")
        series = PARSERS[spec["dataset"]](path, raw.local_path)
        column = series.variables.index(spec["variable"])
        daily[key] = {day: float(values[column]) for day, values in series.rows if values[column] is not None}
        raws[spec["dataset"]] = raw
    return daily, raws


def keep_dates(new: str, path: Path) -> str:
    """A verdict whose value and texts are as before keeps the date it was drafted."""
    if not path.exists():
        return new
    old = {t["id"]: t for t in json.loads(path.read_text(encoding="utf-8"))["tests"]}
    data = json.loads(new)
    for test in data["tests"]:
        before = old.get(test["id"], {})
        if before and {**before, "drafted": test["drafted"]} == test:
            test["drafted"] = before["drafted"]
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def run_owntests(root: Path = REPO_ROOT, definitions_path: Path = DEFINITIONS, results_json_path: Path = RESULTS_JSON,
                 now: Callable[[], datetime] = lambda: datetime.now(UTC), state: ScriptState | None = None,
                 committed: Callable[[Path, Path], None] = check_committed,
                 january: tuple[Path, Path] | None = None,
                 february: tuple[Path, Path] | None = None) -> list[TestRun]:
    """Compute, check and write. ``january``: the definitions and the results file of the
    January sayings (story 4.7), computed in the same run; ``february`` likewise (story 4.8).
    Raises before anything is written."""
    from vaderlore import owntests_january as jan

    started = now().replace(microsecond=0)
    root = Path(root).resolve()
    committed(definitions_path, root)
    definitions = tomllib.loads(definitions_path.read_text(encoding="utf-8"))
    months = [(name, paths, ttl) for name, paths, ttl in (("january", january, JANUARY_TTL),
                                                          ("february", february, FEBRUARY_TTL)) if paths]
    for _, paths, _ in months:
        committed(paths[0], root)
    graph_dir = root / "graph"
    shapes_dir = (graph_dir / SHAPES_SUBDIR).resolve()
    base = configured_base()
    results_file = graph_dir / "results" / RESULTS_TTL
    replaced = [results_file] + [graph_dir / "results" / ttl for _, _, ttl in months]
    descriptions = _graph_without(graph_dir, shapes_dir, replaced, None, base)
    daily, raws = load_daily(definitions, descriptions, base, root)
    runs = run_tests(definitions, daily)

    csvs = {csv_name(r.definition["id"], v.id): csv_bytes(v.rows) for r in runs for v in all_variants(r)}
    state = state or script_state()
    computed = []
    for name, paths, ttl in months:
        rules = tomllib.loads(paths[0].read_text(encoding="utf-8"))
        month_daily, month_raws = jan.load_daily(rules, descriptions, base, root)
        month_runs = jan.run_tests(rules, month_daily)
        computed.append((name, paths, ttl, rules, month_raws, month_runs, jan.csv_files(month_runs)))
    ended = now().replace(microsecond=0)
    turtles = {results_file: results_turtle(runs, definitions, raws, csvs, base, state, started, ended)}
    for name, paths, ttl, rules, month_raws, month_runs, month_csvs in computed:
        turtles[graph_dir / "results" / ttl] = jan.results_turtle(month_runs, rules, month_raws, month_csvs, base,
                                                                  state, started, ended, name)
        csvs |= month_csvs
    # The new graph is checked as it will be once the verdicts are reimported.
    new_graph = _graph_without(graph_dir, shapes_dir, replaced, "\n".join(turtles.values()), base)
    problems = check_graph(LoadedGraph(data=new_graph, shapes=_shapes(shapes_dir, base), base=base,
                                       unsupported=_unsupported(graph_dir)))
    if problems:
        raise PipelineError("the graph after this run would fail the check:\n" + "\n".join(map(str, problems)))

    outputs = {root / DERIVED_SUBDIR / CSV_SUBDIR / name: content for name, content in csvs.items()}
    outputs |= {path: text.encode("utf-8") for path, text in turtles.items()}
    drafted = ended.date().isoformat()
    outputs[results_json_path] = keep_dates(results_json(runs, definitions, drafted), results_json_path).encode("utf-8")
    for name, paths, _, rules, _, month_runs, _ in computed:
        linked = paths[0].with_name(f"linked-{name}.toml")
        texts = tomllib.loads(linked.read_text(encoding="utf-8"))["linked"] if linked.exists() else []
        outputs[paths[1]] = keep_dates(jan.results_json(month_runs, rules, drafted, texts), paths[1]).encode("utf-8")
    _write_all(outputs)
    return runs


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="vaderlore-owntests", description=__doc__.splitlines()[0])
    parser.parse_args(argv)
    try:
        runs = run_owntests(january=(JANUARY_DEFINITIONS, JANUARY_RESULTS_JSON),
                            february=(FEBRUARY_DEFINITIONS, FEBRUARY_RESULTS_JSON))
    except (OwnTestError, SeriesError, PipelineError) as exc:
        print(f"FAIL {exc}")
        print("Nothing was written.")
        return 1
    for r in runs:
        for v in r.variants:
            s = v.summary
            print(f"{r.definition['id']:12} {v.id:10} n={s.n} ({s.first_year}–{s.last_year}, {s.left_out} left out) "
                  f"sign={s.sign_years} {100 * s.with_sign:.1f}% vs {100 * s.without_sign:.1f}% "
                  f"d={100 * s.d:+.1f} [{100 * s.low:+.1f}, {100 * s.high:+.1f}] p={s.p:.4f}")
        print(f"{r.definition['id']:12} periods    early d={100 * r.early.d:+.1f} (n={r.early.n}), "
              f"late d={100 * r.late.d:+.1f} (n={r.late.n}), corrected p={r.period_p_corrected:.3f}")
        print(f"{r.definition['id']:12} VERDICT {r.value} (corrected p={r.p_corrected:.4f})")
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
