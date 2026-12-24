"""Tests for the loader and build check: one per I/O matrix row of stories 2.2
and 2.3, the real graph, and the verify cases. Fixture graphs are validated with the real
shapes in graph/shapes/."""

from pathlib import Path

import shutil

import pytest
from rdflib import RDF, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, PROV, SKOS

from vaderlore.check import check, check_graph, main
from vaderlore.graph import GRAPH_DIR, PLACEHOLDER_BASE, LoadedGraph, load, variants_of, verdicts_of, vocab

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
    assert capsys.readouterr().out.startswith("OK: 2 sayings, 2 attestations, 3 sources, 3 verdicts")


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


# =========================================================================================
# Story 2.3: verdicts, external verdicts and test descriptions
# =========================================================================================

SH = Namespace("http://www.w3.org/ns/shacl#")


def verdict_summary(loaded, verdict):
    """Value, basis, attribution and conditions of a verdict, as local names."""
    v = vocab(loaded.base)
    g = loaded.data

    def local(node):
        return str(node)[len(loaded.base):]

    return {
        "value": local(g.value(verdict, v.hasVerdictValue)),
        "basis": local(g.value(verdict, v.hasBasis)),
        "attributed_to": local(g.value(verdict, PROV.wasAttributedTo)),
        "tier": local(g.value(verdict, v.hasTier)) if g.value(verdict, v.hasTier) else None,
        "conditions": {str(c) for c in g.objects(verdict, v.hasCondition)},
    }


# --- FR-TST-11: two verdicts ---------------------------------------------------------------

def test_saying_with_our_verdict_and_an_external_verdict_returns_both():
    loaded = load(FIXTURES / "valid", SHAPES)
    found = {verdict_summary(loaded, x)["attributed_to"]: verdict_summary(loaded, x)
             for x in verdicts_of(loaded.data, iri(loaded, "saying/red-en"))}
    assert set(found) == {"agent/ours", "agent/a"}
    assert found["agent/ours"]["basis"] == "basis/own-test"
    assert found["agent/a"]["basis"] == "basis/external-source"
    assert all(s["value"] == "verdict-value/stammer-delvis" for s in found.values())
    assert check_graph(loaded) == []


# --- FR-TST-04: value outside the scheme ---------------------------------------------------

def test_verdict_value_outside_the_scheme_fails_naming_the_verdict():
    problems = run("verdict-value-outside-scheme")
    assert failing_nodes(problems) == {"verdict:red-en-ours"}
    assert any(":hasVerdictValue" in p.message for p in problems)


# --- FR-TST-02: who proposed or confirmed a tier -----------------------------------------

def test_tier_with_neither_proposer_nor_confirmer_fails_naming_the_verdict():
    problems = run("tier-neither-proposed-nor-confirmed")
    assert failing_nodes(problems) == {"verdict:red-en-ext"}
    assert any(":tierProposedBy" in p.message for p in problems)


def test_tier_with_only_a_proposer_passes():
    # Tiers are spot-checked, not all confirmed (builder's decision, 2026-12-24).
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    verdict = iri(loaded, "verdict/red-en-ext")
    loaded.data.remove((verdict, v.tierConfirmedBy, None))
    loaded.data.add((verdict, v.tierProposedBy, iri(loaded, "agent/a")))
    assert check_graph(loaded) == []


# --- FR-TST-02: incomplete external verdict ------------------------------------------------

@pytest.mark.parametrize(
    "fixture, missing",
    [
        ("external-verdict-no-source", ":verdictSource"),
        ("external-verdict-no-tier-reason", ":tierReason"),
        ("external-verdict-no-accessed", ":accessedOn"),
        ("external-verdict-no-cites-data", ":citesData"),
    ],
)
def test_incomplete_external_verdict_fails_naming_the_verdict(fixture, missing):
    problems = run(fixture)
    assert failing_nodes(problems) == {"verdict:red-en-ext"}
    assert any(missing in p.message for p in problems)


def test_tier_confirmed_by_a_software_agent_fails_naming_the_verdict():
    problems = run("tier-confirmed-by-software")
    assert failing_nodes(problems) == {"verdict:red-en-ext"}
    assert any(":tierConfirmedBy" in p.message for p in problems)


