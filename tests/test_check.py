"""Tests for the loader and build check: one per I/O matrix row of stories 2.2,
2.3 and 2.4, the real graph, and the verify cases. Fixture graphs are validated with the real
shapes in graph/shapes/."""

from pathlib import Path

import re
import shutil

import pytest
from rdflib import RDF, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, PROV, RDFS, SKOS

from vaderlore.check import EDTF, check, check_graph, edtf_form, main
from vaderlore.graph import (
    GRAPH_DIR, PLACEHOLDER_BASE, LoadedGraph, load, sharing_topic, variants_of, verdicts_of, vocab,
)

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

def test_attestation_without_a_licence_passes():
    """Plan change log of story 3.1 (owner, 2026-12-25): an attestation whose record states
    no licence carries none; its citation is enough. The fixture's attestation has none."""
    assert run("missing-licence") == []


def test_source_without_a_licence_fails_naming_the_source():
    loaded = load(FIXTURES / "missing-licence", SHAPES)
    source = iri(loaded, "source/s")
    loaded.data.remove((source, DCTERMS.license, None))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"source:s"}
    assert any("dct:license" in p.message for p in problems)


def test_saying_without_a_licence_fails_naming_the_saying():
    loaded = load(FIXTURES / "missing-licence", SHAPES)
    saying = iri(loaded, "saying/red-en")
    loaded.data.remove((saying, DCTERMS.license, None))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"saying:red-en"}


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

def test_attestation_without_a_year_passes():
    """Since story 3.1 the year is optional: a saying is never left out for lack of a
    date (plan change log, owner 2026-12-25)."""
    assert run("attestation-no-date") == []


@pytest.mark.parametrize(
    "fixture, missing",
    [
        ("attestation-no-locator", ":locator"),
        ("attestation-no-original", ":originalText"),
    ],
)
def test_incomplete_attestation_fails_naming_the_node(fixture, missing):
    problems = run(fixture)
    assert failing_nodes(problems) == {"attestation:red-en"}
    assert any(missing in p.message for p in problems)


# --- Story 3.2: translations on sayings, variant links -----------------------------------

def test_attestation_with_an_english_original_and_no_translation_passes():
    """Story 3.2 moved the translation rule to the saying: the attestation keeps only its
    verbatim original (its saying carries the translation)."""
    assert run("attestation-no-swedish") == []


def test_translation_inside_the_original_literal_fails_naming_the_saying():
    """NFR-LANG-02 matrix row: a German saying whose :hasText holds both the original and
    the Swedish, with no separate :swedishText @sv, fails the check, naming the saying."""
    problems = run("saying-translation-in-original")
    assert failing_nodes(problems) == {"saying:lichtmess-de"}
    assert any(":swedishText" in p.message for p in problems)
    assert main([str(FIXTURES / "saying-translation-in-original"), "--shapes", str(SHAPES)]) == 1


def test_non_swedish_saying_needs_its_translator_and_one_translation():
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    en = iri(loaded, "saying/red-en")
    loaded.data.remove((en, v.translatedBy, None))
    assert failing_nodes(check_graph(loaded)) == {"saying:red-en"}
    loaded = load(FIXTURES / "valid", SHAPES)
    loaded.data.add((en, v.swedishText, Literal("Himlen är röd.", lang="sv")))
    assert failing_nodes(check_graph(loaded)) == {"saying:red-en"}
    loaded = load(FIXTURES / "valid", SHAPES)
    loaded.data.set((en, v.swedishText, Literal("Red sky.", lang="en")))
    assert failing_nodes(check_graph(loaded)) == {"saying:red-en"}


def test_sayings_sharing_a_labelled_motif_pass():
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    motif = iri(loaded, "motif/rod-himmel")
    loaded.data.add((motif, RDF.type, v.Motif))
    loaded.data.add((motif, RDFS.label, Literal("Röd himmel: väderomslag", lang="sv")))
    loaded.data.add((motif, v.hasMotifKind, iri(loaded, "motif-kind/prediction")))
    for s in ("saying/red-en", "saying/red-sv"):
        loaded.data.add((iri(loaded, s), v.hasMotif, motif))
    assert check_graph(loaded) == []


def test_saying_linked_to_an_undeclared_motif_fails_naming_the_saying():
    """FR-CNT-04 matrix row: :hasMotif to a node that is not a declared :Motif fails."""
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    loaded.data.add((iri(loaded, "saying/red-sv"), v.hasMotif, iri(loaded, "motif/nowhere")))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"saying:red-sv"}
    assert any(":hasMotif" in p.message for p in problems)


