"""Tests for the loader and build check: one per I/O matrix row of story 2.2,
the real graph, and the verify case. Fixture graphs are validated with the real
shapes in graph/shapes/."""

from pathlib import Path

import shutil

import pytest
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import DCTERMS

from vaderlore.check import check, check_graph, main
from vaderlore.graph import GRAPH_DIR, PLACEHOLDER_BASE, LoadedGraph, load, variants_of, vocab

FIXTURES = Path(__file__).parent / "fixtures"
SHAPES = GRAPH_DIR / "shapes"


def iri(loaded, local: str) -> URIRef:
    """An IRI under the base the graph was loaded with (the configured base)."""
    return URIRef(loaded.base + local)


def run(fixture: str):
    return check(FIXTURES / fixture, SHAPES)


def failing_nodes(problems) -> set[str]:
    return {p.node for p in problems}


# --- FR-KG-03: symmetric variants --------------------------------------------------------

def test_variants_are_symmetric():
    loaded = load(FIXTURES / "valid", SHAPES)
    en, sv = iri(loaded, "saying/red-en"), iri(loaded, "saying/red-sv")
    assert variants_of(loaded.data, en) == {sv}
    assert variants_of(loaded.data, sv) == {en}
    assert check_graph(loaded) == []


# --- FR-KG-02: duplicate ID --------------------------------------------------------------

def test_duplicate_id_fails_naming_both_nodes():
    problems = [p for p in run("duplicate-id") if p.rule == "unique-id"]
    assert failing_nodes(problems) == {"saying:red-en", "saying:other"}


# --- NFR-LANG-02: missing language tag ---------------------------------------------------

def test_missing_language_tag_fails_naming_the_node():
    problems = run("missing-tag")
    assert [(p.node, p.rule) for p in problems] == [("source:s", "language-tag")]
    assert "rdfs:label" in problems[0].message


# --- FR-KG-09: missing licence -----------------------------------------------------------

def test_missing_licence_fails_naming_the_attestation():
    problems = run("missing-licence")
    assert failing_nodes(problems) == {"attestation:red-en"}
    assert any("dct:license" in p.message for p in problems)


# --- FR-KG-04: topics (as rewritten at the modelling review) -----------------------------

def test_saying_with_two_english_topics_passes():
    loaded = load(FIXTURES / "valid", SHAPES)
    topics = set(loaded.data.objects(iri(loaded, "saying/red-en"), vocab(loaded.base).hasTopic))
    assert topics == {Literal("red sky at evening", lang="en"), Literal("red sky at morning", lang="en")}
    assert check_graph(loaded) == []


def test_saying_with_no_topic_fails_naming_the_saying():
    problems = run("no-topic")
    assert failing_nodes(problems) == {"saying:red-en"}
    assert any(":hasTopic" in p.message for p in problems)


# --- FR-KG-06: incomplete attestation ----------------------------------------------------

@pytest.mark.parametrize(
    "fixture, missing",
    [
        ("attestation-no-locator", ":locator"),
        ("attestation-no-date", ":attestedDate"),
        ("attestation-no-original", ":originalText"),
        ("attestation-no-swedish", ":swedishText"),
    ],
)
def test_incomplete_attestation_fails_naming_the_node(fixture, missing):
    problems = run(fixture)
    assert failing_nodes(problems) == {"attestation:red-en"}
    assert any(missing in p.message for p in problems)


# --- The real graph and the verify case --------------------------------------------------

def test_real_graph_passes(capsys):
    assert check() == []
    assert main([]) == 0
    assert capsys.readouterr().out.startswith("OK: 2 sayings, 2 attestations, 2 sources")


def test_real_graph_variants_are_symmetric():
    loaded = load()
    en = iri(loaded, "saying/the-sky-is-red-matt-16")
    sv = iri(loaded, "saying/himmelen-ar-rod-matt-16")
    assert variants_of(loaded.data, en) == {sv}


def test_verify_case_removing_english_licence_fails_naming_the_attestation():
    loaded = load()
    english = iri(loaded, "attestation/the-sky-is-red-matt-16-kjv")
    licences = list(loaded.data.triples((english, DCTERMS.license, None)))
    assert len(licences) == 1
    loaded.data.remove(licences[0])
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"attestation:the-sky-is-red-matt-16-kjv"}


def test_cli_exits_1_and_prints_the_failing_node(capsys):
    assert main([str(FIXTURES / "missing-licence"), "--shapes", str(SHAPES)]) == 1
    out = capsys.readouterr().out
    assert "FAIL attestation:red-en" in out


# --- One place for the IRI base ----------------------------------------------------------

def test_base_can_be_swapped_at_load():
    loaded = load(base="https://vaderlore.example.se/")
    en = URIRef("https://vaderlore.example.se/saying/the-sky-is-red-matt-16")
    sv = URIRef("https://vaderlore.example.se/saying/himmelen-ar-rod-matt-16")
    assert en in set(loaded.data.subjects())
    assert not any(str(s).startswith(PLACEHOLDER_BASE) for s in loaded.data.subjects())
    assert variants_of(loaded.data, en, base=loaded.base) == {sv}
    assert check_graph(loaded) == []


# --- Fixes from review -------------------------------------------------------------------

def test_saying_derived_from_a_non_attestation_fails_naming_the_saying():
    problems = run("saying-not-derived-from-attestation")
    assert failing_nodes(problems) == {"saying:red-en"}
    assert any("prov:wasDerivedFrom" in p.message for p in problems)


def test_literal_with_a_text_datatype_but_no_tag_fails():
    loaded = load(FIXTURES / "valid", SHAPES)
    loaded.data.add((iri(loaded, "source/s"), DCTERMS.description, Literal("x", datatype=URIRef("http://www.w3.org/2001/XMLSchema#normalizedString"))))
    problems = check_graph(loaded)
    assert [(p.node, p.rule) for p in problems] == [("source:s", "language-tag")]


def test_non_turtle_file_under_graph_fails_naming_the_file(tmp_path):
    graph_dir = tmp_path / "graph"
    shutil.copytree(FIXTURES / "valid", graph_dir)
    (graph_dir / "notes.md").write_text("Notes are allowed.", encoding="utf-8")
    stray = graph_dir / "extra.trig"
    stray.write_text("", encoding="utf-8")
    problems = check(graph_dir, SHAPES)
    assert [(p.node, p.rule) for p in problems] == [(str(stray.resolve()), "turtle-only")]


def test_shapes_are_not_loaded_as_content_with_a_relative_path(monkeypatch):
    monkeypatch.chdir(GRAPH_DIR.parent)
    loaded = load("graph", SHAPES)
    assert len(loaded.shapes) > 0
    sh_node_shape = URIRef("http://www.w3.org/ns/shacl#NodeShape")
    assert not set(loaded.data.subjects(None, sh_node_shape))
    assert check_graph(loaded) == []


def test_same_node_with_its_slug_twice_is_not_a_duplicate():
    loaded = load(FIXTURES / "valid", SHAPES)
    loaded.data.add((iri(loaded, "saying/red-en"), vocab(loaded.base).hasID, Literal("red-en")))
    assert not [p for p in check_graph(loaded) if p.rule == "unique-id"]


def test_check_graph_fails_without_shapes():
    loaded = load(FIXTURES / "missing-licence", SHAPES)
    problems = check_graph(LoadedGraph(data=loaded.data, shapes=Graph(), base=loaded.base))
    assert [p.rule for p in problems] == ["shapes"]
