"""The own-test engine (story 4.4) on invented data with known answers."""

import json
import math
import tomllib
from datetime import date, timedelta

import pytest

from vaderlore import owntests as o

RULES = {"normal_years": 30, "rain_day_mm": 0.1, "alpha": 0.05, "min_effect": 0.10, "max_top": 0.15,
         "early_to": 1900, "late_from": 1961}
FEB = {"from": "02-01", "to": "02-29", "kind": "mean", "direction": "above", "sv": "februari var varm"}
MAR = {"from": "03-01", "to": "03-31", "kind": "mean", "direction": "below", "sv": "mars blev kall"}


def daily(first: int, last: int, value) -> dict[date, float]:
    day, out = date(first, 1, 1), {}
    while day <= date(last, 12, 31):
        out[day] = value(day)
        day += timedelta(days=1)
    return out


def test_windows():
    assert len(o.window_days(FEB, 2000)) == 29 and len(o.window_days(FEB, 1900)) == 28
    winter = o.window_days({"from": "12-01", "to": "02-29"}, 1950)
    assert (winter[0], winter[-1]) == (date(1949, 12, 1), date(1950, 2, 28))
    rain = o.window_days({"from": "07-28", "to": "09-14"}, 1950)
    assert len(rain) == 49
    assert o.window_days({"from": "07-27", "to": "07-27"}, 1950, 11) == [date(1950, 8, 7)]


def test_missing_day_leaves_the_year_out_and_is_counted():
    values = daily(1900, 1950, lambda d: float(d.year % 7 + d.month % 2))
    del values[date(1920, 2, 10)]
    rows, left_out = o.per_year(FEB, MAR, values, RULES)
    assert left_out == 1 and 1920 not in [r.year for r in rows]
    assert len(rows) == 50


def test_normal_is_the_thirty_surrounding_years_without_the_year():
    values = {y: float(y) for y in range(1800, 1900)}
    normal = o.normals(values, 30)
    assert normal[1850] == pytest.approx(1850)  # 15 before and 15 after
    assert normal[1800] == pytest.approx(sum(range(1801, 1831)) / 30)  # the nearest 30
    with pytest.raises(o.OwnTestError):
        o.normals({y: 1.0 for y in range(30)}, 30)


def test_value_equal_to_its_normal_is_neither():
    values = {y: 0.1 for y in range(40)}
    assert not any(hit for _, _, hit in o.occurred(MAR, values, 30).values())


def test_statistics_against_known_values():
    # Newcombe (1998), method 10: 56/70 against 48/80.
    d, low, high = o.newcombe(56, 70, 48, 80)
    assert (round(d, 4), round(low, 4), round(high, 4)) == (0.2, 0.0524, 0.3339)
    # Fisher's tea tasting table.
    assert o.fisher_two_sided(3, 1, 1, 3) == pytest.approx(34 / 70)
    assert o.holm([0.01, 0.04, 0.03, 0.005]) == pytest.approx([0.03, 0.06, 0.06, 0.02])


def test_verdict_rule():
    v = lambda d, p, pc, high: o.verdict(d, p, pc, high, RULES)
    assert v(0.12, 0.001, 0.004, 0.2) == "stammer"
    assert v(0.05, 0.001, 0.004, 0.08) == "stammer-delvis"
    assert v(0.20, 0.03, 0.09, 0.3) == "stammer-delvis"
    assert v(0.02, 0.6, 1.0, 0.13) == "stammer-inte"
    assert v(-0.2, 0.001, 0.004, -0.05) == "stammer-inte"
    assert v(0.05, 0.5, 1.0, 0.25) == "kan-ej-avgoras"  # too few years to decide


def definitions() -> dict:
    return {"rules": RULES, "series": {"s": {"dataset": "uppsala-temperature", "variable": "homogenised",
                                             "place": "uppsala"}},
            "test": [{"id": "t", "saying": "x", "title": "T", "literal_claim": "a", "testable_claim": "b",
                      "series": "s", "sign": FEB, "outcome": MAR, "variant": [{"id": "shifted", "label": "S",
                                                                             "shift_days": 1}]}]}


def test_a_built_in_link_is_found():
    """Every warm February is followed by a cold March: the answer is Stämmer."""
    def value(d: date) -> float:
        warm = d.year % 2 == 0
        if d.month == 2:
            return 2.0 if warm else -2.0
        return -2.0 if warm and d.month == 3 else 2.0
    [run] = o.run_tests(definitions(), {"s": daily(1800, 2020, value)})
    assert run.value == "stammer" and run.main.summary.d > 0.9
    assert run.variants[1].id == "shifted"
    [record] = json.loads(o.results_json([run], definitions(), "2027-01-01"))["tests"]
    assert record["value"] == "stammer" and record["conditions"] == []
    assert "procentenheter" in record["comment"] and record["result"] == "own-test-t"


def test_a_period_difference_becomes_a_condition():
    """The link holds up to 1900 and is reversed after it."""
    def value(d: date) -> float:
        warm = d.year % 2 == 0
        if d.month == 2:
            return 2.0 if warm else -2.0
        cold = warm if d.year <= 1900 else not warm
        return -2.0 if cold and d.month == 3 else 2.0
    [run] = o.run_tests(definitions(), {"s": daily(1800, 2020, value)})
    [record] = json.loads(o.results_json([run], definitions(), "2027-01-01"))["tests"]
    assert run.period_p_corrected < 0.05 and "perioderna" in record["conditions"][0]


def test_uncommitted_definitions_are_refused(tmp_path):
    path = tmp_path / "tests.toml"
    path.write_text("changes = []\n", encoding="utf-8")
    with pytest.raises(o.OwnTestError):
        o.run_owntests(definitions_path=path)


def test_the_real_definitions_parse_and_name_four_tests():
    d = tomllib.loads(o.DEFINITIONS.read_text(encoding="utf-8"))
    assert len(d["test"]) == 4 and d["changes"] == []
    for t in d["test"]:
        for v in o.variants_of_test(t):
            assert v.series in d["series"]
    assert math.isclose(d["rules"]["max_top"], 0.15)