def test_motif_without_a_swedish_label_fails_naming_the_motif():
    """FR-CNT-04 matrix row: a :Motif with no label, or only a non-Swedish one, fails."""
    for labels in ([], [Literal("Red sky", lang="en")]):
        loaded = load(FIXTURES / "valid", SHAPES)
        v = vocab(loaded.base)
        motif = iri(loaded, "motif/rod-himmel")
        loaded.data.add((motif, RDF.type, v.Motif))
        loaded.data.add((motif, v.hasMotifKind, iri(loaded, "motif-kind/prediction")))
        for lab in labels:
            loaded.data.add((motif, RDFS.label, lab))
        loaded.data.add((iri(loaded, "saying/red-sv"), v.hasMotif, motif))
        problems = check_graph(loaded)
        assert failing_nodes(problems) == {f"<{motif}>"}, problems
        assert any("Swedish rdfs:label" in p.message for p in problems)


def test_motif_kind_and_contradiction_are_checked():
    """FR-CNT-04 (stories 3.6 and 3.5): exactly one kind, from the scheme; a contradiction
    points only to a declared motif."""
    def problems(*triples):
        loaded = load(FIXTURES / "valid", SHAPES)
        v = vocab(loaded.base)
        for name in ("a", "b"):
            loaded.data.add((iri(loaded, f"motif/{name}"), RDF.type, v.Motif))
            loaded.data.add((iri(loaded, f"motif/{name}"), RDFS.label, Literal(name, lang="sv")))
        loaded.data.add((iri(loaded, "motif/b"), v.hasMotifKind, iri(loaded, "motif-kind/prediction")))
        for pred, target in triples:
            loaded.data.add((iri(loaded, "motif/a"), v[pred], iri(loaded, target)))
        return [p.message for p in check_graph(loaded)]
    assert problems(("hasMotifKind", "motif-kind/prediction"), ("contradictsMotif", "motif/b")) == []
    for bad in ([], [("hasMotifKind", "motif-kind/prediction"), ("hasMotifKind", "motif-kind/image")],
                [("hasMotifKind", "motif-kind/rule")]):
        assert any(":hasMotifKind" in m for m in problems(*bad))
    assert any(":contradictsMotif" in m for m in problems(("hasMotifKind", "motif-kind/prediction"), ("contradictsMotif", "motif/nowhere")))
    # story 3.8: a parent link points only to a declared motif
    assert problems(("hasMotifKind", "motif-kind/prediction"), ("broaderMotif", "motif/b")) == []
    assert any(":broaderMotif" in m for m in problems(("hasMotifKind", "motif-kind/prediction"), ("broaderMotif", "motif/nowhere")))


def test_real_non_swedish_sayings_carry_one_swedish_translation_by_claude(real_graph):
    """FR-CNT-03 on the real graph: every saying whose text is not Swedish has exactly one
    :swedishText @sv and :translatedBy; imported ones are by Claude and not yet checked."""
    loaded = real_graph
    g, v = loaded.data, vocab(loaded.base)
    claude = URIRef(loaded.base + "agent/claude")
    other = [s for s in g.subjects(RDF.type, v.Saying)
             if {t.language for t in g.objects(s, v.hasText)} != {"sv"}]
    assert len(other) > 100  # the Candlemas tracer alone brings 188
    for saying in other:
        sv = list(g.objects(saying, v.swedishText))
        assert len(sv) == 1 and sv[0].language == "sv", saying
        assert g.value(saying, v.translatedBy) == claude, saying
        assert g.value(saying, v.translationCheckedBy) is None


# --- The real graph and the verify case --------------------------------------------------

def test_real_graph_passes(capsys):
    assert main([]) == 0  # exit 0 only when the real graph has no problem (check() == [])
    out = capsys.readouterr().out
    m = re.match(r"OK: (\d+) sayings, (\d+) attestations, ", out)
    assert m, out
    # story 3.1 had 2,646 sayings and 3,585 attestations; story 3.4 and later only add
    assert int(m[1]) >= 2646 and int(m[2]) >= 3585
    # 3 hand-written verdicts (Matt. 16) plus at least story 4.1's 135 external ones and 78 of ours
    assert int(re.search(r", (\d+) verdicts, 84 events, 2 climate periods", out)[1]) >= 216


