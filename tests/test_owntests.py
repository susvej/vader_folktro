"""The own-test engine (story 4.4) on invented data with known answers."""

import dataclasses
import json
import math
import tomllib
from datetime import date, timedelta

import pytest

from vaderlore import import_verdicts as iv
from vaderlore import owntests as o
from vaderlore.graph import GRAPH_DIR
from vaderlore.site import WORDING, Config, Site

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
    assert left_out == {1920} and 1920 not in [r.year for r in rows]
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


# --- our verdict from a test ------------------------------------------------------------------

def external(value: str) -> dict:
    return {"kind": "external", "key": "K1", "saying": "x", "work": "N3", "status": "ok", "value": value,
            "agreement": None, "row": "1", "basis": "assertion", "cites_data": False, "finding": "F."}


RESULT = {"id": "t", "saying": "x", "value": "stammer", "drafted": "2027-01-01", "literal_claim": "a",
          "testable_claim": "b", "result": "own-test-t", "comment": "c", "uncertainty": "u", "conditions": []}


def test_the_test_replaces_our_verdict_and_keeps_the_external_one():
    old = {"kind": "ours", "saying": "x", "value": "stammer-inte"}
    records = iv.apply_own_tests([external("stammer-inte"), old], [RESULT])
    [ext, ours] = records
    assert ext["agreement"] == "disagrees"
    assert ours["value"] == "stammer" and ours["rests_on"] == ["K1"]
    turtle = iv.saying_turtle("x", [ext], ours, iv.read_survey(iv.DEFAULT_SURVEY), "2027-01-01")
    assert ":hasBasis basis:own-test" in turtle and ":supportedBy result:own-test-t" in turtle
    assert "prov:wasDerivedFrom verdict:x-k1 ,\n        result:own-test-t" in turtle


def test_a_saying_without_a_result_keeps_its_records():
    """No series, no test: nothing about the saying changes, so it gets no verdict from us."""
    records = [external("stammer")]
    assert iv.apply_own_tests(records, []) == records
    assert iv.apply_own_tests(records, [RESULT | {"saying": "y"}])[0] == records[0]


def test_a_result_that_depends_on_a_choice_says_so():
    """The link is between the sign day and the next; shifting the dates a day loses it."""
    def value(d: date) -> float:
        warm = d.year % 2 == 0
        if d.month == 2:
            return 2.0 if warm else -2.0
        return -2.0 if warm and d.month == 3 else 2.0
    [run] = o.run_tests(definitions(), {"s": daily(1800, 2020, value)})
    assert "innehåller noll" not in o.verdict_texts(run, RULES, "Uppsala", 1)["uncertainty"]
    weak = run.variants[1].summary
    run.variants[1].summary = dataclasses.replace(weak, low=-0.1, high=0.1)
    assert "innehåller noll): S." in o.verdict_texts(run, RULES, "Uppsala", 1)["uncertainty"]


# --- the test page (FR-TST-07, NFR-RIG-01), on the committed graph ------------------------------

def test_a_test_page_shows_claim_method_result_data_and_script(real_graph):
    site = Site(real_graph, Config(real_graph.base, "x@example.org"), GRAPH_DIR)
    january = [t["id"] for t in tomllib.loads(o.JANUARY_DEFINITIONS.read_text(encoding="utf-8"))["test"]]
    february = [t["id"] for t in tomllib.loads(o.FEBRUARY_DEFINITIONS.read_text(encoding="utf-8"))["test"]]
    assert sorted(site.tested()) == sorted(["anders", "februari-mars", "kall-vinter", "sjusovare", *january, *february])
    html = site.test_page("sjusovare")
    for part in ("Ordspråket säger", "Det vi kunde pröva", "Metod", "Holms metod", "95 % intervall", "1836–2025",
                 "version 2026-12-24", 'href="/data/derived/own-tests/sjusovare.csv"', "/blob/",
                 "Regnmängd i stället för antal regndagar"):
        assert part in html, part
    _, verdict, saying = site.tested()["sjusovare"]
    assert 'href="/test/sjusovare"' in site.saying_page(saying)


def test_a_january_page_shows_today_first_and_history_directly_under(real_graph):  # FR-TST-09, NFR-LIC-02
    site = Site(real_graph, Config(real_graph.base, "x@example.org"), GRAPH_DIR)
    html = site.test_page("jan-04")
    today, history = html.index("Vår bedömning i dag:"), html.index("Historiskt (mellersta England, 1772–")
    assert today < history < html.index("<dl")
    assert "</strong></p>\n<p class=\"history-verdict\">" in html
    for part in ("Ordspråket säger", "Det vi kunde pröva", "Metod", "17", "Met Office", "Open Government Licence 3.0", "version 2026-12-29",
                 "tests-january.toml", "/blob/", 'href="/data/derived/own-tests/jan-04-historiskt.csv"'):
        assert part in html, part
    _, verdict, saying = site.tested()["jan-04"]
    page = site.saying_page(saying)
    order = [page.index(x) for x in ("Så prövade vi ordspråket", "Stämmer det i dag i Sverige?",
                                     "Stämde det historiskt i England?", "Andra sätt att räkna")]
    assert order == sorted(order)
    assert 'href="/test/jan-04"' in page and "BLIR DÅ" in page


