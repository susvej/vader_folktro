"""Tests for story 4.2: class-1 sayings carry a test recipe and class-2 sayings an
observation protocol. One test per row of the I/O matrix."""

from pathlib import Path

import pytest
from rdflib import RDF, URIRef

from conftest import RED_SKY, SAME_DAY, SJUSOVARE
from vaderlore import site as site_module, testmethods
from vaderlore.check import method_problems
from vaderlore.graph import load, vocab


@pytest.fixture()
def graph(small_graph):
    return load(small_graph, small_graph / "shapes")


def iri(loaded, local: str) -> URIRef:
    return URIRef(loaded.base + local)


def rules(loaded, saying: URIRef) -> set[str]:
    node = "saying:" + str(saying).rsplit("/", 1)[-1]
    return {p.rule for p in method_problems(loaded.data, loaded.base) if p.node == node}


def method_of(loaded, saying: URIRef):
    return loaded.data.value(saying, vocab(loaded.base).hasPossibleTestMethod)


def page_block(loaded, saying: URIRef) -> str:
    return site_module.Site(loaded, site_module.Config(loaded.base, "x@example.org")).test_methods(saying)


@pytest.mark.parametrize("name, kind", [(SAME_DAY, "TestRecipe"), (RED_SKY, "ObservationProtocol")])
def test_a_saying_has_its_method_and_fails_the_check_without_it(graph, name, kind):
    saying = iri(graph, f"saying/{name}")
    v = vocab(graph.base)
    assert (method_of(graph, saying), RDF.type, v[kind]) in graph.data
    assert not rules(graph, saying)
    graph.data.remove((saying, v.hasPossibleTestMethod, None))
    assert rules(graph, saying) == {"no-method"}


def test_a_not_testable_saying_may_not_keep_a_method(graph):
    saying, v = iri(graph, f"saying/{RED_SKY}"), vocab(graph.base)
    graph.data.set((saying, v.hasTestabilityClass, iri(graph, "testability/not-testable")))
    assert rules(graph, saying) == {"wrong-method"}
    graph.data.remove((saying, v.hasPossibleTestMethod, None))
    assert not rules(graph, saying)


def test_the_red_sky_page_says_summer_sunsets_are_too_late_for_children(graph):
    html = page_block(graph, iri(graph, "saying/the-sky-is-red-matt-16"))
    assert "Årstid" in html and "För barn" in html and "Inte på sommaren: solen går ner efter" in html


def test_a_recipe_page_names_data_and_the_date(graph):
    html = page_block(graph, iri(graph, f"saying/{SAME_DAY}"))
    assert "Data" in html and "27 juli" in html


@pytest.mark.parametrize("outcome", ["wind", "thunder", "snow", "harvest"])
def test_a_recipe_says_when_the_project_does_not_hold_the_data(outcome):
    method, data, datasets = testmethods.recipe("date_only", outcome, "i mars")
    assert "i mars" in method and "Projektet har" in data and not datasets


def test_a_recipe_on_held_data_points_to_the_datasets():
    _, data, datasets = testmethods.recipe("rain", "temperature", "den 2 februari")
    assert "mätserier" in data and set(datasets) >= {"uppsala-precipitation-97520", "uppsala-temperature"}


def test_the_sign_season_overrides_the_protocol_default():
    assert testmethods.protocol("birds", "days", "spring")[1] == "Tecknet går att se på våren."


def test_the_generated_file_is_the_same_every_time(small_graph):
    path = Path(small_graph) / "outcomes" / "test-methods.ttl"
    before = path.read_bytes()
    testmethods.write(small_graph)
    assert path.read_bytes() == before


def test_a_summer_sunset_is_not_for_children():
    assert testmethods.protocol("evening_sky", "days", "summer")[2].startswith("Nej")


def test_an_own_tested_saying_still_may_not_carry_a_protocol(graph):
    saying, v = iri(graph, f"saying/{SJUSOVARE}"), vocab(graph.base)
    verdict = iri(graph, "verdict/own")
    graph.data.add((saying, v.hasTruthVerdict, verdict))
    graph.data.add((verdict, v.hasBasis, iri(graph, "basis/own-test")))
    graph.data.set((saying, v.hasPossibleTestMethod, method_of(graph, iri(graph, f"saying/{RED_SKY}"))))
    assert rules(graph, saying) == {"wrong-method"}


def test_a_same_day_saying_needs_morning_and_evening_observations():
    method, data, datasets = testmethods.recipe("rain", "rain_same_day", "den 27 juli (Sjusovaredagen)")
    assert "på morgonen den 27 juli" in method and "på kvällen samma dag" in method
    assert data == testmethods.DATA[testmethods.SMHI] and datasets == []