def test_real_graph_variants_are_symmetric(real_graph):
    loaded = real_graph
    en = iri(loaded, "saying/the-sky-is-red-matt-16")
    sv = iri(loaded, "saying/himmelen-ar-rod-matt-16")
    assert variants_of(loaded.data, en) == {sv}


def test_verify_case_removing_english_licence_still_passes(small_graph):
    """Since story 3.1 an attestation's licence is optional (plan change log, 2026-12-25).
    On the small copy of the real graph (it holds the verify case), as checking a changed
    full graph takes most of a minute."""
    loaded = load(small_graph)
    english = iri(loaded, "attestation/the-sky-is-red-matt-16-kjv")
    licences = list(loaded.data.triples((english, DCTERMS.license, None)))
    assert len(licences) == 1
    loaded.data.remove(licences[0])
    assert check_graph(loaded) == []


def test_cli_exits_1_and_prints_the_failing_node(capsys):
    assert main([str(FIXTURES / "attestation-no-locator"), "--shapes", str(SHAPES)]) == 1
    out = capsys.readouterr().out
    assert "FAIL attestation:red-en" in out


# --- One place for the IRI base ----------------------------------------------------------

def test_base_can_be_swapped_at_load(small_graph):
    loaded = load(small_graph, base="https://vaderlore.example.se/")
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


def test_shapes_are_not_loaded_as_content_with_a_relative_path(monkeypatch, small_graph):
    monkeypatch.chdir(small_graph.parent)  # the small graph: a copy of the real graph's layout
    loaded = load("graph", small_graph / "shapes")  # relative graph, absolute shapes inside it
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


def test_tier_with_only_a_proposer_fails_naming_the_verdict():
    # Story 4.1 (FR-TST-02): a person confirms every tier; a tier only proposed is not enough.
    # This reverses story 2.3's "proposer alone passes" (builder's decision, 2026-12-24).
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    verdict = iri(loaded, "verdict/red-en-ext")
    loaded.data.remove((verdict, v.tierConfirmedBy, None))
    loaded.data.add((verdict, v.tierProposedBy, iri(loaded, "agent/a")))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"verdict:red-en-ext"}
    assert any(":tierConfirmedBy" in p.message for p in problems)


def test_tier_proposed_by_claude_only_fails_the_build_check_naming_the_verdict(tmp_path, capsys):
    """I/O matrix FR-TST-02 (story 4.1): a fixture whose tier Claude proposed and no person
    confirmed makes vaderlore-check exit non-zero, naming the verdict."""
    graph_dir = tmp_path / "graph"
    shutil.copytree(FIXTURES / "valid", graph_dir)
    data = graph_dir / "data.ttl"
    text = data.read_text(encoding="utf-8")
    assert text.count("    :tierConfirmedBy agent:person ;\n") == 1
    text = text.replace("    :tierConfirmedBy agent:person ;\n", "    :tierProposedBy agent:claude ;\n")
    text += '\nagent:claude a prov:Agent , prov:SoftwareAgent ; rdfs:label "Claude"@sv .\n'
    data.write_text(text, encoding="utf-8")
    assert main([str(graph_dir), "--shapes", str(SHAPES)]) == 1
    out = capsys.readouterr().out
    assert "FAIL verdict:red-en-ext" in out and ":tierConfirmedBy" in out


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


def test_verdict_scale_has_exactly_the_four_values(real_graph):
    loaded = real_graph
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
        ("scheme/date-precision", "hasDatePrecision", 6),
        ("scheme/evidence-types", "hasEvidenceType", 3),
        ("scheme/calendars", "hasCalendar", 3),
    ],
)
def test_shapes_allow_exactly_the_scheme_concepts(scheme, path, size, real_graph):
    loaded = real_graph
    members = _scheme_members(loaded, scheme)
    assert len(members) == size
    assert _sh_in_values(loaded, path) == members
    for concept in members:
        assert (concept, RDF.type, SKOS.Concept) in loaded.data
        assert {l.language for l in loaded.data.objects(concept, SKOS.prefLabel)} == {"sv", "en"}


# --- The verify case (story 2.3) -----------------------------------------------------------

