"""The January and February sayings on historical series (stories 4.7 and 4.8), run by
``vaderlore-owntests``.

The rules are in ``research/own-tests/tests-january.toml``, committed before anything was
computed. This module adds what those rules need to the engine in :mod:`vaderlore.owntests`
(thirds, physical limits, conditions on two quantities, dates as outcomes, new moons, a test
without a sign) and gives each saying two verdicts: for today (Sweden, from 1961) and
historically (all years where the saying was said). The statistics and the verdict rule are
the engine's own.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from vaderlore import owntests as o
from vaderlore.pipeline import (
    CF_AIR_TEMPERATURE, CF_PRECIPITATION, CSV_MEDIA_TYPE, DERIVED_SUBDIR, RawInput, ScriptState, _checksum, _iri,
    _join, _lang, _typed,
)
from vaderlore.series import SeriesError

CF_SUNSHINE = "http://vocab.nerc.ac.uk/standard_name/duration_of_sunshine/"

# Day numbers, months and places as written in the Swedish texts.
PLACES = {"uppsala": "Uppsala", "stockholm": "Stockholm", "potsdam": "Potsdam",
          "central-england": "mellersta England", "england-wales": "England och Wales"}
YES_NO = {"any_rain", "all_rain", "frost_day", "any_frost", "thaw", "all_ice", "new_moon_rain", "snow_day",
          "snow_days_at_least", "spring_by"}
SNOW_KINDS = {"snow", "snow_day", "snow_days", "snow_days_at_least"}
SEASON_KINDS = {"spring_start", "spring_by", "spring_length", "summer_start"}
MOON_KINDS = {"new_moon_mean", "new_moon_rain"}


# --- New moons (Meeus, Astronomical Algorithms, chapter 49) ---------------------------------

def _new_moon_jd(k: int) -> float:
    """Julian day of new moon ``k`` (0 = January 2000), in dynamical time."""
    t = k / 1236.85
    jd = 2451550.09766 + 29.530588861 * k + 0.00015437 * t ** 2 - 0.000000150 * t ** 3 + 0.00000000073 * t ** 4
    e = 1 - 0.002516 * t - 0.0000074 * t ** 2
    sun = math.radians(2.5534 + 29.10535670 * k - 0.0000014 * t ** 2 - 0.00000011 * t ** 3)
    moon = math.radians(201.5643 + 385.81693528 * k + 0.0107582 * t ** 2 + 0.00001238 * t ** 3 - 0.000000058 * t ** 4)
    f = math.radians(160.7108 + 390.67050284 * k - 0.0016118 * t ** 2 - 0.00000227 * t ** 3 + 0.000000011 * t ** 4)
    node = math.radians(124.7746 - 1.56375588 * k + 0.0020672 * t ** 2 + 0.00000215 * t ** 3)
    terms = (
        (-0.40720, moon), (0.17241 * e, sun), (0.01608, 2 * moon), (0.01039, 2 * f), (0.00739 * e, moon - sun),
        (-0.00514 * e, moon + sun), (0.00208 * e * e, 2 * sun), (-0.00111, moon - 2 * f), (-0.00057, moon + 2 * f),
        (0.00056 * e, 2 * moon + sun), (-0.00042, 3 * moon), (0.00042 * e, sun + 2 * f), (0.00038 * e, sun - 2 * f),
        (-0.00024 * e, 2 * moon - sun), (-0.00017, node), (-0.00007, moon + 2 * sun), (0.00004, 2 * moon - 2 * f),
        (0.00004, 3 * sun), (0.00003, moon + sun - 2 * f), (0.00003, 2 * moon + 2 * f),
        (-0.00003, moon + sun + 2 * f), (0.00003, moon - sun + 2 * f), (-0.00002, moon - sun - 2 * f),
        (-0.00002, 3 * moon + sun), (0.00002, 4 * moon),
    )
    return jd + sum(c * math.sin(x) for c, x in terms)


# Seconds between dynamical and universal time (Espenak and Meeus), by year.
DELTA_T = ((1700, 9), (1750, 13), (1800, 14), (1850, 7), (1900, -3), (1920, 21), (1950, 29), (1975, 46),
           (2000, 64), (2030, 73))


def _delta_t(year: float) -> float:
    for (y0, s0), (y1, s1) in zip(DELTA_T, DELTA_T[1:]):
        if year <= y1:
            return s0 + (s1 - s0) * (year - y0) / (y1 - y0)
    return DELTA_T[-1][1]


def _moon_date(k: int) -> date:
    """The calendar date of new moon ``k`` in Central European Time (UTC+1)."""
    jd = _new_moon_jd(k) - _delta_t(2000 + k / 12.3685) / 86400 + 1 / 24
    return date(2000, 1, 1) + timedelta(days=math.floor(jd - 2451544.5))


def new_moons(year: int) -> list[date]:
    """January's first new moon of ``year`` and the three after it."""
    k = math.floor((year - 2000) * 12.3685) - 2
    while _moon_date(k) < date(year, 1, 1):
        k += 1
    return [_moon_date(k + i) for i in range(4)]


# --- Movable feasts --------------------------------------------------------------------------

def easter(year: int) -> date:
    """Easter Sunday in the Gregorian calendar (Meeus/Jones/Butcher)."""
    a, (b, c) = year % 19, divmod(year, 100)
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 19 * l) // 433
    month = (h + l - 7 * m + 90) // 25
    return date(year, month, (h + l - 7 * m + 33 * month + 19) % 32)


MOVABLE = {"ash-wednesday": lambda year: easter(year) - timedelta(days=46)}


# --- One condition, year by year ------------------------------------------------------------

