"""Tests for story 4.5: "spread everywhere, yet not true" (FR-CNT-08, INV-1).

One test per I/O matrix row. Importer rows use a tiny graph of made-up sayings; page rows
use the small real graph (conftest), which holds the Candlemas and spider stories."""

import json
from pathlib import Path

import pytest
from rdflib import URIRef

from conftest import GROUNDHOG, SJUSOVARE, SPIDERS
from vaderlore import import_verdicts as iv
from vaderlore import site as site_module
from vaderlore.check import check_graph, story_problems
from vaderlore.graph import load, vocab

NOIRE = "la-chandeleur-noire-l-hiver-a-fff99c"  # excluded from the Candlemas mark
BEAR = "sieht-der-bar-auf-lichtme-seinen-725bb5"  # marked, no verdict of its own
MOTIF_DJUR = "kyndelsmass-djur-tittar-ut"
MOTIF_KLART = "kyndelsmass-klart-ger-mer-vinter"
MOTIF_SPIDERS = "odat-nar-spindeln-vaver-flitigt-ute-blir-det-vackert-va"


# --- the importer --------------------------------------------------------------------------

def mini_graph(tmp_path: Path, langs: dict[str, str], links: dict[str, str]) -> Path:
    graph_dir = tmp_path / "graph"
    (graph_dir / "sayings" / "x").mkdir(parents=True)
    (graph_dir / "variants").mkdir()
    prefixes = ("@prefix : <https://example.org/vaderlore/> .\n"
                "@prefix saying: <https://example.org/vaderlore/saying/> .\n"
                "@prefix motif: <https://example.org/vaderlore/motif/> .\n")
    for sid, lang in langs.items():
        (graph_dir / "sayings" / "x" / f"{sid}.ttl").write_text(
            prefixes + f'saying:{sid} :hasText "text"@{lang} .\n', encoding="utf-8")
    (graph_dir / "variants" / "motifs.ttl").write_text(
        prefixes + "".join(f"saying:{s} :hasMotif motif:{m} .\n" for s, m in links.items()), encoding="utf-8")
    return graph_dir


LANGS = {"a": "sv", "b": "de", "c": "en-GB", "d": "fr"}
LINKS = {s: "m" for s in LANGS}


def records(**values) -> list[dict]:
    return [{"kind": "ours", "saying": s, "value": v} for s, v in ({"a": "stammer-inte"} | values).items()]


def entry(**changes) -> dict:
    return {"motif": "m", "tested_saying": "a", "include": ["a", "b", "c"], "exclude": ["d"],
            "anecdote": "En anekdot."} | changes


def test_a_widespread_untrue_motif_is_marked(tmp_path):
    files = iv.build_stories([entry()], records(), mini_graph(tmp_path, LANGS, LINKS))
    content = files["stories/m.ttl"]
    assert content.startswith(iv.STORY_HEADER)
    assert ":storyMember saying:a ,\n        saying:b ,\n        saying:c" in content
    assert ":testedSaying saying:a" in content and "saying:d" not in content


@pytest.mark.parametrize("bad, links, message", [
    (entry(include=["a", "b"], exclude=["c", "d"]), LINKS, "2 languages"),
    (entry(), LINKS | {"c": "other"}, "not members of the motif"),  # c is only across a parent motif
    (entry(motif="fam-m"), {s: "fam-m" for s in LANGS}, "parent motif"),
    (entry(exclude=[]), LINKS, "neither included nor excluded"),
    (entry(tested_saying="b"), LINKS, "not Stämmer inte"),
])
def test_a_bad_entry_stops_the_importer_naming_it(tmp_path, bad, links, message):
    with pytest.raises(iv.ImportError_, match=message) as error:
        iv.build_stories([bad], records(), mini_graph(tmp_path, LANGS, links))
    assert bad["motif"] in str(error.value)


@pytest.mark.parametrize("values", [{"a": "stammer"}, {"b": "stammer-delvis"}])
def test_another_verdict_of_ours_stops_the_importer(tmp_path, values):
    with pytest.raises(iv.ImportError_, match="Stämmer inte"):
        iv.build_stories([entry()], records(**values), mini_graph(tmp_path, LANGS, LINKS))


def run_real_records(tmp_path: Path, entries: list[dict]) -> int:
    """The importer on an empty tiny graph, with only the story entries given."""
    empty = tmp_path / "empty.jsonl"
    empty.write_text("", encoding="utf-8")
    stories = tmp_path / "stories.jsonl"
    stories.write_text("".join(json.dumps(x) + "\n" for x in entries), encoding="utf-8")
    return iv.main(["--input", str(empty), "--stories", str(stories), "--graph", str(tmp_path / "graph")])


def test_a_bad_entry_writes_no_files(tmp_path, capsys):
    mini_graph(tmp_path, LANGS, LINKS)
    assert run_real_records(tmp_path, [entry()]) == 1  # no verdict of ours on the tested saying
    assert "story on motif m" in capsys.readouterr().out
    assert not (tmp_path / "graph" / "stories").exists()
    assert not (tmp_path / "graph" / "verdicts").exists()