def test_verify_case_red_sky_sayings_carry_their_verdicts(real_graph, small_graph):
    loaded = real_graph
    conditions = {"vid västliga vindar", "på mellanbreddgrader"}
    en = iri(loaded, "saying/the-sky-is-red-matt-16")
    sv = iri(loaded, "saying/himmelen-ar-rod-matt-16")

    site_agent, claude = iri(loaded, "agent/vaderlore"), iri(loaded, "agent/claude")

    def attributed(x):
        # Our verdicts are attributed to the site and, since story 4.1, to Claude, who drafted them.
        agents = set(loaded.data.objects(x, PROV.wasAttributedTo))
        if site_agent in agents:
            assert agents == {site_agent, claude}
            return "agent/vaderlore"
        return verdict_summary(loaded, x)["attributed_to"]

    en_verdicts = {attributed(x): verdict_summary(loaded, x) for x in verdicts_of(loaded.data, en)}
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
    assert attributed(sv_verdict) == "agent/vaderlore"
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
    # The full real graph passing is test_real_graph_passes; the small graph holds the
    # Matt. 16 sayings and verdicts.
    assert check_graph(load(small_graph, small_graph / "shapes")) == []


def test_only_sayings_with_our_verdict_carry_ordagrant_and_testbart(real_graph):
    """Story 4.1 (FR-TST-05): a saying carries Ordagrant and Testbart exactly when it has
    our verdict, and then one of each."""
    loaded = real_graph
    g, v = loaded.data, vocab(loaded.base)
    ours_agent = iri(loaded, "agent/vaderlore")
    with_ours = {s for s, vd in g.subject_objects(v.hasTruthVerdict) if (vd, PROV.wasAttributedTo, ours_agent) in g}
    assert len(with_ours) >= 80  # 78 from story 4.1 and the Matt. 16 pair
    assert set(g.subjects(v.literalClaim)) == with_ours
    assert set(g.subjects(v.testableClaim)) == with_ours
    for s in with_ours:
        assert len(list(g.objects(s, v.literalClaim))) == 1 and len(list(g.objects(s, v.testableClaim))) == 1


def test_verify_case_removing_only_the_tier_confirmation_fails_naming_the_verdict(small_graph):
    # Story 4.1 (FR-TST-02) reverses story 2.3: the proposer alone is no longer enough.
    loaded = load(small_graph)
    external = iri(loaded, "verdict/the-sky-is-red-matt-16-loc")
    loaded.data.remove((external, vocab(loaded.base).tierConfirmedBy, None))
    # Our verdicts rest on it, so they fail too: the external verdict is no longer complete.
    assert failing_nodes(check_graph(loaded)) == {
        "verdict:the-sky-is-red-matt-16-loc",
        "verdict:the-sky-is-red-matt-16-vaderlore",
        "verdict:himmelen-ar-rod-matt-16-vaderlore",
    }


def test_verify_case_removing_tier_proposer_and_confirmation_fails_naming_the_verdict(small_graph):
    loaded = load(small_graph)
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


# =========================================================================================
# Story 2.4: events, dates with precision and climate periods
# =========================================================================================

def local(loaded, node) -> str:
    return str(node)[len(loaded.base):]


def event_summary(loaded, event):
    """Date, precision, calendar and evidence types of an event, as local names."""
    v = vocab(loaded.base)
    g = loaded.data
    return {
        "date": g.value(event, v.hasDate),
        "precision": local(loaded, g.value(event, v.hasDatePrecision)),
        "calendar": local(loaded, g.value(event, v.hasCalendar)),
        "evidence": {local(loaded, e) for e in g.objects(event, v.hasEvidenceType)},
    }


# --- FR-HIS-02: season date ----------------------------------------------------------------

def test_event_dated_by_season_passes_and_returns_date_and_precision():
    loaded = load(FIXTURES / "valid", SHAPES)
    summary = event_summary(loaded, iri(loaded, "event/frost-1658"))
    assert summary["date"] == Literal("1658-24", datatype=EDTF)
    assert summary["precision"] == "precision/season"
    assert summary["calendar"] == "calendar/julian"
    assert check_graph(loaded) == []


# --- FR-HIS-02: missing precision, or two ----------------------------------------------------

@pytest.mark.parametrize("fixture", ["event-no-precision", "event-two-precisions"])
def test_event_without_exactly_one_precision_fails_naming_the_event(fixture):
    problems = run(fixture)
    assert failing_nodes(problems) == {"event:frost-1658"}
    assert any(":hasDatePrecision" in p.message for p in problems)


# --- FR-HIS-02: bad date ---------------------------------------------------------------------

