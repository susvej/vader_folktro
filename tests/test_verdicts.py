"""Tests for story 4.1: prior-work verdicts and our verdict, with Ordagrant and Testbart.

One test per I/O matrix row (the NFR-LIC-02 row is a manual review), the shapes added in
the story, the importer (vaderlore-import-verdicts) and the real graph. Fixture graphs are
validated with the real shapes in graph/shapes/; site pages come from the small real graph
(conftest), which holds the Anders and red-sky sayings with their verdict files."""

import json
import shutil
from pathlib import Path

import pytest
from rdflib import RDF, Literal, URIRef
from rdflib.namespace import PROV

from conftest import ANDERS, RED_SKY, SJUSOVARE
from vaderlore import import_verdicts as iv
from vaderlore.check import check_graph
from vaderlore.graph import GRAPH_DIR, load, verdicts_of, vocab
from vaderlore.site import NOT_WORD_FOR_WORD, main as site_main

FIXTURES = Path(__file__).parent / "fixtures"
SHAPES = GRAPH_DIR / "shapes"


def iri(loaded, local: str) -> URIRef:
    return URIRef(loaded.base + local)


def failing_nodes(problems) -> set[str]:
    return {p.node for p in problems}


@pytest.fixture(scope="module")
def site(tmp_path_factory, small_graph) -> Path:
    out = tmp_path_factory.mktemp("site41") / "site"
    assert site_main([str(small_graph), "--shapes", str(small_graph / "shapes"), "--out", str(out)]) == 0
    return out


def page(site: Path, saying: str) -> str:
    return (site / "saying" / saying / "index.html").read_text(encoding="utf-8")


def verdicts_block(content: str) -> str:
    """The verdicts of a saying page; for a tested saying from how it was operationalised."""
    for how in ("Så prövade vi ordspråket", "Sätt att operationalisera"):
        if f"<h2>{how}</h2>" in content:
            return content[content.index(f"<h2>{how}</h2>"):content.index("<h2>Källa</h2>")]
    start = content.index("<h2>Bedömningar</h2>")
    return content[start:content.index("</section>", start)]


# --- Fixture helpers: make the fixture's own-test verdict "ours" ---------------------------

def with_our_verdict():
    """The valid fixture, with verdict:red-en-ours attributed to the site (agent:vaderlore),
    which makes it our verdict. red-en already carries Ordagrant and Testbart."""
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    ours_agent = iri(loaded, "agent/vaderlore")
    loaded.data.add((ours_agent, RDF.type, PROV.Agent))
    verdict = iri(loaded, "verdict/red-en-ours")
    loaded.data.add((verdict, PROV.wasAttributedTo, ours_agent))
    # An own-test verdict of ours needs a derived result behind it; these tests are not about that.
    loaded.data.set((verdict, v.hasBasis, iri(loaded, "basis/observation")))
    return loaded, v, verdict


def test_our_own_test_verdict_without_a_derived_result_fails():
    loaded, v, verdict = with_our_verdict()
    loaded.data.add((verdict, v.uncertainty, Literal("Osäkert.", lang="sv")))
    loaded.data.set((verdict, v.hasBasis, iri(loaded, "basis/own-test")))
    problems = check_graph(loaded)
    assert [p.node for p in problems] == ["verdict:red-en-ours"]
    assert "supportedBy" in problems[0].message


# --- NFR-RIG-01: our verdict without uncertainty or basis -----------------------------------

def test_our_verdict_with_uncertainty_passes():
    loaded, v, verdict = with_our_verdict()
    loaded.data.add((verdict, v.uncertainty, Literal("Osäkert: en enda källa.", lang="sv")))
    assert check_graph(loaded) == []


def test_our_verdict_without_uncertainty_fails_naming_the_verdict():
    loaded, v, verdict = with_our_verdict()
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"verdict:red-en-ours"}
    assert any("uncertainty" in p.message for p in problems)


def test_our_verdict_without_basis_fails_naming_the_verdict():
    loaded, v, verdict = with_our_verdict()
    loaded.data.add((verdict, v.uncertainty, Literal("Osäkert.", lang="sv")))
    loaded.data.remove((verdict, v.hasBasis, None))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"verdict:red-en-ours"}
    assert any(":hasBasis" in p.message for p in problems)