def _add_external_basis_verdict(loaded, derived_from=None):
    """Add verdict:red-en-derived on red-en: basis external source, none of the fields."""
    v = vocab(loaded.base)
    verdict = iri(loaded, "verdict/red-en-derived")
    g = loaded.data
    g.add((iri(loaded, "saying/red-en"), v.hasTruthVerdict, verdict))
    g.add((verdict, RDF.type, v.Verdict))
    g.add((verdict, v.hasVerdictValue, iri(loaded, "verdict-value/stammer-delvis")))
    g.add((verdict, v.hasBasis, iri(loaded, "basis/external-source")))
    g.add((verdict, PROV.wasAttributedTo, iri(loaded, "agent/ours")))
    g.add((verdict, DCTERMS.date, Literal("2026-12-24", datatype=URIRef("http://www.w3.org/2001/XMLSchema#date"))))
    if derived_from is not None:
        g.add((verdict, PROV.wasDerivedFrom, iri(loaded, derived_from)))
    return verdict


def test_our_verdict_derived_from_a_complete_external_verdict_passes():
    loaded = load(FIXTURES / "valid", SHAPES)
    _add_external_basis_verdict(loaded, derived_from="verdict/red-en-ext")
    assert check_graph(loaded) == []


@pytest.mark.parametrize("derived_from", [None, "verdict/red-en-ours"])
def test_external_basis_with_neither_fields_nor_external_verdict_fails_naming_it(derived_from):
    # verdict/red-en-ours is a verdict, but on our own test, so it does not count.
    loaded = load(FIXTURES / "valid", SHAPES)
    _add_external_basis_verdict(loaded, derived_from=derived_from)
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"verdict:red-en-derived"}
    assert any(":verdictSource" in p.message for p in problems)


def test_external_fields_are_not_required_when_the_basis_is_not_external():
    # verdict:red-en-ours (own test) and verdict:red-sv-ours (observation) have none of them.
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    for local in ("verdict/red-en-ours", "verdict/red-sv-ours"):
        assert loaded.data.value(iri(loaded, local), v.verdictSource) is None
    assert check_graph(loaded) == []


# --- FR-TST-06: two classes, or none -------------------------------------------------------

@pytest.mark.parametrize("fixture", ["testability-two-classes", "testability-none"])
def test_saying_without_exactly_one_testability_class_fails_naming_the_saying(fixture):
    problems = run(fixture)
    assert failing_nodes(problems) == {"saying:red-en"}
    assert any(":hasTestabilityClass" in p.message for p in problems)


# --- FR-KG-05: incomplete verdict ----------------------------------------------------------

@pytest.mark.parametrize(
    "fixture, missing",
    [
        ("verdict-no-value", ":hasVerdictValue"),
        ("verdict-no-basis", ":hasBasis"),
        ("verdict-no-attribution", "prov:wasAttributedTo"),
        ("verdict-no-date", "dct:date"),
    ],
)
def test_incomplete_verdict_fails_naming_the_verdict(fixture, missing):
    problems = run(fixture)
    assert failing_nodes(problems) == {"verdict:red-en-ours"}
    assert any(missing in p.message for p in problems)


# --- FR-KG-05: zero, one and two conditions ------------------------------------------------

def test_verdicts_with_zero_one_and_two_conditions_pass():
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    counts = {
        local: len(list(loaded.data.objects(iri(loaded, local), v.hasCondition)))
        for local in ("verdict/red-sv-ours", "verdict/red-en-ext", "verdict/red-en-ours")
    }
    assert counts == {"verdict/red-sv-ours": 0, "verdict/red-en-ext": 1, "verdict/red-en-ours": 2}
    assert check_graph(loaded) == []


def test_condition_not_in_swedish_fails_naming_the_verdict():
    loaded = load(FIXTURES / "valid", SHAPES)
    verdict = iri(loaded, "verdict/red-en-ours")
    loaded.data.add((verdict, vocab(loaded.base).hasCondition, Literal("with westerly winds", lang="en")))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"verdict:red-en-ours"}


# --- Test method (minimal) -----------------------------------------------------------------

def test_test_method_without_a_description_fails_naming_it():
    loaded = load(FIXTURES / "valid", SHAPES)
    method = iri(loaded, "test-method/red-watch")
    loaded.data.remove((method, vocab(loaded.base).hasDescription, None))
    assert failing_nodes(check_graph(loaded)) == {"testmethod:red-watch"}


# --- The schemes ---------------------------------------------------------------------------

def _scheme_members(loaded, scheme_local):
    return set(loaded.data.subjects(SKOS.inScheme, iri(loaded, scheme_local)))


def _sh_in_values(loaded, path_local):
    """The sh:in list on the property shape for a path (in any shape)."""
    path = vocab(loaded.base)[path_local]
    for prop in loaded.shapes.subjects(SH.path, path):
        lst = loaded.shapes.value(prop, SH["in"])
        if lst is not None:
            return set(loaded.shapes.items(lst))
    raise AssertionError(f"no sh:in for :{path_local}")