@pytest.mark.parametrize(
    "fixture, expected",
    [("event-date-not-edtf", "not a valid EDTF date"), ("event-date-wrong-precision", "form of a day")],
)
def test_bad_event_date_fails_naming_the_event(fixture, expected):
    problems = run(fixture)
    assert failing_nodes(problems) == {"event:frost-1658"}
    assert [p.rule for p in problems] == ["edtf-date"]
    assert expected in problems[0].message


@pytest.mark.parametrize(
    "value, form",
    [
        ("1658-02-09", "day"), ("1658-02", "month"), ("1658-24", "season"), ("1658-21", "season"),
        ("1658", "year"), ("1658-02-30", None), ("1658-13", None), ("1658-25", None),
        ("1658-00", None), ("winter 1658", None), ("58", None),
        # story 6.2: ranges of whole years (start before end) and decades
        ("1867/1869", "years"), ("1869/1867", None), ("1867/1867", None), ("1867/69", None),
        ("1867-05/1869", None), ("175X", "decade"),
        # story 6.4: years before year 1 (480 BC is -0479)
        ("-0479", "year"), ("-0479-09", "month"), ("-0479-09-29", "day"), ("-0479-24", "season"),
        ("-0479/-0477", "years"), ("-0479/0009", "years"), ("-0477/-0479", None), ("-479", None),
        ("-0479-02-30", None), ("17X5", None), ("17XX", None), ("175x", None),
        ("１６５８", None),  # full-width digits are not EDTF
        ("1658-02-09\n", None), ("1658\n", None),  # no trailing newline
    ],
)
def test_edtf_forms(value, form):
    assert edtf_form(value) == form


def test_event_date_as_a_plain_string_fails_naming_the_event():
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    event = iri(loaded, "event/frost-1658")
    loaded.data.remove((event, v.hasDate, None))
    loaded.data.add((event, v.hasDate, Literal("1658-24", lang="en")))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"event:frost-1658"}
    assert any(":hasDate" in p.message for p in problems)


# --- FR-HIS-02 (story 6.2): ranges of years and decades -------------------------------------

def with_date(date: str, precision: str):
    """The valid fixture with event:frost-1658 dated ``date`` at ``precision``."""
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    event = iri(loaded, "event/frost-1658")
    loaded.data.set((event, v.hasDate, Literal(date, datatype=EDTF)))
    loaded.data.set((event, v.hasDatePrecision, iri(loaded, f"precision/{precision}")))
    return loaded


@pytest.mark.parametrize("date, precision", [("1867/1869", "years"), ("175X", "decade")])
def test_range_and_decade_pass(date, precision):
    assert check_graph(with_date(date, precision)) == []


@pytest.mark.parametrize(
    "date, precision, expected",
    [
        ("1869/1867", "years", "not a valid EDTF date"),
        ("1867/1869", "year", "form of a range of years"),
        ("17X5", "decade", "not a valid EDTF date"),
        ("1750", "decade", "form of a year"),
        ("175X", "year", "form of a decade"),
    ],
)
def test_bad_range_or_decade_fails_naming_the_event(date, precision, expected):
    problems = check_graph(with_date(date, precision))
    assert [(p.node, p.rule) for p in problems] == [("event:frost-1658", "edtf-date")]
    assert expected in problems[0].message


@pytest.mark.parametrize(
    "date, precision, fails",
    [("1721/1723", "years", True), ("1722/1723", "years", False),
     ("172X", "decade", True), ("173X", "decade", False)],
)
def test_instrumental_rule_uses_the_start_year(date, precision, fails):
    loaded = with_date(date, precision)
    v = vocab(loaded.base)
    loaded.data.add((iri(loaded, "event/frost-1658"), v.hasEvidenceType, iri(loaded, "evidence-type/instrumental")))
    problems = check_graph(loaded)
    assert [(p.node, p.rule) for p in problems] == ([("event:frost-1658", "pre-1722-instrumental")] if fails else [])


# --- INV-4 (story 6.2): the event text --------------------------------------------------------

def test_event_with_one_swedish_text_passes():
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    loaded.data.add((iri(loaded, "event/frost-1658"), v.hasText, Literal("Vintern var kall.", lang="sv")))
    assert check_graph(loaded) == []