def test_uncertainty_not_in_swedish_fails_naming_the_verdict():
    loaded, v, verdict = with_our_verdict()
    loaded.data.add((verdict, v.uncertainty, Literal("Uncertain.", lang="en")))
    assert "verdict:red-en-ours" in failing_nodes(check_graph(loaded))


# --- FR-TST-05: a saying with our verdict needs Ordagrant and Testbart ----------------------

@pytest.mark.parametrize("claim", ["literalClaim", "testableClaim"])
def test_saying_with_our_verdict_but_no_ordagrant_or_testbart_fails_naming_the_saying(claim):
    loaded, v, verdict = with_our_verdict()
    loaded.data.add((verdict, v.uncertainty, Literal("Osäkert.", lang="sv")))
    loaded.data.remove((iri(loaded, "saying/red-en"), v[claim], None))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"saying:red-en"}
    assert any("Ordagrant" in p.message for p in problems)


def test_saying_without_our_verdict_needs_no_ordagrant():
    loaded = load(FIXTURES / "valid", SHAPES)
    v = vocab(loaded.base)
    loaded.data.remove((iri(loaded, "saying/red-en"), v.literalClaim, None))
    loaded.data.remove((iri(loaded, "saying/red-en"), v.testableClaim, None))
    assert check_graph(loaded) == []


# --- Agreement links and the verdict review marker -----------------------------------------

def test_agreement_with_an_external_verdict_passes():
    loaded, v, verdict = with_our_verdict()
    loaded.data.add((verdict, v.uncertainty, Literal("Osäkert.", lang="sv")))
    loaded.data.add((verdict, v.partlyAgreesWith, iri(loaded, "verdict/red-en-ext")))
    assert check_graph(loaded) == []


def test_agreement_with_a_verdict_that_is_not_external_fails_naming_our_verdict():
    loaded, v, verdict = with_our_verdict()
    loaded.data.add((verdict, v.uncertainty, Literal("Osäkert.", lang="sv")))
    loaded.data.add((verdict, v.agreesWith, iri(loaded, "verdict/red-sv-ours")))
    problems = check_graph(loaded)
    assert failing_nodes(problems) == {"verdict:red-en-ours"}
    assert any(":agreesWith" in p.message for p in problems)


def test_verdict_reviewed_by_a_software_agent_fails_naming_the_verdict():
    loaded, v, verdict = with_our_verdict()
    loaded.data.add((verdict, v.uncertainty, Literal("Osäkert.", lang="sv")))
    loaded.data.add((verdict, v.reviewedBy, iri(loaded, "agent/a")))
    assert failing_nodes(check_graph(loaded)) == {"verdict:red-en-ours"}


# --- FR-TST-12: SMHI tested the saying -------------------------------------------------------

def test_smhi_tested_saying_shows_our_analysis_then_smhi_cited_and_linked(site):
    block = verdicts_block(page(site, ANDERS))
    ours, smhi = block.index("Vår bedömning: Stämmer inte"), block.index("– källa: SMHI")
    assert ours < smhi  # our analysis first
    assert "DÅ: år med mildare jul än normalt" in block
    assert ('<a href="https://www.smhi.se/kunskapsbanken/meteorologi/kuriosa-om-vader/anders-slaskar-julen-braskar"'
            ' rel="noreferrer">Anders slaskar, julen braskar</a>') in block
    smhi_part = block[smhi:]
    assert "<dt>Läst</dt><dd>23 december 2026</dd>" in smhi_part  # the page is undated
    assert "<dt>Datum</dt>" not in smhi_part.split("<dt>Källa</dt>")[0]
    assert "<dt>Vår syn</dt><dd>vi håller med</dd>" in smhi_part
    assert "T1 – " in smhi_part and "bekräftad av Susanne" in smhi_part
    assert "T1 – Den nationella vädertjänsten" in smhi_part  # the tier reason in Swedish
    assert "den motsatta formen ”Om Anders slaskar skall julen braska”" in smhi_part  # the form SMHI tested
    assert "Källans grund: data." in smhi_part