def test_verdict_scale_has_exactly_the_four_values():
    loaded = load()
    values = _scheme_members(loaded, "scheme/verdict-values")
    labels = {str(label) for c in values for label in loaded.data.objects(c, SKOS.prefLabel)
              if label.language == "sv"}
    assert labels == {"Stämmer", "Stämmer delvis", "Stämmer inte", "Kan ej avgöras"}


@pytest.mark.parametrize(
    "scheme, path, size",
    [
        ("scheme/verdict-values", "hasVerdictValue", 4),
        ("scheme/bases", "hasBasis", 3),
        ("scheme/tiers", "hasTier", 3),
        ("scheme/testability-classes", "hasTestabilityClass", 4),
    ],
)
def test_shapes_allow_exactly_the_scheme_concepts(scheme, path, size):
    loaded = load()
    members = _scheme_members(loaded, scheme)
    assert len(members) == size
    assert _sh_in_values(loaded, path) == members
    for concept in members:
        assert (concept, RDF.type, SKOS.Concept) in loaded.data
        assert {l.language for l in loaded.data.objects(concept, SKOS.prefLabel)} == {"sv", "en"}


# --- The verify case (story 2.3) -----------------------------------------------------------

def test_verify_case_red_sky_sayings_carry_their_verdicts():
    loaded = load()
    conditions = {"vid västliga vindar", "på mellanbreddgrader"}
    en = iri(loaded, "saying/the-sky-is-red-matt-16")
    sv = iri(loaded, "saying/himmelen-ar-rod-matt-16")

    en_verdicts = {verdict_summary(loaded, x)["attributed_to"]: verdict_summary(loaded, x)
                   for x in verdicts_of(loaded.data, en)}
    assert set(en_verdicts) == {"agent/vaderlore", "agent/loc-science-reference-section"}
    external = en_verdicts["agent/loc-science-reference-section"]
    assert external["tier"] == "tier/t2"
    assert external["basis"] == "basis/external-source"
    assert external["conditions"] == conditions
    ours = en_verdicts["agent/vaderlore"]
    assert ours["basis"] == "basis/external-source"
    assert ours["conditions"] == conditions

    (sv_verdict,) = verdicts_of(loaded.data, sv)
    sv_ours = verdict_summary(loaded, sv_verdict)
    assert sv_ours["attributed_to"] == "agent/vaderlore"
    assert sv_ours["basis"] == "basis/external-source"
    assert sv_ours["conditions"] == conditions

    v = vocab(loaded.base)
    for saying in (en, sv):
        assert loaded.data.value(saying, v.hasTestabilityClass) == iri(loaded, "testability/observation")
    external_iri = iri(loaded, "verdict/the-sky-is-red-matt-16-loc")
    assert loaded.data.value(external_iri, v.tierConfirmedBy) == iri(loaded, "agent/susanne")
    assert loaded.data.value(external_iri, v.tierProposedBy) == iri(loaded, "agent/claude")
    # Our verdicts keep no copy of the tier assessment; they rest on the external verdict.
    for verdict in (verdicts_of(loaded.data, en) - {external_iri}) | {sv_verdict}:
        assert loaded.data.value(verdict, PROV.wasDerivedFrom) == external_iri
        assert loaded.data.value(verdict, v.hasTier) is None
    assert check_graph(loaded) == []


def test_real_sayings_carry_no_ordagrant_or_testbart_until_tested():
    loaded = load()
    v = vocab(loaded.base)
    assert not set(loaded.data.subject_objects(v.literalClaim))
    assert not set(loaded.data.subject_objects(v.testableClaim))


def test_verify_case_removing_only_the_tier_confirmation_passes():
    loaded = load()
    external = iri(loaded, "verdict/the-sky-is-red-matt-16-loc")
    loaded.data.remove((external, vocab(loaded.base).tierConfirmedBy, None))
    assert check_graph(loaded) == []


def test_verify_case_removing_tier_proposer_and_confirmation_fails_naming_the_verdict():
    loaded = load()
    v = vocab(loaded.base)
    external = iri(loaded, "verdict/the-sky-is-red-matt-16-loc")
    loaded.data.remove((external, v.tierConfirmedBy, None))
    loaded.data.remove((external, v.tierProposedBy, None))
    # Our verdicts rest on it, so they fail too: the external verdict is no longer complete.
    assert failing_nodes(check_graph(loaded)) == {
        "verdict:the-sky-is-red-matt-16-loc",
        "verdict:the-sky-is-red-matt-16-vaderlore",
        "verdict:himmelen-ar-rod-matt-16-vaderlore",
    }
