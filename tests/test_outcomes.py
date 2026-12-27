"""Tests for story 4.6: every saying has a verdict, one reached through a variant, or a
recorded no-prior-work outcome. One test per I/O matrix row of the outcome rules."""

from pathlib import Path

import pytest
from rdflib import RDF, XSD, Literal, URIRef

from conftest import RED_SKY, SJUSOVARE
from vaderlore import outcomes, site as site_module
from vaderlore.check import outcome_problems
from vaderlore.graph import load, verdicts_of, vocab


@pytest.fixture()
def graph(small_graph):
    """The small graph with a test motif holding an assessed saying (red sky) and an
    unassessed one (sjusovare), taken out of their other motifs."""
    loaded = load(small_graph, small_graph / "shapes")
    v = vocab(loaded.base)
    for name in (RED_SKY, SJUSOVARE):
        loaded.data.remove((iri(loaded, f"saying/{name}"), v.hasMotif, None))
    other = iri(loaded, f"saying/{SJUSOVARE}")
    loaded.data.remove((other, v.hasTruthVerdict, None))
    loaded.data.remove((other, v.variantOf, None))
    loaded.data.remove((None, v.variantOf, other))
    loaded.data.remove((other, v.noPriorWorkAsOf, None))
    return loaded


def iri(loaded, local: str) -> URIRef:
    return URIRef(loaded.base + local)


def join(loaded, kind: str = "prediction", motif: str = "motif/test") -> tuple[URIRef, URIRef]:
    v = vocab(loaded.base)
    red, other = iri(loaded, f"saying/{RED_SKY}"), iri(loaded, f"saying/{SJUSOVARE}")
    for saying in (red, other):
        loaded.data.add((saying, v.hasMotif, iri(loaded, motif)))
    loaded.data.add((iri(loaded, motif), v.hasMotifKind, iri(loaded, f"motif-kind/{kind}")))
    return red, other


def record(loaded, saying: URIRef) -> None:
    loaded.data.add((saying, vocab(loaded.base).noPriorWorkAsOf, Literal("2026-12-23", datatype=XSD.date)))


def verdicts_block(loaded, saying: URIRef) -> str:
    return site_module.Site(loaded, site_module.Config(loaded.base, "x@example.org")).verdicts_section(saying)


def rules(loaded, saying: URIRef) -> set[str]:
    node = "saying:" + str(saying).rsplit("/", 1)[-1]
    return {p.rule for p in outcome_problems(loaded.data, loaded.base) if p.node == node}


def test_a_verdict_reached_through_a_motif_is_shown_as_such(graph):
    red, other = join(graph)
    html = verdicts_block(graph, other)
    assert "Via motivet" in html and f'href="/saying/{RED_SKY}"' in html.split("Via motivet")[1]
    for verdict in verdicts_of(graph.data, red, graph.base):
        value = graph.data.value(verdict, vocab(graph.base).hasVerdictValue)
        assert site_module.Site(graph, site_module.Config(graph.base, "x@example.org")).label(value) in html
    assert site_module.NO_PRIOR_WORK not in html
    assert not rules(graph, other)
    assert not (other, vocab(graph.base).hasTruthVerdict, None) in graph.data  # never copied


@pytest.mark.parametrize("kind, motif", [("image", "motif/test"), ("advice", "motif/test"),
                                         ("prediction", "motif/fam-test")])
def test_nothing_passes_through_an_image_advice_or_parent_motif(graph, kind, motif):
    _, other = join(graph, kind, motif)
    record(graph, other)
    html = verdicts_block(graph, other)
    assert "Via motivet" not in html
    assert f"{site_module.NO_PRIOR_WORK} (23 december 2026)" in html
    assert not rules(graph, other)


def test_mates_that_disagree_are_each_shown(graph):
    _, other = join(graph)
    third = iri(graph, "saying/the-third")
    v = vocab(graph.base)
    graph.data.add((third, RDF.type, v.Saying))
    graph.data.add((third, v.hasText, Literal("Third", lang="en")))
    graph.data.add((third, v.hasMotif, iri(graph, "motif/test")))
    verdict = iri(graph, "verdict/third")
    graph.data.add((third, v.hasTruthVerdict, verdict))
    graph.data.add((verdict, v.hasVerdictValue, iri(graph, "verdict-value/stammer-inte")))
    assert verdicts_block(graph, other).count("Via motivet") == 2


def test_a_saying_without_an_outcome_fails_the_check(graph):
    other = iri(graph, f"saying/{SJUSOVARE}")
    assert rules(graph, other) == {"no-outcome"}


def test_a_stale_record_fails_the_check(graph):
    red, other = join(graph)
    record(graph, other)  # reached through the motif
    record(graph, red)    # assessed
    assert rules(graph, other) == {"stale-outcome"}
    assert rules(graph, red) == {"stale-outcome"}


def test_outcomes_are_written_dated_and_counted(small_graph, tmp_path):
    searched = tmp_path / "searched.jsonl"
    loaded, found = outcomes.write(small_graph, searched)
    none = sorted(str(s).rsplit("/", 1)[-1] for s, kind in found.items() if kind == "none")
    searched.write_text(f'{{"saying": "{none[0]}", "date": "2027-01-02"}}\n', encoding="utf-8")
    loaded, found = outcomes.write(small_graph, searched)
    written = (small_graph / "outcomes" / "no-prior-work.ttl").read_text(encoding="utf-8")
    assert f'saying:{none[0]} :noPriorWorkAsOf "2027-01-02"' in written
    assert f'saying:{none[1]} :noPriorWorkAsOf "2026-12-23"' in written
    assert written.count(":noPriorWorkAsOf") == len(none)
    assert outcomes.report(loaded, found).splitlines()[-1].split()[-1] == str(len(found))
    outcomes.write(small_graph, Path(tmp_path / "absent"))  # leave the shared graph as it was
    assert outcome_problems(load(small_graph).data, loaded.base) == []