@pytest.mark.parametrize(
    "texts",
    [
        [Literal("The winter was cold.", lang="en")],
        [Literal("Vintern var kall.")],
        [Literal("Vintern var kall.", lang="sv"), Literal("Vintern var mycket kall.", lang="sv")],
    ],
    ids=["english", "untagged", "two"],
)
def test_event_text_not_swedish_or_two_fails_naming_the_event(texts):
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    for t in texts:
        loaded.data.add((iri(loaded, "event/frost-1658"), v.hasText, t))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"event:frost-1658"}
    assert any(":hasText" in p.message for p in problems)


# --- FR-HIS-06: evidence type ----------------------------------------------------------------

@pytest.mark.parametrize("fixture", ["event-no-evidence-type", "event-evidence-outside-scheme"])
def test_event_evidence_type_missing_or_outside_the_scheme_fails_naming_the_event(fixture):
    problems = run(fixture)
    assert failing_nodes(problems) == {"event:frost-1658"}
    assert any(":hasEvidenceType" in p.message for p in problems)


# --- FR-HIS-06: pre-1722 instrumental --------------------------------------------------------

def test_instrumental_evidence_before_1722_fails_naming_the_event():
    problems = run("event-pre-1722-instrumental")
    assert [(p.node, p.rule) for p in problems] == [("event:frost-1658", "pre-1722-instrumental")]


@pytest.mark.parametrize("date, precision, fails", [("1721-12-31", "day", True), ("1722", "year", False)])
def test_instrumental_evidence_boundary_is_1722(date, precision, fails):
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    event = iri(loaded, "event/frost-1658")
    loaded.data.set((event, v.hasDate, Literal(date, datatype=EDTF)))
    loaded.data.set((event, v.hasDatePrecision, iri(loaded, f"precision/{precision}")))
    loaded.data.add((event, v.hasEvidenceType, iri(loaded, "evidence-type/instrumental")))
    problems = check_graph(loaded)
    assert bool(problems) == fails
    if fails:
        assert [(p.node, p.rule) for p in problems] == [("event:frost-1658", "pre-1722-instrumental")]


# --- FR-KG-04: shared topic ------------------------------------------------------------------

def test_event_and_saying_sharing_a_topic_reach_each_other():
    loaded = load(FIXTURES / "valid", SHAPES)
    event, saying = iri(loaded, "event/frost-1658"), iri(loaded, "saying/red-sv")
    frost = Literal("frost", lang="en")
    assert frost in set(loaded.data.objects(event, vocab(loaded.base).hasTopic))
    assert frost in set(loaded.data.objects(saying, vocab(loaded.base).hasTopic))
    assert sharing_topic(loaded.data, event) == {saying}
    # red-sv shares its red-sky topics with red-en, and frost with the event.
    assert sharing_topic(loaded.data, saying) == {event, iri(loaded, "saying/red-en")}
    assert check_graph(loaded) == []


def test_event_topic_not_in_english_fails_naming_the_event():
    loaded = load(FIXTURES / "valid", SHAPES)
    event = iri(loaded, "event/frost-1658")
    loaded.data.add((event, vocab(loaded.base).hasTopic, Literal("frost", lang="sv")))
    assert failing_nodes(check_graph(loaded)) == {"event:frost-1658"}


def test_event_without_a_source_fails_naming_the_event():
    loaded = load(FIXTURES / "valid", SHAPES)
    event = iri(loaded, "event/frost-1658")
    loaded.data.remove((event, DCTERMS.source, None))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"event:frost-1658"}
    assert any("dct:source" in p.message for p in problems)


# --- FR-KG-10: unsourced climate link --------------------------------------------------------

@pytest.mark.parametrize(
    "fixture, node",
    [("event-climate-context-no-source", "event:frost-1658"),
     ("saying-climate-context-no-source", "saying:red-sv")],
)
def test_climate_context_without_a_cited_source_fails_naming_the_event_or_saying(fixture, node):
    problems = run(fixture)
    assert failing_nodes(problems) == {node}
    # The folded sh:detail part, in [...], names the missing :citedSource on the context.
    details = [p.message.split(" [", 1)[1] for p in problems if " [" in p.message]
    assert details and all(":citedSource" in d and "climatecontext:" in d for d in details)


def test_climate_context_on_something_else_than_an_event_or_saying_fails():
    loaded = load(FIXTURES / "valid", SHAPES)
    loaded.data.add((iri(loaded, "source/s"), vocab(loaded.base).hasClimateContext,
                     iri(loaded, "climate-context/frost-1658-lia")))
    assert failing_nodes(check_graph(loaded)) == {"source:s"}