@dataclass
class Source:
    """The series one variant reads: day -> value per quantity. ``mean_mode``: minimum and
    maximum are both the daily mean, with mean below or above 0 standing in (the daily-mean
    variants)."""
    values: dict[str, dict[date, float]]  # "t", "r", "min", "max"
    mean_mode: bool = False


def cond_days(cond: dict, year: int, shift: int) -> list[date]:
    shift = shift if cond.get("shift", True) else 0
    if cond["kind"] in MOON_KINDS:
        moons = new_moons(year)
        return [moons[i] for i in cond["moons"]]
    if "movable" in cond:
        first = MOVABLE[cond["movable"]](year) + timedelta(days=cond.get("offset", 0))
        last = date(year, *o._month_day(cond["to"])) if "to" in cond else first
        return [first + timedelta(days=i) for i in range((last - first).days + 1)]
    if "days" in cond:
        month, day = o._month_day(cond["from"])
        first = date(year, month, day) + timedelta(days=shift)
        return [first + timedelta(days=i) for i in range(cond["days"])]
    return o.window_days({"from": cond["from"], "to": cond.get("to", cond["from"])}, year, shift)


def _needs(cond: dict) -> tuple[str, ...]:
    kind = cond["kind"]
    if kind in SNOW_KINDS:
        return "r", "t"
    if kind in ("frost_day", "frost_days", "any_frost", "last_frost"):
        return ("min",)
    if kind in ("thaw", "all_ice", "ice_days"):
        return ("max",)
    return (cond["var"],)


def year_value(cond: dict, source: Source, year: int, shift: int, rules: dict) -> tuple[str, float]:
    """``("ok", value)``, ``("missing", 0)`` when a needed day is missing, or ``("outside", 0)``
    when the series has none of the days."""
    kind, days = cond["kind"], cond_days(cond, year, shift)
    data = [source.values[name] for name in _needs(cond)]
    if kind in SEASON_KINDS:
        return _season(kind, data[0], days, rules)
    present = sum(1 for d in days if all(d in series for series in data))
    if not present:
        return "outside", 0.0
    if present != len(days):
        return "missing", 0.0
    x = [data[0][d] for d in days]
    frost = lambda v: v < 0 if source.mean_mode else v <= rules["frost_at_most"]  # noqa: E731
    ice = lambda v: v < 0 if source.mean_mode else v <= rules["ice_at_most"]  # noqa: E731
    rain = lambda v: v >= rules["rain_day_mm"]  # noqa: E731
    if kind == "mean" or kind == "new_moon_mean":
        return "ok", math.fsum(x) / len(x)
    if kind == "total":
        return "ok", math.fsum(x)
    if kind == "lowest":
        return "ok", min(x)
    if kind == "snow":
        return "ok", math.fsum(r for r, d in zip(x, days) if data[1][d] < rules["snow_below"])
    if kind in ("snow_day", "snow_days", "snow_days_at_least"):
        snowy = sum(1 for r, d in zip(x, days) if rain(r) and data[1][d] < rules["snow_below"])
        if kind == "snow_days_at_least":
            return "ok", float(snowy >= cond["at_least"])
        return "ok", float(snowy > 0 if kind == "snow_day" else snowy)
    if kind == "frost_days":
        return "ok", float(sum(map(frost, x)))
    if kind == "any_rain":
        return "ok", float(any(map(rain, x)))
    if kind == "all_rain":
        return "ok", float(all(map(rain, x)))
    if kind == "new_moon_rain":
        return "ok", float(sum(map(rain, x)) >= cond["min_days"])
    if kind == "frost_day":
        return "ok", float(all(map(frost, x)))
    if kind == "any_frost":
        return "ok", float(any(map(frost, x)))
    if kind == "thaw":
        return "ok", float(all(v > 0 if source.mean_mode else v >= rules["thaw_at_least"] for v in x))
    if kind == "all_ice":
        return "ok", float(all(map(ice, x)))
    if kind == "ice_days":
        return "ok", float(sum(map(ice, x)))
    if kind == "last_frost":
        frosty = [d for d, v in zip(days, x) if frost(v)]
        return ("ok", float(frosty[-1].timetuple().tm_yday)) if frosty else ("missing", 0.0)
    raise o.OwnTestError(f"unknown kind {kind!r}")


def _spring(temperature: dict[date, float], days: list[date], rules: dict) -> tuple[str, float]:
    """The day number of the first of ``spring_run_days`` days in a row above 0, searched
    from the first of ``days`` to the last."""
    if not any(d in temperature for d in days):
        return "outside", 0.0
    for start in days:
        run = [start + timedelta(days=i) for i in range(rules["spring_run_days"])]
        if any(d not in temperature for d in run):
            return "missing", 0.0
        if all(temperature[d] > 0 for d in run):
            return "ok", float(start.timetuple().tm_yday)
    return "missing", 0.0


def _season(kind: str, temperature: dict[date, float], days: list[date], rules: dict) -> tuple[str, float]:
    """SMHI's spring and summer. ``days``: the span searched. ``spring_by``: whether spring
    has started within it. ``spring_length``: days from the start of spring (searched to 31
    July) to the start of summer (searched to the span's end); ``summer_start``: that day."""
    if kind == "spring_start":
        return _spring(temperature, days, rules)
    if not any(d in temperature for d in days):
        return "outside", 0.0
    if kind == "spring_by":
        for start in days:
            run = [start + timedelta(days=i) for i in range(rules["spring_run_days"])]
            if any(d not in temperature for d in run):
                return "missing", 0.0
            if all(temperature[d] > 0 for d in run):
                return "ok", 1.0
        return "ok", 0.0
    year = days[0].year
    state, spring = _spring(temperature, [d for d in days if d <= date(year, 7, 31)], rules)
    if state != "ok":
        return state, 0.0
    first = date(year, 1, 1) + timedelta(days=int(spring) - 1)
    for start in (d for d in days if d >= first):
        run = [start + timedelta(days=i) for i in range(rules["summer_run_days"])]
        if any(d not in temperature for d in run):
            return "missing", 0.0
        if all(temperature[d] >= rules["summer_at_least"] for d in run):
            day = start.timetuple().tm_yday
            return "ok", float(day if kind == "summer_start" else day - spring)
    return "missing", 0.0