# --- FR-TST-05: Ordagrant, Testbart and the not-word-for-word statement -----------------------

@pytest.mark.parametrize("saying", [ANDERS, RED_SKY, "the-sky-is-red-matt-16", "himmelen-ar-rod-matt-16"])
def test_tested_saying_shows_ordagrant_testbart_and_not_word_for_word(site, saying):
    block = verdicts_block(page(site, saying))
    if "<h2>Så prövade vi ordspråket</h2>" in block:  # a test of our own, in plain words
        assert "Ordspråk prövas inte ord för ord." in block
        assert "Ordspråket säger:" in block and "Det vi kunde pröva:" in block
    else:
        assert NOT_WORD_FOR_WORD in block
        assert "<dt>Ordagrant</dt><dd>" in block and "<dt>Testbart</dt><dd>" in block


def test_our_verdict_shows_that_no_person_has_reviewed_it(site):
    block = verdicts_block(page(site, ANDERS))
    assert "<dt>Granskning</dt><dd>utkast av Claude" in block
    assert "ännu inte granskat av en person" in block


# --- FR-TST-11: two external verdicts and ours ---------------------------------------------

def test_saying_with_several_external_verdicts_lists_ours_first_with_attribution_and_dates(site, real_graph):
    block = verdicts_block(page(site, RED_SKY))
    first_external = block.index("– källa: ")
    assert block.index("Vår bedömning:") < first_external
    externals = block.count("– källa: ")
    v = vocab(real_graph.base)
    expected = len(verdicts_of(real_graph.data, iri(real_graph, f"saying/{RED_SKY}"))) - 1
    assert externals == expected >= 2
    assert block.count("<dt>Bedömd av</dt>") == expected + 1
    assert block.count("<dt>Läst</dt>") >= expected
    assert block.count("<dt>Grund</dt>") == expected + 1  # basis on ours and on every external verdict
    assert block.count("Källans grund: ") == expected  # the source's own basis category (NFR-RIG-01)
    assert "Met Office" in block and "Humphreys" in block


# --- FR-TST-09: conditions shown with the verdict ------------------------------------------------

def test_red_sky_verdict_shows_its_conditions(site):
    block = verdicts_block(page(site, "the-sky-is-red-matt-16"))
    assert "<li>vid västliga vindar</li>" in block and "<li>på mellanbreddgrader</li>" in block
    assert "<dt>Vår syn</dt><dd>vi håller med</dd>" in block  # our verdict agrees with LoC


@pytest.mark.parametrize("saying", ["the-sky-is-red-matt-16", "himmelen-ar-rod-matt-16"])
def test_matt_16_our_verdict_shows_it_was_drafted_by_claude(site, saying):
    assert "<dt>Granskning</dt><dd>utkast av Claude (AI), ännu inte granskat av en person" in verdicts_block(page(site, saying))


def test_agreement_counts_only_our_verdict_on_the_same_saying(small_graph):
    from vaderlore import site as site_module
    loaded = load(small_graph, small_graph / "shapes")
    v = vocab(loaded.base)
    loc = iri(loaded, "verdict/the-sky-is-red-matt-16-loc")
    loaded.data.remove((iri(loaded, "verdict/the-sky-is-red-matt-16-vaderlore"), v.agreesWith, loc))
    loaded.data.add((iri(loaded, "verdict/himmelen-ar-rod-matt-16-vaderlore"), v.agreesWith, loc))
    s = site_module.Site(loaded, site_module.Config(loaded.base, "x@example.org"))
    assert s.agreement(loc) == ""  # our verdict on another saying does not count


def test_variant_page_links_to_the_assessed_variant(site):
    content = page(site, "himmelen-ar-rod-matt-16")
    assert 'class="assessed-variant">En variant av det här ordspråket har bedömts: <a href="/saying/the-sky-is-red-matt-16">' in content