def test_climate_context_linked_from_nothing_fails_naming_it():
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    loaded.data.remove((iri(loaded, "event/frost-1658"), v.hasClimateContext, None))
    assert failing_nodes(check_graph(loaded)) == {"climatecontext:frost-1658-lia"}


def test_event_without_a_calendar_passes():
    # Some sources do not state the calendar (Öland 1676, Uppsala 1722): omit it (INV-1).
    loaded = load(FIXTURES / "valid", SHAPES)
    loaded.data.remove((iri(loaded, "event/frost-1658"), vocab(loaded.base).hasCalendar, None))
    assert check_graph(loaded) == []


def test_event_with_two_calendars_fails_naming_the_event():
    loaded = load(FIXTURES / "valid", SHAPES)
    loaded.data.add((iri(loaded, "event/frost-1658"), vocab(loaded.base).hasCalendar, iri(loaded, "calendar/gregorian")))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"event:frost-1658"}
    assert any(":hasCalendar" in p.message for p in problems)


def test_climate_period_carried_directly_by_an_event_fails_naming_the_event():
    problems = run("event-climate-period-direct")
    assert failing_nodes(problems) == {"event:frost-1658"}
    assert any(":climatePeriod" in p.message for p in problems)


def test_direct_climate_period_link_is_not_a_climate_context():
    # A period linked directly, with no context node, fails on the event.
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    loaded.data.add((iri(loaded, "event/frost-1658"), v.hasClimateContext, iri(loaded, "climate-period/lia")))
    assert failing_nodes(check_graph(loaded)) == {"event:frost-1658"}


# --- :attests widened to events --------------------------------------------------------------

def test_attestation_of_an_event_passes():
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    attestation = iri(loaded, "attestation/red-sv")
    loaded.data.set((attestation, v.attests, iri(loaded, "event/frost-1658")))
    loaded.data.remove((iri(loaded, "saying/red-sv"), PROV.wasDerivedFrom, attestation))
    loaded.data.add((iri(loaded, "saying/red-sv"), PROV.wasDerivedFrom, iri(loaded, "attestation/red-en")))
    assert check_graph(loaded) == []


def test_attestation_of_a_source_fails_naming_the_attestation():
    loaded = load(FIXTURES / "valid", SHAPES)
    loaded.data.set((iri(loaded, "attestation/red-sv"), vocab(loaded.base).attests, iri(loaded, "source/s")))
    assert failing_nodes(check_graph(loaded)) == {"attestation:red-sv"}


# --- The verify case (story 2.4) -------------------------------------------------------------

def test_verify_case_1658_belts_event_returns_date_precision_calendar_and_evidence(capsys, real_graph, small_graph):
    loaded = real_graph
    v = vocab(loaded.base)
    event = iri(loaded, "event/1658-crossing-of-the-belts")
    assert event_summary(loaded, event) == {
        "date": Literal("1658-02-09", datatype=EDTF),
        "precision": "precision/day",
        "calendar": "calendar/julian",
        "evidence": {"evidence-type/documentary", "evidence-type/proxy"},
    }
    assert loaded.data.value(event, v.sourceDate) == Literal("30 januari 1658 (g.s.)", lang="sv")
    assert set(loaded.data.objects(event, v.hasTopic)) == {Literal("sea ice", lang="en"), Literal("frost", lang="en")}
    sources = {local(loaded, s) for s in loaded.data.objects(event, DCTERMS.source)}
    assert "source/bengtsson-2017-vatten" in sources and "source/neumann-1978-bams" in sources
    for source in loaded.data.objects(event, DCTERMS.source):
        assert loaded.data.value(source, DCTERMS.license) is not None  # INV-2

    (context,) = loaded.data.objects(event, v.hasClimateContext)
    assert local(loaded, loaded.data.value(context, v.climatePeriod)) == "climate-period/little-ice-age"
    assert local(loaded, loaded.data.value(context, v.citedSource)) == "source/bengtsson-2017-vatten"
    assert loaded.data.value(context, v.uncertainty).language == "sv"

    # The full real graph passing is test_real_graph_passes; the small graph holds every
    # event file of the real graph, so the check and its event count are run on it.
    assert check_graph(load(small_graph)) == []
    assert main([str(small_graph), "--shapes", str(small_graph / "shapes")]) == 0
    assert "84 events" in capsys.readouterr().out