def test_a_removed_entry_loses_its_mark(tmp_path):
    graph_dir = mini_graph(tmp_path, LANGS, LINKS)
    files = iv.build_stories([entry()], records(), graph_dir)
    iv.write(iv.Plan(files, {}), graph_dir)
    assert (graph_dir / "stories" / "m.ttl").exists()
    assert run_real_records(tmp_path, []) == 0
    assert not (graph_dir / "stories" / "m.ttl").exists()


# --- the check -----------------------------------------------------------------------------

@pytest.fixture(scope="module")
def loaded(small_graph):
    return load(small_graph, small_graph / "shapes")


def node(loaded, local: str) -> URIRef:
    return URIRef(loaded.base + local)


def test_the_real_marks_hold(loaded):
    assert story_problems(loaded.data, loaded.base) == []


@pytest.mark.parametrize("change", ["motif", "value", "other verdict"])
def test_a_changed_motif_or_verdict_fails_the_check_naming_the_mark(small_graph, change):
    loaded = load(small_graph, small_graph / "shapes")
    v = vocab(loaded.base)
    verdict = node(loaded, f"verdict/{SPIDERS}-vaderlore")
    if change == "motif":
        loaded.data.remove((node(loaded, f"saying/{SPIDERS}"), v.hasMotif, node(loaded, f"motif/{MOTIF_SPIDERS}")))
    elif change == "value":
        loaded.data.set((verdict, v.hasVerdictValue, node(loaded, "verdict-value/stammer")))
    else:
        member = next(s for s in loaded.data.objects(node(loaded, f"story/{MOTIF_SPIDERS}"), v.storyMember)
                      if not str(s).endswith(SPIDERS))
        loaded.data.add((member, v.hasTruthVerdict, node(loaded, f"verdict/{GROUNDHOG}-vaderlore")))
        loaded.data.set((node(loaded, f"verdict/{GROUNDHOG}-vaderlore"), v.hasVerdictValue,
                         node(loaded, "verdict-value/stammer")))
    problems = [p for p in check_graph(loaded) if p.rule == "widespread-story"]
    assert any(MOTIF_SPIDERS in p.node for p in problems)


# --- the pages -----------------------------------------------------------------------------

@pytest.fixture(scope="module")
def site(loaded):
    return site_module.Site(loaded, site_module.Config(loaded.base, "x@example.org"))


def label_block(site, loaded, saying: str) -> str:
    return site.widespread(node(loaded, f"saying/{saying}"))


def test_a_marked_page_shows_label_anecdote_variants_basis_and_uncertainty(site, loaded):
    page = site.saying_page(node(loaded, f"saying/{SPIDERS}"))
    block = label_block(site, loaded, SPIDERS)
    assert site.fold_all(block) in page and site_module.WIDESPREAD_LABEL in block
    assert '<p class="anecdote">En flitig spindel' in block and "inte granskad av en person" in block
    assert "Fler ordspråk med märkningen (3)" in block
    assert "<dt>Osäkerhet</dt>" in block and "<dt>Vår analys</dt>" in block
    assert "Det är det här ordspråket vi har bedömt." in block


def test_one_label_names_both_motifs_that_share_a_tested_saying(site, loaded):
    block = label_block(site, loaded, BEAR)
    assert block.count("<h2>") == 1
    for motif in (MOTIF_DJUR, MOTIF_KLART):
        assert site.label(node(loaded, f"motif/{motif}")) in block
    assert block.count('<p class="anecdote">') == 2


def test_a_variant_says_which_saying_was_tested_and_links_it_and_its_sources(site, loaded):
    block = label_block(site, loaded, BEAR)
    assert f"vår bedömning av en annan variant: <a href=\"/saying/{GROUNDHOG}\">" in block
    assert node(loaded, f"saying/{BEAR}") in site.users_of(node(loaded, "source/e7"))
    assert site_module.NO_OWN_TEST in block
    assert block.split("Källor till bedömningen:")[1].count('<a href="https://') >= 1
    assert site_module.LOW_TRUST_ONLY not in block  # NOAA's verdicts are not low-trust


def test_low_trust_sources_are_called_that(site, loaded):
    assert site_module.LOW_TRUST_ONLY in label_block(site, loaded, SPIDERS)


def test_excluded_and_family_sayings_get_no_label(small_graph):
    loaded = load(small_graph, small_graph / "shapes")
    v = vocab(loaded.base)
    parent, other = node(loaded, "motif/fam-test"), node(loaded, f"saying/{SJUSOVARE}")
    loaded.data.add((node(loaded, f"motif/{MOTIF_SPIDERS}"), v.broaderMotif, parent))
    loaded.data.add((other, v.hasMotif, parent))
    s = site_module.Site(loaded, site_module.Config(loaded.base, "x@example.org"))
    assert s.widespread(other) == ""
    assert s.widespread(node(loaded, f"saying/{NOIRE}")) == ""