def test_january_pages_name_columns_stand_ins_and_licences(real_graph):
    site = Site(real_graph, Config(real_graph.base, "x@example.org"), GRAPH_DIR)
    day19 = site.test_page("jan-19")
    assert "Jämförelsetal" in day19 and "Utfall med tecknet" not in day19
    assert "räknade vi fram utfallet" in day19
    assert "Utfall med tecknet" in site.test_page("jan-18")
    mole = site.answer(site.tested()["jan-16"][2])
    assert mole.index("Vår bedömning i dag:") < mole.index("Historiskt (Potsdam") < mole.index("<dl")
    assert "Vi har inga uppgifter om mullvadar." in mole
    assert "Open Government Licence" in site.test_page("jan-04").split("Våra tabeller, år för år (")[1].split("):")[0]


def test_an_undecided_saying_names_the_clear_side_results_and_claims_no_agreement(real_graph):
    site = Site(real_graph, Config(real_graph.base, "x@example.org"), GRAPH_DIR)
    assert "Räknar man på andra sätt syns ett samband åt motsatt håll" in site.test_page("jan-25")
    assert "varken håller med eller säger emot" in site.saying_page(site.tested()["jan-04"][2])


def test_petri_stol_is_decided_on_22_february_and_explains_why(real_graph):
    site = Site(real_graph, Config(real_graph.base, "x@example.org"), GRAPH_DIR)
    saying = site.tested()["jan-18"][2]
    page = site.saying_page(saying)
    for part in ("Därför prövar vi 22 februari", "wetter.de", "18 januari"):
        assert part in page, part
    assert "22 februari var en frostdag" in site.test_page("jan-18")
    assert "Petri stol har firats på två dagar" in site.test_page("jan-18")
    assert "mer troligt än inte" in site.test_page("jan-18-priska")


def test_a_february_page_shows_both_verdicts_counts_and_the_foreign_licence(real_graph):  # FR-TST-05, FR-TST-09
    site = Site(real_graph, Config(real_graph.base, "x@example.org"), GRAPH_DIR)
    page = site.test_page("feb-25")
    for part in ("Vår bedömning i dag", "Historiskt (mellersta England, 1878", "OM: den 24 februari", "DÅ: år med",
                 "Open Government Licence", "tests-february.toml"):
        assert part in page, part
    answers = page.split("Stämmer det i dag i Sverige?")[1].split("För den som vill ha statistiken")[0]
    assert "p = " not in answers and "intervall" not in answers


def test_every_tested_saying_has_both_questions(real_graph):
    site = Site(real_graph, Config(real_graph.base, "x@example.org"), GRAPH_DIR)
    tested = site.tested()
    assert len(tested) == 34  # 4 of story 4.4, 18 January, 12 February
    for test, (_, verdict, saying) in tested.items():
        page = site.saying_page(saying)
        how = "Så prövade vi ordspråket" if test in WORDING else "Sätt att operationalisera"
        for part in (how, "Stämmer det i dag i Sverige?", "Stämde det historiskt i "):
            assert part in page, (test, part)
    assert "Stämde det historiskt i Tyskland (Potsdam)?" in site.saying_page(tested["kall-vinter"][2])


def test_the_method_text_shows_the_note_and_any_change_of_rules():
    plain = o.method_text(RULES, 4)
    assert "Ändrat" not in plain and "Holms metod" in plain
    text = o.method_text(RULES, 4, "Vi prövar mars.", ["Gränsen ändrades."])
    assert text.startswith("Vi prövar mars. ") and text.endswith("bestämdes: Gränsen ändrades.")


def test_a_period_counts_its_own_left_out_years():
    values = daily(1800, 2020, lambda d: float(d.year % 7 + d.month % 2))
    del values[date(1850, 3, 3)], values[date(1990, 2, 3)], values[date(1991, 2, 3)]
    [run] = o.run_tests(definitions(), {"s": values})
    assert (run.main.summary.left_out, run.early.left_out, run.late.left_out) == (3, 1, 2)


def test_a_story_resting_on_our_test_alone_has_no_empty_source_list(real_graph):
    site = Site(real_graph, Config(real_graph.base, "x@example.org"), GRAPH_DIR)
    saying = site.tested()["februari-mars"][2]
    block = site.widespread(saying)
    assert 'href="/test/februari-mars"' in block and "Källor till bedömningen" not in block


def test_every_test_has_plain_wording_for_each_of_its_variants(real_graph):
    site = Site(real_graph, Config(real_graph.base, "x@example.org"), GRAPH_DIR)
    for test, (_, verdict, saying) in site.tested().items():
        assert site.wording(verdict), test
        page = site.saying_page(saying)  # a variant without a sentence raises KeyError
        assert "Så prövade vi ordspråket" in page and "procentenheter" not in page.split("<h2>Källa</h2>")[0], test
