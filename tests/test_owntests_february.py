"""The February additions to the own-test engine (story 4.8) on invented data."""

import tomllib
from datetime import date, timedelta

import pytest

from vaderlore import owntests as o
from vaderlore import owntests_january as j


@pytest.fixture(scope="module")
def definitions() -> dict:
    return tomllib.loads(o.FEBRUARY_DEFINITIONS.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def rules(definitions) -> dict:
    return definitions["rules"]


def span(year: int, value) -> dict[date, float]:
    day, out = date(year, 1, 1), {}
    while day.year == year:
        out[day] = value(day)
        day += timedelta(days=1)
    return out


def value(cond: dict, rules: dict, t: dict, r: dict | None = None, year: int = 2001) -> tuple[str, float]:
    return j.year_value(cond, j.Source({"t": t, "r": r or {}}), year, 0, rules)


def test_ash_wednesday_matches_known_dates():
    ash = j.MOVABLE["ash-wednesday"]
    assert [ash(y) for y in (1900, 2024, 2027)] == [date(1900, 2, 28), date(2024, 2, 14), date(2027, 2, 10)]


def test_snow_days_count_rain_on_days_below_zero_after_the_feast(rules):
    t = span(2027, lambda d: -1.0 if d.month in (2, 3) else 5.0)
    r = span(2027, lambda d: 1.0)
    feast = {"var": "r", "movable": "ash-wednesday"}
    assert value(feast | {"kind": "snow_day"}, rules, t, r, 2027) == ("ok", 1.0)
    after = feast | {"offset": 1, "to": "12-31", "kind": "snow_days"}
    assert value(after, rules, t, r, 2027) == ("ok", 49.0)  # 11 February to 31 March
    assert value(after | {"kind": "snow_days_at_least", "at_least": 50}, rules, t, r, 2027) == ("ok", 0.0)


def test_spring_by_spring_length_and_summer_start(rules):
    # Above zero from 1 March, 10 degrees from 1 May.
    t = span(2001, lambda d: -1.0 if d.month < 3 else 5.0 if d.month < 5 else 10.0)
    window = {"var": "t", "from": "02-15"}
    assert value(window | {"to": "03-14", "kind": "spring_by"}, rules, t) == ("ok", 1.0)
    assert value(window | {"to": "02-28", "kind": "spring_by"}, rules, t) == ("ok", 0.0)
    summer = window | {"to": "09-30"}
    assert value(summer | {"kind": "summer_start"}, rules, t) == ("ok", float(date(2001, 5, 1).timetuple().tm_yday))
    assert value(summer | {"kind": "spring_length"}, rules, t) == ("ok", 61.0)
    assert value(summer | {"kind": "summer_start"}, rules, span(2001, lambda d: 5.0))[0] == "missing"


def test_every_february_test_computes_on_invented_series(definitions):
    from test_owntests_january import invented

    runs = j.run_tests(definitions, invented(definitions))
    by_id = {r.definition["id"]: r for r in runs}
    assert len(runs) == 12
    assert by_id["feb-25"].history.series == ["hadcet-min"]
    assert by_id["feb-02"].today.series == ["uppsala", "stockholm-minmax"]
    assert j.results_json(runs, definitions, "2027-01-01")
    assert all(j.method_text(r.definition, definitions, len(runs)) for r in runs)


def test_the_rain_threshold_is_named_only_where_rain_is_used(definitions):
    tests = {t["id"]: t for t in definitions["test"]}
    named = lambda i: "Regn är minst" in j.method_text(tests[i], definitions, len(tests))  # noqa: E731
    assert not named("feb-01") and not named("feb-25")
    assert named("feb-03") and named("feb-10")


def test_uncommitted_february_definitions_stop_the_run(tmp_path):  # FR-TST-07
    def committed(path, repo):
        if path.name == "tests-february.toml":
            raise o.OwnTestError("tests-february.toml has uncommitted changes")

    out = tmp_path / "results.json"
    with pytest.raises(o.OwnTestError, match="uncommitted"):
        o.run_owntests(results_json_path=out, committed=committed,
                       february=(o.FEBRUARY_DEFINITIONS, tmp_path / "february.json"))
    assert not out.exists() and not (tmp_path / "february.json").exists()
