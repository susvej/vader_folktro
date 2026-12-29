"""The January additions to the own-test engine (story 4.7) on invented data."""

import json
import math
import random
import tomllib
from datetime import date, timedelta

import pytest

from vaderlore import owntests as o
from vaderlore import owntests_january as j
from vaderlore.series import SeriesError


@pytest.fixture(scope="module")
def definitions() -> dict:
    return tomllib.loads(o.JANUARY_DEFINITIONS.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def rules(definitions) -> dict:
    return definitions["rules"]


def daily(first: int, last: int, value) -> dict[date, float]:
    day, out = date(first, 1, 1), {}
    while day <= date(last, 12, 31):
        out[day] = value(day)
        day += timedelta(days=1)
    return out


def invented(definitions: dict, first: dict | None = None) -> dict:
    """Seeded noise in the shape of every series."""
    rng = random.Random(7)
    temperature = lambda d: round(5 - 10 * math.cos(2 * math.pi * d.timetuple().tm_yday / 365) + rng.gauss(0, 6), 1)
    out = {}
    for key, spec in definitions["series"].items():
        start = (first or {}).get(key, max(spec.get("first_year", 1800), 1800))
        if "variables" in spec:
            mean = daily(start, 2025, temperature)
            out[key] = {"min": {d: round(v - 4, 1) for d, v in mean.items()},
                        "max": {d: round(v + 4, 1) for d, v in mean.items()}}
        elif spec["variable"] == "precipitation":
            out[key] = daily(start, 2025, lambda d: round(max(0.0, rng.gauss(0, 3)), 1))
        else:
            out[key] = daily(start, 2025, temperature)
    return out


def test_new_moons_match_known_dates():
    assert j.new_moons(2000)[0] == date(2000, 1, 6)
    assert j.new_moons(2024) == [date(2024, 1, 11), date(2024, 2, 9), date(2024, 3, 10), date(2024, 4, 8)]
    # January 2014 had two new moons; the first one counts.
    assert j.new_moons(2014)[0] == date(2014, 1, 1)


def test_thirds_are_strictly_beyond_the_twentieth_and_tenth_value(rules):
    values = {y: float(y - 1900) for y in range(1900, 1931)}  # 31 years: the other 30 surround 1915
    assert j.thirds(values, "hi", rules)[1915][1] == 20.0
    assert j.thirds(values, "lo", rules)[1915][1] == 9.0
    flat = {y: 1.0 for y in range(1900, 1940)}
    cond = {"var": "t", "from": "01-01", "kind": "mean", "direction": "hi"}
    hits, _ = j.condition(cond, j.Source({"t": {date(y, 1, 1): 1.0 for y in flat}}), 0, rules)
    assert not any(hit for _, _, hit in hits.values())


def value_of(cond, values, rules, year=1950, shift=0, mean_mode=False):
    return j.year_value(cond, j.Source(values, mean_mode), year, shift, rules)


def test_physical_limits_and_daily_mean_stand_ins(rules):
    day = {date(1950, 1, 18): -0.1}
    frost = {"var": "f", "from": "01-18", "kind": "frost_day"}
    assert value_of(frost, {"min": day}, rules) == ("ok", 1.0)
    assert value_of(frost, {"min": {date(1950, 1, 18): 0.0}}, rules) == ("ok", 0.0)
    thaw = {"var": "f", "from": "01-18", "kind": "thaw"}
    zero = {date(1950, 1, 18): 0.0}
    assert value_of(thaw, {"max": zero}, rules) == ("ok", 1.0)
    assert value_of(thaw, {"max": zero}, rules, mean_mode=True) == ("ok", 0.0)
    snow = {"var": "r", "from": "01-01", "to": "01-02", "kind": "snow", "direction": "hi"}
    both = {"r": {date(1950, 1, 1): 4.0, date(1950, 1, 2): 6.0},
            "t": {date(1950, 1, 1): -2.0, date(1950, 1, 2): 1.0}}
    assert value_of(snow, both, rules) == ("ok", 4.0)


def test_last_frost_spring_and_the_forty_days(rules):
    year = daily(1950, 1950, lambda d: -5.0 if d <= date(1950, 3, 10) or d == date(1950, 4, 20) else 3.0)
    last = {"var": "f", "from": "01-01", "to": "06-30", "kind": "last_frost", "direction": "hi", "shift": False}
    assert value_of(last, {"min": year}, rules, shift=11) == ("ok", float(date(1950, 4, 20).timetuple().tm_yday))
    spring = {"var": "t", "from": "02-15", "to": "07-31", "kind": "spring_start", "direction": "hi"}
    assert value_of(spring, {"t": year}, rules) == ("ok", float(date(1950, 3, 11).timetuple().tm_yday))
    ice = {"var": "f", "from": "01-19", "days": 40, "kind": "ice_days", "direction": "hi"}
    assert len(j.cond_days(ice, 1950, 0)) == 40 and j.cond_days(ice, 1950, 0)[-1] == date(1950, 2, 27)
    assert value_of(ice, {"max": year}, rules) == ("ok", 40.0)


def test_missing_day_leaves_the_year_out_and_is_counted(rules):  # FR-TST-07
    values = daily(1900, 1950, lambda d: float(d.year % 7))
    del values[date(1920, 11, 3)]
    sign = {"var": "t", "from": "01-04", "kind": "mean", "direction": "hi"}
    outcome = {"var": "t", "from": "11-01", "to": "11-30", "kind": "mean", "direction": "hi"}
    rows, left_out = j.per_year([(sign, None), (outcome, None)], j.Source({"t": values}), 0, rules)
    assert left_out == {1920} and len(rows) == 50


def test_two_conditions_must_both_hold_and_negate_turns_round(rules):
    wet = daily(1900, 1950, lambda d: 1.0 if d.year % 2 else 0.0)
    warm = daily(1900, 1950, lambda d: float(d.year % 5))
    sign = {"var": "t", "from": "01-26", "kind": "mean", "direction": "hi"}
    both = {"var": "r", "from": "01-26", "kind": "any_rain"}
    rows, _ = j.per_year([(sign, both), (both | {"negate": True}, None)], j.Source({"t": warm, "r": wet}), 0, rules)
    assert all(not r.sign for r in rows if r.year % 2 == 0)
    assert any(r.sign for r in rows)
    assert all(r.outcome == (r.year % 2 == 0) for r in rows)


def test_day_without_a_sign(rules):
    assert j.binomial_two_sided(8, 10, 0.5) == pytest.approx(112 / 1024)
    rows = [j.DayRow(1900 + i, i < 60, 3, 6) for i in range(100)]
    s = j.compare_summary(rows, 0)
    assert (s.with_sign, s.without_sign, s.d) == (0.6, 0.5, pytest.approx(0.1))
    assert s.low < 0.1 < s.high and s.sign_years == s.n == 100


def test_more_likely_than_not_is_the_share_of_years_with_frost_either_night(definitions, rules):
    test = next(t for t in definitions["test"] if t["id"] == "jan-18-priska")
    low = {date(y, 1, d): (-1.0 if d == 19 and y % 4 else 1.0) for y in range(1900, 1960) for d in (18, 19)}
    rows, left_out = j.share_rows(test, j.Source({"min": low}), 0, rules)
    s = j.share_summary(test["against"])(rows, len(left_out))
    assert (s.n, s.with_sign, s.without_sign, s.d) == (60, 0.75, 0.5, pytest.approx(0.25))
    assert o.verdict(s.d, s.p, s.p, s.high, rules) == "stammer"


def test_every_saying_gets_both_verdicts(definitions, rules):
    runs = j.run_tests(definitions, invented(definitions))
    assert len(runs) == 18
    for run in runs:
        assert run.today_value in o.VALUE_SV and run.history_value in o.VALUE_SV
        assert all(r.year >= rules["today_from"] for r in run.today.rows)
        assert run.today.series[0].startswith(("uppsala", "stockholm"))
    by_id = {r.definition["id"]: r for r in runs}
    assert by_id["jan-25"].history.series == ["potsdam-minmax"]
    assert by_id["jan-25"].today.series == ["stockholm-minmax"]
    assert by_id["jan-04"].history.series == ["hadcet"]
    assert [v.series for v in by_id["jan-04"].variants if v.id == "regn"] == [["hadewp"]]
    assert by_id["jan-13"].variants[0].series == ["uppsala"]
    # Each of the two kinds of verdict is its own Holm family.
    for attr, results in (("p_today", [r.today for r in runs]), ("p_history", [r.history for r in runs])):
        assert [getattr(r, attr) for r in runs] == o.holm([x.summary.p if x.summary else 1.0 for x in results])
    tests = json.loads(j.results_json(runs, definitions, "2027-01-01"))["tests"]
    assert all(t["history"]["result"] == t["result"] + "-historiskt" for t in tests)
    assert all(j.method_text(r.definition, definitions, len(runs)) for r in runs)


def test_under_fifty_years_gives_no_period_comparison_and_says_so(definitions):  # FR-TST-09
    runs = j.run_tests(definitions, invented(definitions, {"potsdam": 1893}))
    run = next(r for r in runs if r.definition["id"] == "jan-15")
    assert run.period_p_corrected is None and run.early is None
    text = json.loads(j.results_json(runs, definitions, "2027-01-01"))["tests"]
    assert "Ingen jämförelse mellan perioderna" in next(t for t in text if t["id"] == "jan-15")["history"]["comment"]


def test_under_fifty_modern_years_gives_no_verdict_for_today(definitions):  # FR-TST-09
    runs = j.run_tests(definitions, invented(definitions, {"uppsala-rain": 1990}))
    run = next(r for r in runs if r.definition["id"] == "jan-29")
    assert run.today_value == "kan-ej-avgoras"
    tests = json.loads(j.results_json(runs, definitions, "2027-01-01"))["tests"]
    assert "Ingen bedömning för i dag" in next(t for t in tests if t["id"] == "jan-29")["comment"]


def test_nothing_to_compare_is_undecided(definitions, rules):  # NFR-RIG-01
    result = j.Result("main", "", ["uppsala"], [], None, set())
    assert j._value(result, 1.0, rules) == "kan-ej-avgoras"
    assert "inget år eller varje år" in j.comment_text(definitions["test"][0], result, 1.0, "kan-ej-avgoras",
                                                       "Uppsala", rules)


def test_uncommitted_january_definitions_stop_the_run(tmp_path):  # FR-TST-05
    def committed(path, repo):
        if path.name == "tests-january.toml":
            raise o.OwnTestError("tests-january.toml has uncommitted changes")

    out = tmp_path / "results.json"
    with pytest.raises(o.OwnTestError, match="uncommitted"):
        o.run_owntests(results_json_path=out, committed=committed,
                       january=(o.JANUARY_DEFINITIONS, tmp_path / "january.json"))
    assert not out.exists() and not (tmp_path / "january.json").exists()


def test_changed_raw_file_stops_the_run(definitions, tmp_path):  # INV-2
    from vaderlore.graph import GRAPH_DIR, configured_base
    from vaderlore.pipeline import _graph_without

    graph = _graph_without(GRAPH_DIR, (GRAPH_DIR / "shapes").resolve(), [], None, configured_base())
    raw = tmp_path / "data" / "raw"
    raw.mkdir(parents=True)
    for spec in definitions["series"].values():
        local = o.raw_input(graph, configured_base(), spec["dataset"]).local_path
        (tmp_path / local).write_bytes(b"changed")
    with pytest.raises(SeriesError, match="SHA-256"):
        j.load_daily(definitions, graph, configured_base(), tmp_path)