def test_saying_with_an_assessed_motif_variant_links_to_it(site, small_graph):
    """Each finding sits on its best-matching saying only; the other sayings of its motif
    say that a variant has been assessed and link to it (owner's decision, 2026-12-25)."""
    loaded = load(small_graph)
    v = vocab(loaded.base)
    anders = iri(loaded, f"saying/{ANDERS}")
    others = sorted({s for m in loaded.data.objects(anders, v.hasMotif)
                     for s in loaded.data.subjects(v.hasMotif, m)} - {anders}, key=str)
    assert others  # the small graph holds Anders's motif
    for other in others:
        content = page(site, str(other).rsplit("/", 1)[-1])
        assert f'<a href="/saying/{ANDERS}">' in content.split('class="assessed-variant"')[1].split("</p>")[0]


@pytest.mark.parametrize("kind, counts", [(None, True), ("prediction", True), ("image", False), ("advice", False)])
def test_a_verdict_does_not_carry_over_a_shared_image_or_advice(small_graph, kind, counts):
    """Story 3.6: sayings that share only an image or advice may predict different things."""
    from vaderlore import site as site_module
    loaded = load(small_graph, small_graph / "shapes")
    v = vocab(loaded.base)
    motif, other = iri(loaded, "motif/test"), iri(loaded, f"saying/{SJUSOVARE}")
    for saying in (iri(loaded, f"saying/{RED_SKY}"), other):
        loaded.data.add((saying, v.hasMotif, motif))
    if kind:
        loaded.data.add((motif, v.hasMotifKind, iri(loaded, f"motif-kind/{kind}")))
    s = site_module.Site(loaded, site_module.Config(loaded.base, "x@example.org"))
    assert (f"/saying/{RED_SKY}" in s.assessed_variants(other)) is counts


# --- FR-TST-01 / FR-TST-04 on the real graph ---------------------------------------------------

MAPPED = iv.DEFAULT_INPUT