def yearly(cond: dict, source: Source, shift: int, rules: dict) -> tuple[dict[int, float], set[int]]:
    spans = [source.values[name] for name in _needs(cond)]
    if any(not s for s in spans):
        return {}, set()
    values: dict[int, float] = {}
    missing: set[int] = set()
    for year in range(min(min(s) for s in spans).year, max(max(s) for s in spans).year + 2):
        state, value = year_value(cond, source, year, shift, rules)
        if state == "ok":
            values[year] = value
        elif state == "missing":
            missing.add(year)
    return values, missing


def thirds(values: dict[int, float], direction: str, rules: dict) -> dict[int, tuple[float, float]]:
    """year -> the value to be strictly beyond, from the surrounding years: the ``hi_rank``th
    or ``lo_rank``th of them sorted from the lowest."""
    n = rules["normal_years"]
    years = sorted(values)
    if len(years) <= n:
        raise o.OwnTestError(f"{len(years)} years are too few for thirds of {n} years")
    rank = rules["hi_rank"] if direction == "hi" else rules["lo_rank"]
    out = {}
    for i, year in enumerate(years):
        start = min(max(i - n // 2, 0), len(years) - n - 1)
        around = sorted(values[y] for y in years[start:start + n + 1] if y != year)
        out[year] = (values[year], around[rank - 1])
    return out


def condition(cond: dict, source: Source, shift: int, rules: dict
              ) -> tuple[dict[int, tuple[float, float | None, bool]], set[int]]:
    """year -> (value, threshold or None, whether it occurred), and the years with a missing day."""
    values, missing = yearly(cond, source, shift, rules)
    if cond["kind"] in YES_NO:
        negate = cond.get("negate", False)
        return {y: (x, None, (x == 1.0) != negate) for y, x in values.items()}, missing
    direction = cond["direction"]
    out = {}
    for year, (value, limit) in thirds(values, direction, rules).items():
        beyond = value - limit if direction == "hi" else limit - value
        # Rounding keeps float noise from deciding a tie: a value equal to the limit is not beyond it.
        out[year] = (value, limit, round(beyond, 9) > 0)
    return out, missing


def per_year(conds: list[tuple[dict, dict | None]], source: Source, shift: int, rules: dict
             ) -> tuple[list[o.Row], set[int]]:
    """The per-year table and the years left out. ``conds``: (sign, second sign or None) and
    (outcome, second outcome or None)."""
    sides, gaps = [], []
    for first, second in conds:
        hits, missing = condition(first, source, shift, rules)
        if second is not None:
            more, also = condition(second, source, shift, rules)
            missing |= also
            hits = {y: (*hits[y][:2], hits[y][2] and more[y][2]) for y in hits.keys() & more.keys()}
        sides.append(hits)
        gaps.append(missing)
    signs, outs = sides
    rows = [o.Row(y, *signs[y], *outs[y]) for y in sorted(signs.keys() & outs.keys())]
    # Left out: a missing day in one side, in a year the other side has something for (as in story 4.4).
    left_out = {y for y in gaps[0] if y in outs or y in gaps[1]} | {y for y in gaps[1] if y in signs or y in gaps[0]}
    return rows, left_out


# --- A test without a sign (day 19) ----------------------------------------------------------

def binomial_two_sided(k: int, n: int, p: float) -> float:
    """Exact p of ``k`` successes in ``n`` against probability ``p``: the sum of the outcomes
    no more probable than the observed one."""
    weights = [math.comb(n, x) * p ** x * (1 - p) ** (n - x) for x in range(n + 1)]
    return min(1.0, math.fsum(w for w in weights if w <= weights[k] * (1 + 1e-9)))


@dataclass(frozen=True)
class DayRow:
    year: int
    dry: bool
    dry_neighbours: int
    neighbours: int


def compare_rows(test: dict, source: Source, shift: int, rules: dict) -> tuple[list[DayRow], set[int]]:
    main = test["outcome"]
    others = [main | {"from": day} for day in test["compare"]]
    results = [condition(c, source, shift, rules) for c in [main, *others]]
    years = set.intersection(*(set(hits) for hits, _ in results))
    missing = set().union(*(gaps for _, gaps in results))
    rows = [DayRow(y, results[0][0][y][2], sum(hits[y][2] for hits, _ in results[1:]), len(others))
            for y in sorted(years)]
    return rows, missing - years


def compare_summary(rows: list[DayRow], left_out: int) -> o.Summary:
    n, k = len(rows), sum(r.dry for r in rows)
    pool = sum(r.neighbours for r in rows)
    p1, p0 = k / n, sum(r.dry_neighbours for r in rows) / pool
    low, high = o.wilson(k, n)
    return o.Summary(n, n, p1, p0, p1 - p0, low - p0, high - p0, binomial_two_sided(k, n, p0), left_out,
                     rows[0].year, rows[-1].year, p1 * (1 - p1) / n + p0 * (1 - p0) / pool)


# --- A test against a fixed share (Saint Prisca) ---------------------------------------------

def share_rows(test: dict, source: Source, shift: int, rules: dict) -> tuple[list[DayRow], set[int]]:
    hits, missing = condition(test["outcome"], source, shift, rules)
    return [DayRow(y, hits[y][2], 0, 0) for y in sorted(hits)], missing


def share_summary(against: float):
    def summarise(rows: list[DayRow], left_out: int) -> o.Summary:
        n, k = len(rows), sum(r.dry for r in rows)
        p = k / n
        low, high = o.wilson(k, n)
        return o.Summary(n, n, p, against, p - against, low - against, high - against,
                         binomial_two_sided(k, n, against), left_out, rows[0].year, rows[-1].year, p * (1 - p) / n)
    return summarise


def summariser(test: dict):
    if "compare" in test:
        return compare_summary
    return share_summary(test["against"]) if "against" in test else _summarise


# --- Running --------------------------------------------------------------------------------

@dataclass
class Result:
    """One computation: a variant, the results for today or the historical one."""
    id: str  # "main" (today), "historiskt" or the variant's id
    label: str
    series: list[str]  # keys in [series]; the first is the outcome's
    rows: list
    summary: o.Summary | None
    left_out: set[int]


@dataclass
class Run:
    definition: dict
    today: Result
    history: Result
    variants: list[Result]
    early: o.Summary | None = None
    late: o.Summary | None = None
    p_today: float = 1.0
    p_history: float = 1.0
    period_p: float | None = None
    period_p_corrected: float | None = None
    today_value: str = ""
    history_value: str = ""


def _spec(cond: dict | None, patch: dict) -> dict | None:
    if cond is None and not patch:
        return None
    return (cond or {}) | patch


def source_of(spec: dict, country: dict, daily: dict, series_override: str | None, conds: list[dict]
              ) -> tuple[Source, list[str]]:
    """The series a computation reads, and their keys, the outcome's first."""
    values, keys = {}, []
    mean_mode = False
    used = [v for c in reversed(conds) for v in ([c.get("var")] + (["t"] if c.get("kind") in SNOW_KINDS else []))]
    for var in used:
        if var is None:
            continue
        if var == "f" and series_override:
            key, mean_mode = series_override, True
            values["min"] = values["max"] = daily[key]
        elif var == "f":
            key = country["f"]
            values["min"], values["max"] = daily[key]["min"], daily[key].get("max", {})  # HadCET: minimum only
        else:
            key = series_override if series_override and var == "t" else country[var]
            values[var] = daily[key]
        if key not in keys:
            keys.append(key)
    return Source(values, mean_mode), keys


def compute(test: dict, definitions: dict, daily: dict, variant: dict, country_id: str, result_id: str,
            label: str) -> Result:
    rules = definitions["rules"]
    outcome = test["outcome"] | variant.get("outcome", {})
    shift = variant.get("shift_days", 0)
    country = definitions["country"][country_id]
    if "compare" in test:
        source, keys = source_of(test, country, daily, variant.get("series"), [outcome])
        rows, left_out = compare_rows(test | {"outcome": outcome}, source, shift, rules)
        summary = compare_summary(rows, len(left_out)) if rows else None
        return Result(result_id, label, keys, rows, summary, left_out)
    if "against" in test:
        source, keys = source_of(test, country, daily, variant.get("series"), [outcome])
        rows, left_out = share_rows(test | {"outcome": outcome}, source, shift, rules)
        summary = summariser(test)(rows, len(left_out)) if rows else None
        return Result(result_id, label, keys, rows, summary, left_out)
    sign = test["sign"] | variant.get("sign", {})
    sign_and = _spec(test.get("sign_and"), variant.get("sign_and", {}))
    outcome_and = _spec(test.get("outcome_and"), variant.get("outcome_and", {}))
    conds = [c for c in (sign, sign_and, outcome_and, outcome) if c is not None]
    source, keys = source_of(test, country, daily, variant.get("series"), conds)
    rows, left_out = per_year([(sign, sign_and), (outcome, outcome_and)], source, shift, rules)
    return Result(result_id, label, keys, rows, _summarise(rows, len(left_out)), left_out)


def _summarise(rows: list[o.Row], left_out: int) -> o.Summary | None:
    """``None`` when every year, or no year, has the sign: there is nothing to compare."""
    signs = sum(r.sign for r in rows)
    return o.summarise(rows, left_out) if 0 < signs < len(rows) else None


def _subset(result: Result, summarise, keep, result_id: str, label: str) -> Result:
    rows = [r for r in result.rows if keep(r.year)]
    left_out = {y for y in result.left_out if keep(y)}
    summary = summarise(rows, len(left_out)) if rows else None
    return Result(result_id, label, result.series, rows, summary, left_out)


def run_tests(definitions: dict, daily: dict) -> list[Run]:
    """``daily`` holds, per key of ``[series]``, a day -> value mapping, or ``{"min": ..., "max": ...}``."""
    rules = definitions["rules"]
    runs = []
    for test in definitions["test"]:
        summarise = summariser(test)
        sweden = compute(test, definitions, daily, {}, "se", "main", "")
        today = _subset(sweden, summarise, lambda y: y >= rules["today_from"], "main",
                        f"I dag: Sverige från {rules['today_from']}")
        origin = compute(test, definitions, daily, {}, test["country"], "historiskt", "")
        place = _place(definitions, origin)
        origin.label = f"Historiskt: {place}, alla år"
        variants = [compute(test, definitions, daily, v, test["country"], v["id"], v["label"])
                    for v in test.get("variant", [])]
        run = Run(test, today, origin, variants)
        early = _subset(origin, summarise, lambda y: y <= rules["early_to"], "period-early",
                        f"Till och med {rules['early_to']}").summary
        late = _subset(origin, summarise, lambda y: y >= rules["late_from"], "period-late",
                       f"Från {rules['late_from']}").summary
        if early and late and min(early.n, late.n) >= rules["min_years_period"]:
            run.early, run.late = early, late
            run.period_p = o.difference_p(early, late)
        runs.append(run)

    for attr, results in (("p_today", [r.today for r in runs]), ("p_history", [r.history for r in runs])):
        for run, p in zip(runs, o.holm([x.summary.p if x.summary else 1.0 for x in results])):
            setattr(run, attr, p)
    compared = [r for r in runs if r.period_p is not None]
    for run, p in zip(compared, o.holm([r.period_p for r in compared])):
        run.period_p_corrected = p
    for run in runs:
        run.today_value = _value(run.today, run.p_today, rules)
        if run.today.summary and run.today.summary.n < rules["min_years_today"]:
            run.today_value = "kan-ej-avgoras"
        run.history_value = _value(run.history, run.p_history, rules)
    return runs


def _value(result: Result, corrected: float, rules: dict) -> str:
    s = result.summary
    return o.verdict(s.d, s.p, corrected, s.high, rules) if s else "kan-ej-avgoras"


# --- Text filled with numbers ----------------------------------------------------------------

def _sign_text(test: dict) -> str:
    return test["sign"]["sv"] if "sign" in test else ""


def comment_text(test: dict, result: Result, corrected: float, value: str, place: str, rules: dict) -> str:
    s = result.summary
    if s is None:
        years = f" Vi räknade {len(result.rows)} år ({place})." if result.rows else ""
        return f"Det går inte att jämföra: tecknet inträffade inget år eller varje år.{years}"
    significant = ("även efter korrektion för att vi har gjort flera test" if corrected < rules["alpha"]
                   else "men inte efter korrektion för att vi har gjort flera test" if s.p < rules["alpha"]
                   else "och skillnaden kan vara slump")
    p_value = o.p_text(s.p)
    p_value = f"p {p_value}" if p_value.startswith("under") else f"p = {p_value}"
    numbers = (f"Skillnaden är {o.points(s.d)} procentenheter (95 % intervall {o.points(s.low)} till "
               f"{o.points(s.high)}), {p_value}, {significant}.")
    if "against" in test:
        return (f"Vi räknade {s.n} år ({s.first_year}–{s.last_year}, {place}). I {o.percent(s.with_sign)} procent "
                f"av åren {test['outcome']['sv'].replace('det var frost', 'var det frost').replace('våren hade börjat', 'hade våren börjat')}. Ordspråket säger att det "
                f"är mer troligt än inte, alltså över {o.percent(s.without_sign)} procent. {numbers}"
                + (f" Intervallets övre gräns ligger under {o.percent(rules['max_top'])} procentenheter över det, så "
                   "så ofta händer det inte." if value == "stammer-inte" and corrected >= rules["alpha"] else ""))
    if "compare" in test:
        text = (f"Vi räknade {s.n} år ({s.first_year}–{s.last_year}, {place}). Den 19 januari var det uppehåll i "
                f"{o.percent(s.with_sign)} procent av åren, dagarna runt omkring i {o.percent(s.without_sign)} "
                f"procent. {numbers}")
    else:
        text = (f"Vi räknade {s.n} år ({s.first_year}–{s.last_year}, {place}). När {_sign_text(test)} "
                f"({s.sign_years} år) gällde det att {test['outcome']['sv']} i {o.percent(s.with_sign)} procent av "
                f"åren, annars i {o.percent(s.without_sign)} procent. {numbers}")
    if value == "stammer-inte" and (s.d > 0 or corrected >= rules["alpha"]):
        text += (f" Intervallets övre gräns ligger under {o.percent(rules['max_top'])} procentenheter, "
                 "så något samband av betydelse finns inte.")
    return text


def clear_variants(result: Result, variants: list[Result], places: dict[str, str]) -> str:
    """When the deciding result shows nothing certain (its interval holds zero) but another
    choice does, every such variant is named with its numbers (owner, 2026-12-29)."""
    s = result.summary
    if s is None or not s.low <= 0 <= s.high:
        return ""
    out = ""
    for words, keep in (("ett samband", lambda v: v.low > 0),
                        ("ett samband åt motsatt håll mot vad ordspråket säger", lambda v: v.high < 0)):
        found = [f"{x.label} ({places[x.id]} {x.summary.first_year}–{x.summary.last_year}: "
                 f"{o.points(x.summary.d)} procentenheter, 95 % intervall {o.points(x.summary.low)} till "
                 f"{o.points(x.summary.high)})" for x in variants if x.summary and keep(x.summary)]
        if found:
            out += f" Med andra val syns {words}: " + "; ".join(found) + "."
    if out:
        out += " Sådana sidoresultat avgör inte bedömningen och är inte korrigerade för att vi har gjort många test."
    return out


def uncertainty_text(result: Result, place: str, tests_run: int, variants: list[Result], note: str = "") -> str:
    """``note``: what stands in for something the data lack; the verdict says which."""
    s = result.summary
    after = f" {note}" if note else ""
    if s is None:
        return f"Underlaget räcker inte för någon siffra. {tests_run} ordspråk har prövats i den här omgången.{after}"
    text = (f"Intervallet för skillnaden är {o.points(s.low)} till {o.points(s.high)} procentenheter. "
            f"Prövningen gäller {place} och vår egen tolkning av ordspråket; {tests_run} ordspråk har prövats i "
            "den här omgången.")
    weaker = [v.label for v in variants
              if v.summary and (s.low > 0 or s.high < 0) and v.summary.low <= 0 <= v.summary.high]
    if weaker:
        text += (" Med andra val är skillnaden inte längre säker (intervallet innehåller noll): "
                 + "; ".join(weaker) + ".")
    return text + after


def _place(definitions: dict, result: Result) -> str:
    """Every place the result's series are from, so a sign and an outcome apart are both named."""
    return " och ".join(sorted({PLACES[definitions["series"][k]["place"]] for k in result.series}))


def linked_texts(runs: list[Run], linked: list[dict]) -> dict[str, str]:
    """test id -> the text worded after the results, if they are still what it was worded for."""
    by_id = {r.definition["id"]: r for r in runs}
    out = {}
    for entry in linked:
        run = by_id[entry["id"]]
        results = {"today": run.today, "history": run.history}
        if ((run.today_value, run.history_value) != (entry["today"], entry["history"])
                or not all(results[k].summary and results[k].summary.d < 0 for k in entry["lower"])):
            raise o.OwnTestError(f"{entry['id']}: the results are not the ones the linked text was worded for")
        out[entry["id"]] = entry["text"]
    return out


def results_json(runs: list[Run], definitions: dict, drafted: str, linked: list[dict] = ()) -> str:
    texts = linked_texts(runs, linked)
    rules = definitions["rules"]
    tests = []
    for run in runs:
        t = run.definition
        today_place, history_place = _place(definitions, run.today), _place(definitions, run.history)
        places = {v.id: _place(definitions, v) for v in run.variants}
        changed = f" {t['changed']}" if t.get("changed") else ""
        today = comment_text(t, run.today, run.p_today, run.today_value, today_place, rules)
        if run.today.summary and run.today.summary.n < rules["min_years_today"]:
            today = (f"Ingen bedömning för i dag: bara {run.today.summary.n} år från {rules['today_from']}, minst "
                     f"{rules['min_years_today']} krävs.")
        if t["id"] in texts:
            today += " " + texts[t["id"]]
        history = comment_text(t, run.history, run.p_history, run.history_value, history_place, rules)
        conditions = []
        if run.period_p_corrected is None:
            history += (f" Ingen jämförelse mellan perioderna: serien har under {rules['min_years_period']} år till "
                        f"och med {rules['early_to']} eller från {rules['late_from']}.")
        elif run.period_p_corrected < rules["alpha"]:
            conditions.append(
                f"Sambandet skiljer sig mellan perioderna ({history_place}): skillnaden var {o.points(run.early.d)} "
                f"procentenheter till och med {rules['early_to']} och {o.points(run.late.d)} från "
                f"{rules['late_from']}.")
        tests.append({
            "id": t["id"], "saying": t["saying"], "value": run.today_value, "drafted": drafted,
            "literal_claim": t["literal_claim"], "testable_claim": t["testable_claim"],
            "result": f"own-test-{t['id']}", "comment": today,
            "uncertainty": uncertainty_text(run.today, today_place, len(runs), [], t.get("note", ""))
            + clear_variants(run.today, run.variants, places) + changed, "conditions": [],
            "history": {
                "value": run.history_value, "result": f"own-test-{t['id']}-historiskt", "comment": history,
                "uncertainty": uncertainty_text(run.history, history_place, len(runs), run.variants, t.get("note", ""))
                + clear_variants(run.history, run.variants, places) + changed,
                "conditions": conditions,
            },
        })
    return json.dumps({"tests": tests}, ensure_ascii=False, indent=1) + "\n"


def method_text(test: dict, definitions: dict, tests_run: int) -> str:
    rules, changes = definitions["rules"], definitions.get("changes", [])
    conds = [test.get(k) for k in ("sign", "outcome")] + [v.get(k) for v in test.get("variant", [])
                                                          for k in ("sign", "outcome", "sign_and", "outcome_and")]
    kinds = {c.get("kind") for c in conds if c}
    comma = lambda x: f"{x:g}".replace(".", ",").replace("-", "−")  # noqa: E731
    parts = [test["note"]] if test.get("note") else []
    found = "utfallet" if "compare" in test or "against" in test else "tecknet och utfallet"
    parts.append(f"För varje år räknade vi fram {found} ur dygnsvärdena.")
    if any(c and "direction" in c for c in conds):
        parts.append(
            f"Varm, kall, blöt, torr, sen och många betyder bland den högsta eller lägsta tredjedelen jämfört med de "
            f"{rules['normal_years']} omgivande åren, utan året självt.")
    if kinds & ({"any_rain", "all_rain", "new_moon_rain"} | (SNOW_KINDS - {"snow"})):
        parts.append(f"Regn är minst {comma(rules['rain_day_mm'])} mm nederbörd på ett dygn.")
    if kinds & SNOW_KINDS:
        parts.append("Snö är nederbörd under dygn med medeltemperatur under noll.")
    if any(c and c.get("movable") for c in conds):
        parts.append("Askonsdagen är 46 dagar före påskdagen i den gregorianska kalendern.")
    if any(c and c.get("var") == "s" for c in conds):
        parts.append("Solig betyder många solskenstimmar.")
    if kinds & {"frost_day", "frost_days", "any_frost", "last_frost"}:
        parts.append(f"Frostdag (SMHI): dygnets lägsta temperatur är {comma(rules['frost_at_most'])} grader eller "
                     "kallare.")
    if kinds & {"all_ice", "ice_days"}:
        parts.append(f"Isdag (SMHI): dygnets högsta temperatur är {comma(rules['ice_at_most'])} grader eller "
                     "kallare.")
    if "thaw" in kinds:
        parts.append("Tö: dygnets högsta temperatur är 0,0 grader eller varmare.")
    if kinds & SEASON_KINDS:
        parts.append("Våren börjar (SMHI) med det första av sju dygn i rad med medeltemperatur över noll, tidigast "
                     "15 februari.")
    if kinds & {"spring_length", "summer_start"}:
        parts.append("Sommaren börjar (SMHI) med det första av fem dygn i rad med medeltemperatur på minst 10,0 "
                     "grader.")
    if "spring_length" in kinds:
        parts.append("Lång betyder bland den högsta tredjedelen.")
    if kinds & MOON_KINDS:
        parts.append("Nymånarnas datum är beräknade (Meeus), i centraleuropeisk normaltid.")
    if any(v.get("series") for v in test.get("variant", [])):
        parts.append("I varianten med dygnsmedeltemperatur står medeltemperatur under noll för frost och is, över "
                     "noll för tö.")
    if "against" in test and test["outcome"]["kind"] == "spring_by":
        parts.append(
            "Ordspråket har inget tecken. Vi räknar andelen år då våren hade börjat senast den 14 mars och jämför "
            f"den med {o.percent(test['against'])} procent, med ett exakt binomialtest. Intervallet är "
            "Wilsonintervallet för andelen minus det talet.")
    elif "against" in test:
        parts.append(
            "Ordspråket har inget tecken. Vi räknar andelen år med en frostdag den 18 eller 19 januari (dygnet den 18 "
            "rymmer natten före, dygnet den 19 natten efter) och jämför den med "
            f"{o.percent(test['against'])} procent, med ett exakt binomialtest. Intervallet är Wilsonintervallet för "
            "andelen minus det talet.")
    elif "compare" in test:
        parts.append(
            "Ordspråket har inget tecken. Vi jämför andelen år med uppehåll den 19 januari med andelen "
            "uppehållsdagar 16–18 och 20–22 januari samma år, med ett exakt binomialtest. Intervallet är "
            "Wilsonintervallet för den första andelen minus den andra.")
    else:
        parts.append(
            "Vi jämför hur ofta utfallet inträffade år med tecknet och år utan. Osäkerheten är ett 95-procentigt "
            "intervall för skillnaden (Newcombes metod), och p-värdet kommer från Fishers exakta test.")
    parts.append(
        f"Ett år där någon dag saknas lämnas utanför; inget fylls i. Varje ordspråk får två bedömningar: en för i dag "
        f"(Sverige från {rules['today_from']}) och en historisk (alla år, där ordspråket sades). De {tests_run} "
        "bedömningarna av varje slag korrigeras för att vi har gjort många test (Holms metod). Regeln bestämdes före "
        f"räkningen. Stämmer: skillnaden är minst {o.percent(rules['min_effect'])} procentenheter åt det håll "
        "ordspråket säger och håller efter korrektionen. Stämmer delvis: den går åt rätt håll men är mindre än så, "
        "eller håller bara före korrektionen. Stämmer inte: den går åt motsatt håll och håller efter korrektionen, "
        f"eller intervallets övre gräns ligger under {o.percent(rules['max_top'])} procentenheter. Annars: Kan ej "
        f"avgöras. Vi jämför också åren till och med {rules['early_to']} med åren från {rules['late_from']}, när "
        f"serien har minst {rules['min_years_period']} år i båda.")
    if test.get("changed"):
        parts.append(test["changed"])
    if changes:
        parts.append(f"Ändrat efter att reglerna bestämdes: {' '.join(changes)}")
    return " ".join(parts)


# --- CSV and Turtle -------------------------------------------------------------------------

def csv_bytes(rows: list) -> bytes:
    if rows and isinstance(rows[0], DayRow):
        lines = ["year,dry,dry_neighbours,neighbours"]
        lines += [f"{r.year},{int(r.dry)},{r.dry_neighbours},{r.neighbours}" for r in rows]
    else:
        num = lambda x: "" if x is None else f"{x:.3f}"  # noqa: E731
        lines = ["year,sign_value,sign_limit,sign,outcome_value,outcome_limit,outcome"]
        lines += [",".join([str(r.year), num(r.sign_value), num(r.sign_normal), str(int(r.sign)),
                            num(r.outcome_value), num(r.outcome_normal), str(int(r.outcome))]) for r in rows]
    return ("\n".join(lines) + "\n").encode("utf-8")


def all_results(run: Run) -> list[Result]:
    return [run.today, run.history, *run.variants]


def csv_files(runs: list[Run]) -> dict[str, bytes]:
    return {o.csv_name(r.definition["id"], x.id): csv_bytes(x.rows) for r in runs for x in all_results(r)}


def results_turtle(runs: list[Run], definitions: dict, raws: dict[str, RawInput], csvs: dict[str, bytes],
                   base: str, state: ScriptState, started: datetime, ended: datetime, month: str = "january") -> str:
    run_id = f"run:own-tests-{month}-{ended.strftime('%Y%m%dT%H%M%SZ')}"
    ended_lex = ended.strftime("%Y-%m-%dT%H:%M:%SZ")
    ex = o.PLACEHOLDER_BASE
    out = o.turtle_header(run_id, raws, base, state, started, ended)

    def raw(key: str) -> RawInput:
        return raws[definitions["series"][key]["dataset"]]

    for run in runs:
        t = run.definition
        slug = f"own-test-{t['id']}"
        results = all_results(run)
        out += [
            "",
            f"procedure:{slug}",
            "    a sosa:Procedure , prov:Plan ;",
            f"    rdfs:label {_lang(t['title'], 'sv')} ;",
            f"    rdfs:comment {_lang(t['testable_claim'], 'sv')} ;",
            f"    dct:description {_lang(method_text(t, definitions, len(runs)), 'sv')} ;",
            f"    :operationalisation {_lang(o.operationalisation(t, [definitions['series'][k]['label'] for x in (run.today, run.history) for k in x.series]), 'sv')} .",
        ]
        used = {raw(k).dataset: raw(k) for x in results for k in x.series}
        sources = sorted(_iri(d, base) for d in used)
        out += [
            "",
            f"dataset:{slug}",
            "    a dcat:Dataset ;",
            f"    dct:title {_lang('Egen prövning: ' + t['title'] + ', år för år', 'sv')} ;",
            f"    dct:description {_lang('En tabell för i dag, en historisk och en per variant: varje år för sig.', 'sv')} ;",
            "    dct:publisher agent:vaderlore ;",
            "    dct:license " + _join(sorted({_iri(x, base) for r in used.values() for x in r.licences})) + " ;",
            f"    dcat:landingPage dataset:{slug} ;",
            "    :creditText " + _join(sorted({_lang(str(x), x.language) for r in used.values() for x in r.credits})) + " ;",
            "    :processingNote " + _lang(
                "Bearbetad av Väderlore: värden per år för prövningens perioder, jämförda med de omgivande åren. "
                "Rådata är oförändrade.", "sv") + " ;",
            "    prov:wasDerivedFrom " + _join(sources) + " ;",
            f"    prov:wasGeneratedBy {run_id} ;",
            "    dcat:distribution " + _join([f"dataset:{slug}-{x.id}-csv" for x in results]) + " .",
        ]
        for x in results:
            name = o.csv_name(t["id"], x.id)
            path = f"{DERIVED_SUBDIR.as_posix()}/{o.CSV_SUBDIR}/{name}"
            out += [
                "",
                f"dataset:{slug}-{x.id}-csv",
                "    a dcat:Distribution ;",
                f"    dct:title {_lang(name, 'en')} ;",
                f"    dcat:accessURL <{ex}{path}> ;",
                f"    dcat:mediaType <{CSV_MEDIA_TYPE}> ;",
                f"    dct:issued {_typed(ended.date().isoformat(), 'date')} ;",
                f"    :localPath {_typed(path, 'anyURI')} ;",
                f"    spdx:checksum {_checksum(hashlib.sha256(csvs[name]).hexdigest())} .",
            ]
        entries = [(x.id, x.label, x.series[0], x.summary) for x in results]
        if run.early and run.late:
            entries += [
                ("period-early", f"Till och med {definitions['rules']['early_to']}", run.history.series[0], run.early),
                ("period-late", f"Från {definitions['rules']['late_from']}", run.history.series[0], run.late)]
        for result_id, label, key, s in entries:
            if s is None:
                if result_id in ("main", "historiskt"):
                    raise o.OwnTestError(f"{t['id']} {result_id}: nothing to compare, and no result to show")
                continue
            series = definitions["series"][key]
            source = _iri(raw(key).dataset, base)
            extra = []
            if result_id in ("main", "historiskt"):
                extra = [
                    f"    :correctedPValue {_decimal9(run.p_today if result_id == 'main' else run.p_history)} ;",
                    f"    :testsRun {_typed(str(len(runs)), 'integer')} ;",
                ]
                if result_id == "historiskt" and run.period_p_corrected is not None:
                    extra += [f"    :periodPValue {_decimal9(run.period_p)} ;",
                              f"    :correctedPeriodPValue {_decimal9(run.period_p_corrected)} ;"]
                extra.append(f"    prov:wasDerivedFrom {' , '.join(sources)} , dataset:{slug} ;")
            out += o.observation_lines(
                name=slug if result_id == "main" else f"{slug}-{result_id}", title=t["title"], label=label,
                test_id=t["id"], variant_id=result_id, place=series["place"],
                observed={"precipitation": CF_PRECIPITATION, "sunshine": CF_SUNSHINE}.get(series.get("variable"),
                                                                                   CF_AIR_TEMPERATURE),
                s=s, source=source, ended_lex=ended_lex, run_id=run_id, extra=extra, p_places=9)
    return "\n".join(out) + "\n"


def _decimal9(x: float) -> str:
    return o._decimal(x, 9)


def load_daily(definitions: dict, graph, base: str, root) -> tuple[dict, dict[str, RawInput]]:
    """Each series of the definitions, its raw file checked against its checksum (INV-2)."""
    parsed, daily, raws = {}, {}, {}
    for key, spec in definitions["series"].items():
        slug = spec["dataset"]
        if slug not in parsed:
            raw = o.raw_input(graph, base, slug)
            path = root / raw.local_path
            if not path.is_file():
                raise SeriesError(raw.local_path, None, "file not found")
            if o.sha256_of(path) != raw.sha256:
                raise SeriesError(raw.local_path, None, f"SHA-256 does not match the distribution of dataset:{slug}")
            parsed[slug], raws[slug] = o.PARSERS[slug](path, raw.local_path), raw
        series, first = parsed[slug], spec.get("first_year", 0)

        def column(name: str) -> dict[date, float]:
            i = series.variables.index(name)
            return {d: float(v[i]) for d, v in series.rows if v[i] is not None and d.year >= first}

        daily[key] = ({k: column(v) for k, v in spec["variables"].items()} if "variables" in spec
                      else column(spec["variable"]))
    return daily, raws