def test_verify_case_removing_the_cited_source_fails_naming_the_1658_event(small_graph):
    loaded = load(small_graph)
    context = iri(loaded, "climate-context/1658-crossing-of-the-belts-little-ice-age")
    loaded.data.remove((context, vocab(loaded.base).citedSource, None))
    assert failing_nodes(check_graph(loaded)) == {"event:1658-crossing-of-the-belts"}


# --- Story 3.1: observable flag, day name, class (FR-CNT-06, FR-CNT-07, FR-TST-06) ------

def test_saying_without_the_observable_flag_fails_naming_the_saying():
    problems = run("saying-no-observable")
    assert failing_nodes(problems) == {"saying:red-sv"}
    assert any(":observable" in p.message for p in problems)


def test_saying_with_two_observable_flags_fails_naming_the_saying():
    loaded = load(FIXTURES / "valid", SHAPES)
    loaded.data.add((iri(loaded, "saying/red-sv"), vocab(loaded.base).observable, Literal(False)))
    assert failing_nodes(check_graph(loaded)) == {"saying:red-sv"}


def test_day_dated_saying_without_a_day_name_fails_naming_the_saying():
    problems = run("saying-day-no-day-name")
    assert failing_nodes(problems) == {"saying:red-sv"}
    assert any(":dayName" in p.message for p in problems)


def test_day_dated_saying_with_a_swedish_day_name_passes():
    loaded = load(FIXTURES / "saying-day-no-day-name", SHAPES)
    loaded.data.add((iri(loaded, "saying/red-sv"), vocab(loaded.base).dayName, Literal("Sjusovaredagen", lang="sv")))
    assert check_graph(loaded) == []


def test_day_name_not_in_swedish_fails_naming_the_saying():
    loaded = load(FIXTURES / "saying-day-no-day-name", SHAPES)
    loaded.data.add((iri(loaded, "saying/red-sv"), vocab(loaded.base).dayName, Literal("Seven Sleepers", lang="en")))
    assert failing_nodes(check_graph(loaded)) == {"saying:red-sv"}


def test_reviewed_by_a_software_agent_fails_naming_the_saying():
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    claude = iri(loaded, "agent/claude")
    loaded.data.add((claude, RDF.type, PROV.Agent))
    loaded.data.add((claude, RDF.type, PROV.SoftwareAgent))
    loaded.data.add((iri(loaded, "saying/red-sv"), v.extractedBy, claude))
    assert check_graph(loaded) == []
    loaded.data.add((iri(loaded, "saying/red-sv"), v.reviewedBy, claude))
    assert failing_nodes(check_graph(loaded)) == {"saying:red-sv"}


def test_real_imported_sayings_each_have_a_class_flag_and_located_attestation(real_graph):
    """FR-TST-06, FR-CNT-06, FR-CNT-05, FR-CNT-01 on the real graph: every imported saying has
    one class, one flag, its text @sv, and attestations with a locator and @sv original."""
    loaded = real_graph
    g, v = loaded.data, vocab(loaded.base)
    imported = [s for s in g.subjects(RDF.type, v.Saying) if g.value(s, v.extractedBy) is not None]
    swedish = [s for s in imported if {t.language for t in g.objects(s, v.hasText)} == {"sv"}]
    assert len(swedish) >= 2644  # 2,644 in story 3.1; story 3.4 and later only add
    for saying in imported:
        assert len(list(g.objects(saying, v.hasTestabilityClass))) == 1
        assert len(list(g.objects(saying, v.observable))) == 1
        (lang,) = {t.language for t in g.objects(saying, v.hasText)}  # FR-CNT-01: one tagged text
        atts = list(g.subjects(v.attests, saying))
        assert atts
        originals = set()
        for att in atts:
            assert g.value(att, v.locator) is not None
            originals.add(g.value(att, v.originalText).language)
        assert None not in originals
        if lang == "sv":  # story 3.1: Swedish sayings have only Swedish originals
            assert originals == {"sv"}
        else:  # story 3.2: the text's language is that of its main attestation
            assert lang in originals


def test_attestation_licence_given_as_a_literal_fails_naming_the_attestation():
    """The licence is optional on an attestation, but when given it must be an IRI (INV-2)."""
    loaded = load(FIXTURES / "missing-licence", SHAPES)
    loaded.data.add((iri(loaded, "attestation/red-en"), DCTERMS.license, Literal("CC BY 4.0", lang="en")))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"attestation:red-en"}
    assert any("dct:license" in p.message for p in problems)