def mapped_records() -> list[dict]:
    return [json.loads(line) for line in MAPPED.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_every_used_verdict_table_row_is_an_external_verdict_with_its_fields(real_graph):
    g, v = real_graph.data, vocab(real_graph.base)
    used = [r for r in mapped_records() if r["kind"] == "external" and r["status"] == "ok"]
    assert len(used) >= 135  # story 4.1's; rows a person confirms on the review page add to them
    for r in used:
        verdict = iri(real_graph, f"verdict/{r['saying']}-{r['key'].lower()}")
        assert (iri(real_graph, f"saying/{r['saying']}"), v.hasTruthVerdict, verdict) in g, r["key"]
        for pred in (v.verdictSource, v.hasTier, v.accessedOn, v.citesData, v.tierConfirmedBy, v.hasTruthComment):
            assert g.value(verdict, pred) is not None, (r["key"], pred)
        assert g.value(verdict, v.citesData).toPython() is r["cites_data"]
        assert g.value(verdict, v.hasVerdictValue) == iri(real_graph, f"verdict-value/{r['value']}")
        assert (g.value(verdict, v.verdictSource), None, None) in g  # the source is in the graph


def test_every_verdict_has_exactly_one_scale_value(real_graph):
    g, v = real_graph.data, vocab(real_graph.base)
    scale = {iri(real_graph, f"verdict-value/{x}") for x in iv.VALUES}
    verdicts = set(g.subjects(RDF.type, v.Verdict))
    records = iv.apply_own_tests(mapped_records(), iv.read_own_tests(iv.DEFAULT_INPUT))
    externals = [r for r in records if r["kind"] == "external" and r["status"] == "ok"]
    ours = [r for r in records if r["kind"] == "ours" and r.get("status") not in iv.HELD_BACK]
    historical = [r for r in ours if r.get("history")]  # January sayings have two of ours (story 4.7)
    assert len(verdicts) == len(externals) + len(ours) + len(historical) + 3  # and the three hand-written ones
    for verdict in verdicts:
        values = list(g.objects(verdict, v.hasVerdictValue))
        assert len(values) == 1 and values[0] in scale


def test_every_external_verdict_links_its_source_page(real_graph):
    g, v = real_graph.data, vocab(real_graph.base)
    from rdflib.namespace import DCTERMS
    for verdict, source in g.subject_objects(v.verdictSource):
        url = g.value(source, DCTERMS.source)
        assert url is not None and str(url).startswith(("https://", "http://")), verdict


def test_every_ours_record_rests_on_its_external_verdicts_with_agreement(real_graph):
    g, v = real_graph.data, vocab(real_graph.base)
    agreement = {"agrees": v.agreesWith, "partly": v.partlyAgreesWith, "disagrees": v.disagreesWith}
    # An own test replaces our earlier verdict, and with it any person's review of that one.
    records = iv.apply_own_tests(mapped_records(), iv.read_own_tests(iv.DEFAULT_INPUT))
    externals = {r["key"]: r for r in records if r["kind"] == "external"}
    # "proposed" rows wait for a person on the review page and are not in the graph (story 4.6).
    for r in (r for r in records if r["kind"] == "ours" and r.get("status") not in iv.HELD_BACK):
        ours = iri(real_graph, f"verdict/{r['saying']}-vaderlore")
        assert g.value(ours, v.uncertainty) is not None
        assert (ours, PROV.wasAttributedTo, iri(real_graph, "agent/claude")) in g
        reviewer = iri(real_graph, f"agent/{r['reviewed_by']}") if r.get("reviewed_by") else None
        assert g.value(ours, v.reviewedBy) == reviewer
        for key in r["rests_on"]:
            ext = iri(real_graph, f"verdict/{r['saying']}-{key.lower()}")
            assert (ours, PROV.wasDerivedFrom, ext) in g
            if externals[key]["agreement"] is None:  # we could not decide: no link either way
                assert not any((ours, p, ext) in g for p in agreement.values())
            else:
                assert (ours, agreement[externals[key]["agreement"]], ext) in g


# --- The importer ------------------------------------------------------------------------------

def mini_graph(tmp_path: Path) -> Path:
    graph_dir = tmp_path / "graph"
    (graph_dir / "sayings" / "sv").mkdir(parents=True)
    (graph_dir / "sayings" / "sv" / "x-saying.ttl").write_text("", encoding="utf-8")
    return graph_dir


def mini_records(saying: str = "x-saying", work: str = "SV3") -> list[dict]:
    return [
        {"kind": "external", "key": f"C45-{work}", "row": "C45", "work": work, "saying": saying, "status": "ok",
         "value": "stammer", "conditions": [], "basis": "assertion", "cites_data": False,
         "finding": "SVT menar att det stämmer.", "agreement": "agrees", "article": None},
        {"kind": "external", "key": "A11-G7", "row": "A11", "work": "G7", "saying": None, "status": "excluded"},
        {"kind": "ours", "saying": saying, "value": "stammer", "conditions": ["på sommaren"],
         "literal_claim": "Efter regn kommer sol.", "testable_claim": "Efter regn följer sol.",
         "uncertainty": "Osäkert.", "comment": "Vi håller med.", "rests_on": [f"C45-{work}"]},
    ]


def write_jsonl(path: Path, records: list[dict]) -> Path:
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    return path


def run_importer(tmp_path: Path, records: list[dict]) -> int:
    graph_dir = tmp_path / "graph" if (tmp_path / "graph").is_dir() else mini_graph(tmp_path)
    jsonl = write_jsonl(tmp_path / "mapped.jsonl", records)
    stories = write_jsonl(tmp_path / "stories.jsonl", [])  # story 4.5 entries: none here
    return iv.main(["--input", str(jsonl), "--graph", str(graph_dir), "--stories", str(stories)])


def test_importer_writes_verdicts_and_sources_deterministically(tmp_path):
    assert run_importer(tmp_path, mini_records()) == 0
    verdict_file = tmp_path / "graph" / "verdicts" / "x-saying.ttl"
    source_file = tmp_path / "graph" / "sources" / "sv3.ttl"
    first = verdict_file.read_bytes(), source_file.read_bytes()
    text = first[0].decode("utf-8")
    assert "verdict:x-saying-vaderlore" in text and "verdict:x-saying-c45-sv3" in text
    assert ":tierConfirmedBy agent:susanne" in text and ":tierProposedBy agent:claude" in text
    assert "prov:wasAttributedTo agent:vaderlore ,\n        agent:claude" in text
    assert ":agreesWith verdict:x-saying-c45-sv3" in text
    assert "A11" not in text  # excluded rows are not written
    assert run_importer(tmp_path, mini_records()) == 0
    assert (verdict_file.read_bytes(), source_file.read_bytes()) == first


def test_importer_stops_on_an_unknown_saying_id(tmp_path, capsys):
    assert run_importer(tmp_path, mini_records(saying="no-such-saying")) == 1
    assert "unknown saying ID" in capsys.readouterr().out
    assert not (tmp_path / "graph" / "verdicts").exists()


def test_importer_stops_on_an_unknown_survey_id(tmp_path, capsys):
    assert run_importer(tmp_path, mini_records(work="X99")) == 1
    assert "unknown survey id" in capsys.readouterr().out


def test_importer_stops_on_a_tier_no_person_confirmed(tmp_path, capsys):
    survey = iv.read_survey(iv.DEFAULT_SURVEY)
    survey["SV3"] = iv.SurveyRow("SV3", survey["SV3"].url, "t3", "News.", "")
    with pytest.raises(iv.ImportError_, match="no person confirmed"):
        iv.build(mini_records(), survey, {"x-saying"}, "2026-12-23")


def test_importer_removes_its_stale_files_and_keeps_others(tmp_path):
    assert run_importer(tmp_path, mini_records()) == 0
    hand = tmp_path / "graph" / "sources" / "hand-written.ttl"
    hand.write_text("# hand-written\n", encoding="utf-8")
    records = [r for r in mini_records() if r["kind"] != "ours"]
    records[0] = dict(records[0], status="no-saying", saying=None)
    assert run_importer(tmp_path, records) == 0
    assert not (tmp_path / "graph" / "verdicts" / "x-saying.ttl").exists()
    assert not (tmp_path / "graph" / "sources" / "sv3.ttl").exists()
    assert hand.exists()


def test_importer_output_matches_the_graph(tmp_path):
    """The verdict and source files in graph/ are what the importer writes now."""
    records = iv.apply_own_tests(iv.read_records(iv.DEFAULT_INPUT), iv.read_own_tests(iv.DEFAULT_INPUT))
    plan = iv.build(records, iv.read_survey(iv.DEFAULT_SURVEY),
                    iv.known_sayings(GRAPH_DIR), iv.read_accessed(iv.DEFAULT_VERDICT_TABLE))
    plan.files.update(iv.build_stories(iv.read_records(iv.DEFAULT_STORIES), records, GRAPH_DIR))
    assert {f for f in plan.files if f.startswith("stories/")} == {f"stories/{p.name}" for p in (GRAPH_DIR / "stories").glob("*.ttl")}
    for rel, content in plan.files.items():
        assert (GRAPH_DIR / rel).read_text(encoding="utf-8") == content.rstrip("\n") + "\n", rel
    sayings = {r["saying"] for r in records
               if r.get("status") not in iv.HELD_BACK and (r["kind"] == "ours" or r["status"] == "ok")}
    assert len([f for f in plan.files if f.startswith("verdicts/")]) == len(sayings)


@pytest.mark.parametrize("through_child", [True, False])
def test_a_verdict_does_not_carry_over_a_parent_motif(small_graph, through_child):
    """Story 3.8: a family shares an idea, not a claim, so a verdict stays in its own motif,
    also in a parent with no child motifs (20 shipped parents hold only lone sayings)."""
    from vaderlore import site as site_module
    loaded = load(small_graph, small_graph / "shapes")
    v = vocab(loaded.base)
    parent, other = iri(loaded, "motif/fam-test"), iri(loaded, f"saying/{SJUSOVARE}")
    loaded.data.add((parent, v.hasMotifKind, iri(loaded, "motif-kind/prediction")))
    for n, saying in enumerate((iri(loaded, f"saying/{RED_SKY}"), other)):
        if through_child:
            child = iri(loaded, f"motif/test-{n}")
            loaded.data.add((child, v.hasMotifKind, iri(loaded, "motif-kind/prediction")))
            loaded.data.add((child, v.broaderMotif, parent))
            loaded.data.add((saying, v.hasMotif, child))
        else:
            loaded.data.add((saying, v.hasMotif, parent))
    s = site_module.Site(loaded, site_module.Config(loaded.base, "x@example.org"))
    assert f"/saying/{RED_SKY}" not in s.assessed_variants(other)
