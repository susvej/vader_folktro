"""Tests for the static site builder (story 2.5): one per I/O matrix row, plus
determinism and the output-directory guard. The real graph is built once; the fixture
graphs are validated with the real shapes in graph/shapes/."""

import re
import shutil
from pathlib import Path

import pytest
from rdflib import RDF, Literal
from rdflib.namespace import DCTERMS

from vaderlore.graph import GRAPH_DIR, configured_base, load, vocab
from vaderlore import site as site_module
from vaderlore.site import MARKER, SITE_NAME, event_date, main, render

SMHI_KURIOSA = "https://www.smhi.se/kunskapsbanken/meteorologi/kuriosa-om-vader"

FIXTURES = Path(__file__).parent / "fixtures"
SHAPES = GRAPH_DIR / "shapes"
EMAIL = "susanne+vader@vejdemo.se"
BASE = "https://vader.vejdemo.se/"


def build(out: Path, graph_dir: Path = GRAPH_DIR, shapes: Path = SHAPES) -> int:
    return main([str(graph_dir), "--shapes", str(shapes), "--out", str(out)])


@pytest.fixture(scope="module")
def site(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("site") / "site"
    assert build(out) == 0
    return out


def html_pages(root: Path) -> list[Path]:
    return sorted(root.rglob("*.html"))


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_configured_base_is_the_live_domain():
    assert configured_base() == BASE


# --- FR-WEB-03: a page per saying and per event at the path of its IRI ------------------

def test_saying_page_at_the_path_of_its_iri(site):
    page = site / "saying" / "himmelen-ar-rod-matt-16" / "index.html"
    assert page.is_file()
    content = read(page)
    assert f'<link rel="canonical" href="{BASE}saying/himmelen-ar-rod-matt-16">' in content
    assert "Det bliver klart väder, ty himmelen är röd." in content
    assert "Stämmer delvis" in content and "vid västliga vindar" in content
    # its variant is linked by the IRI path
    assert 'href="/saying/the-sky-is-red-matt-16"' in content


def test_event_page_at_the_path_of_its_iri(site):
    page = site / "event" / "1658-crossing-of-the-belts" / "index.html"
    assert page.is_file()
    content = read(page)
    assert f'href="{BASE}event/1658-crossing-of-the-belts"' in content
    assert "Tåget över Bälten" in content
    assert "9 februari 1658" in content and "30 januari 1658 (g.s.)" in content
    assert "Julianska kalendern" in content
    assert "Lilla istiden" in content and "Osäkerhet" in content


def test_every_saying_and_event_has_a_page(site):
    loaded = load()
    vb = vocab(loaded.base)
    nodes = set(loaded.data.subjects(RDF.type, vb.Saying)) | set(loaded.data.subjects(RDF.type, vb.WeatherRelatedEvent))
    for node in nodes:
        assert (site / str(node)[len(BASE):] / "index.html").is_file(), node


# --- NFR-LIC-01: credit shown ----------------------------------------------------------

def test_saying_page_shows_its_source_and_licence_linked(site):
    content = read(site / "saying" / "himmelen-ar-rod-matt-16" / "index.html")
    assert '<a href="https://sv.wikisource.org/wiki/Bibeln_1917/Matteusevangeliet"' in content
    assert "Bibeln eller Den heliga skrift" in content
    assert '<a href="https://creativecommons.org/publicdomain/mark/1.0/" rel="noreferrer">Fri från upphovsrätt' in content


def test_event_page_shows_every_source_with_its_licence(site):
    content = read(site / "event" / "1658-crossing-of-the-belts" / "index.html")
    for url in (
        "https://www.tidskriftenvatten.se/wp-content/uploads/2017/09/19-24-Vatten-1-2-17_opt.pdf",
        "https://lex.dk/Erik_Dahlbergh",
        "https://videnskab.dk/kultur-samfund/kan-svensken-komme-over-isen-igen/",
        "https://en.wikipedia.org/wiki/March_Across_the_Belts",
    ):
        assert f'href="{url}"' in content
    assert 'href="http://rightsstatements.org/vocab/CNE/1.0/"' in content
    assert 'href="http://rightsstatements.org/vocab/InC/1.0/"' in content
    assert ">CC BY-SA 4.0</a>" in content


def test_every_source_block_has_a_licence(site):
    """Each rendered source (a <cite>) is followed by its licence row (INV-2)."""
    for page in html_pages(site):
        content = read(page)
        blocks = content.split("<cite>")[1:]
        for block in blocks:
            assert "<dt>Licens</dt><dd><a " in block, page


def with_schemes(tmp_path: Path, fixture: str) -> Path:
    """A copy of a fixture graph together with the real SKOS schemes, whose Swedish
    labels the pages show."""
    graph_dir = tmp_path / "graph"
    shutil.copytree(FIXTURES / fixture, graph_dir)
    shutil.copytree(GRAPH_DIR / "schemes", graph_dir / "schemes")
    return graph_dir


def test_external_verdict_shows_its_source_tier_and_licence(tmp_path):
    loaded = load(with_schemes(tmp_path, "valid"), SHAPES)
    files = render(loaded, EMAIL)
    content = files["saying/red-en/index.html"].decode("utf-8")
    assert "Fixture source" in content
    assert "T2 – Ett bibliotek." in content
    assert "Hänvisar till data</dt><dd>nej" in content
    assert "Titta på himlen varje kväll." in content  # the test method
    sv = files["saying/red-sv/index.html"].decode("utf-8")
    assert "Kan ej avgöras" in sv
    assert "Lilla istiden" in sv  # the saying's own climate context
    assert 'href="/event/frost-1658"' in sv  # shares the topic "frost"
    event = files["event/frost-1658/index.html"].decode("utf-8")
    assert "vintern 1657–1658" in event


# --- FR-WEB-08: Om sajten / Källor lists every source ------------------------------------

def test_about_page_lists_a_new_source_with_its_licence(tmp_path):
    graph_dir = with_schemes(tmp_path, "valid")
    (graph_dir / "new-source.ttl").write_text(
        """@prefix :     <https://example.org/vaderlore/> .
@prefix dct:  <http://purl.org/dc/terms/> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix source: <https://example.org/vaderlore/source/> .
@prefix agent:  <https://example.org/vaderlore/agent/> .
source:new a :Source ;
    :hasTitle "En alldeles ny källa"@sv ;
    dct:source <https://example.org/new> ;
    prov:wasAttributedTo agent:new ;
    dct:license <https://creativecommons.org/licenses/by/4.0/> .
agent:new a prov:Agent ; rdfs:label "Ny upphovsperson"@sv .
""",
        encoding="utf-8",
    )
    out = tmp_path / "site"
    assert build(out, graph_dir) == 0
    about = read(out / "om-sajten" / "index.html")
    block = about.split("En alldeles ny källa", 1)[1].split("</li>", 1)[0]
    assert 'href="https://creativecommons.org/licenses/by/4.0/"' in block
    assert ">CC BY 4.0</a>" in block
    assert "Fixture source" in about


def test_about_page_lists_every_real_source_and_smhi(site):
    about = read(site / "om-sajten" / "index.html")
    loaded = load()
    vb = vocab(loaded.base)
    sources = set(loaded.data.subjects(RDF.type, vb.Source))
    for source in sources:
        for url in loaded.data.objects(source, DCTERMS.source):
            assert f'href="{str(url)}"' in about, source
    assert f'href="{SMHI_KURIOSA}"' in about
    precedent = about.split("<h2>Förebild</h2>", 1)[1].split("</section>", 1)[0]
    assert f'href="{SMHI_KURIOSA}"' in precedent and "Kuriosa om väder" in precedent
    assert 'href="http://rightsstatements.org/vocab/CNE/1.0/"' in precedent  # its licence, from the graph


# --- FR-WEB-09: corrections link on every page --------------------------------------------

def test_every_page_has_the_corrections_link(site):
    pages = html_pages(site)
    assert len(pages) >= 6
    for page in pages:
        assert f'href="mailto:{EMAIL}?subject=' in read(page), page


# --- NFR-PRIV-01: no scripts or third-party resources ------------------------------------

def test_no_scripts_or_third_party_resources(site):
    for page in html_pages(site):
        content = read(page)
        assert "<script" not in content.lower(), page
        assert re.search(r"\ssrc\s*=", content, re.I) is None, page
        assert "<iframe" not in content.lower() and "<img" not in content.lower(), page
        assert re.search(r"<[^>]*\son[a-z]+\s*=", content, re.I) is None, page  # no inline handlers (in tags; saying text may hold "Onsdags=")
        assert "style=" not in content, page
        for tag in re.findall(r"<link\b[^>]*>", content):
            href = re.search(r'href="([^"]*)"', tag).group(1)
            if 'rel="canonical"' in tag:
                assert href.startswith(BASE), tag
            else:
                assert href.startswith("/") and not href.startswith("//"), tag
    css = read(site / "site.css")
    assert "@import" not in css and "url(" not in css


# --- NFR-LANG-01: Swedish -----------------------------------------------------------------

def test_every_page_carries_its_security_policy(site):
    # GitHub Pages sends no custom headers, so the policy must be in each page.
    for page in html_pages(site):
        content = read(page)
        assert '<meta http-equiv="Content-Security-Policy"' in content, page
        assert "default-src 'none'" in content, page
        assert '<meta name="referrer" content="no-referrer">' in content, page


def test_every_page_is_swedish(site):
    for page in html_pages(site):
        content = read(page)
        assert content.startswith('<!DOCTYPE html>\n<html lang="sv">'), page
        assert "Om sajten / Källor" in content and "Skicka en rättelse" in content, page


def test_content_in_another_language_is_tagged(site):
    content = read(site / "saying" / "the-sky-is-red-matt-16" / "index.html")
    assert '<h1><span lang="en">It will be fair weather' in content
    assert "<dt>Språk</dt><dd>engelska</dd>" in content
    assert "<dt>Svensk översättning</dt>" in content


# --- NFR-DUR-01: rebuildable, byte for byte -----------------------------------------------

def tree(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def test_two_builds_are_byte_identical(tmp_path, site):
    # The second build reads a copy of the graph from another directory, as a fresh
    # clone would.
    graph_copy = tmp_path / "clone" / "graph"
    shutil.copytree(GRAPH_DIR, graph_copy)
    out = tmp_path / "second"
    assert build(out, graph_copy, graph_copy / "shapes") == 0
    assert tree(out) == tree(site)


def test_rebuild_replaces_an_earlier_build(tmp_path):
    out = tmp_path / "site"
    assert build(out) == 0
    stale = out / "saying" / "gone" / "index.html"
    stale.parent.mkdir(parents=True)
    stale.write_text("stale", encoding="utf-8")
    assert build(out) == 0
    assert not stale.exists()
    assert (out / MARKER).is_file()


def test_refuses_to_replace_a_directory_that_is_not_a_build(tmp_path, capsys):
    out = tmp_path / "mine"
    out.mkdir()
    keep = out / "keep.txt"
    keep.write_text("mine", encoding="utf-8")
    assert build(out) == 2
    assert keep.read_text(encoding="utf-8") == "mine"
    assert "refusing" in capsys.readouterr().out


# --- FR-KG-01: a graph that fails the check builds nothing --------------------------------

def test_bad_graph_exits_non_zero_and_writes_nothing(tmp_path, capsys):
    out = tmp_path / "site"
    assert build(out, FIXTURES / "attestation-no-locator") == 1
    assert not out.exists()
    assert list(tmp_path.iterdir()) == []
    printed = capsys.readouterr().out
    assert "FAIL attestation:red-en" in printed
    assert "no site was built" in printed


def test_bad_graph_leaves_an_earlier_build_untouched(tmp_path):
    out = tmp_path / "site"
    assert build(out) == 0
    before = tree(out)
    assert build(out, FIXTURES / "attestation-no-locator") == 1
    assert tree(out) == before


# --- dates ----------------------------------------------------------------------------------

@pytest.mark.parametrize("value, precision, expected", [
    ("1658-02-09", "day", "9 februari 1658"),
    ("1867-05", "month", "maj 1867"),
    ("1658-24", "season", "vintern 1657–1658"),
    ("1709-21", "season", "våren 1709"),
    ("1722", "year", "1722"),
    ("1867/1869", "years", "1867–1869"),
    ("175X", "decade", "1750-talet"),
])
def test_event_dates_in_swedish(value, precision, expected):
    assert event_date(value, precision) == expected


def test_swedish_name_uses_folktro_not_lore(site):
    """Builder's decision (2026-12-24): in Swedish, "folktro" replaces "lore". Checks the
    interface text only (site name, header, title suffix, fixed strings), not graph content."""
    assert SITE_NAME == "Väderfolktro & väderhistoria"
    loaded = load()
    s = site_module.Site(loaded, site_module.Config(loaded.base, EMAIL))
    shell = s.page("x", f"T – {SITE_NAME}", "")
    fixed = shell + s.home_page().split("<section>")[0] + s.not_found_page()
    assert "lore" not in fixed.lower().replace("vaderlore", "")
    for page in html_pages(site):
        content = read(page)
        assert f'<a class="site-name" href="/">Väderfolktro &amp; väderhistoria</a>' in content, page
        assert re.search(r"<title>.*Väderfolktro &amp; väderhistoria</title>", content), page


# --- story 6.2: the event text, and sayings on the same topic (FR-HIS-04) -----------------

def test_event_page_shows_its_text_first_and_the_saying_sharing_a_topic(tmp_path):
    graph_dir = with_schemes(tmp_path, "valid")
    (graph_dir / "text.ttl").write_text(
        """@prefix : <https://example.org/vaderlore/> .
@prefix event: <https://example.org/vaderlore/event/> .
event:frost-1658 :hasText "Vintern 1658 var kall & lång."@sv .
""",
        encoding="utf-8",
    )
    files = render(load(graph_dir, SHAPES), EMAIL)
    content = files["event/frost-1658/index.html"].decode("utf-8")
    story = content.index('<p class="story">Vintern 1658 var kall &amp; lång.</p>')
    assert content.index("<h1>") < story < content.index("<dl>")
    related = content.split("<h2>Ordspråk på samma ämne</h2>", 1)[1].split("</section>", 1)[0]
    assert 'href="/saying/red-sv"' in related
    assert "Inget ordspråk" not in content


def test_event_page_says_when_no_saying_shares_a_topic(tmp_path):
    loaded = load(with_schemes(tmp_path, "valid"), SHAPES)
    v = vocab(loaded.base)
    event = next(iter(loaded.data.subjects(RDF.type, v.WeatherRelatedEvent)))
    loaded.data.remove((event, v.hasTopic, None))
    loaded.data.add((event, v.hasTopic, Literal("fog", lang="en")))
    content = render(loaded, EMAIL)["event/frost-1658/index.html"].decode("utf-8")
    related = content.split("<h2>Ordspråk på samma ämne</h2>", 1)[1].split("</section>", 1)[0]
    assert "Inget ordspråk på samma ämne finns på sajten ännu." in related
    assert "<h2>Händelser på samma ämne</h2>" not in content


# --- Story 3.1: day name, date, observable flag, class and review marker on saying pages ----

KYNDELSMASS = "kyndelsmess-to-fruset-korn-och-ruttet-e38f36"
SJUSOVARE = "som-vadret-ar-sjusofvaredagen-blir-det-eb1b41"


def test_kyndelsmass_page_shows_day_name_date_attestation_flag_and_class(site):
    content = read(site / "saying" / KYNDELSMASS / "index.html")
    assert "<dt>Dag</dt><dd>Kyndelsmäss, 2 februari</dd>" in content
    assert "<dt>Observerbart</dt><dd>ja" in content
    assert "<dt>Testbarhet</dt><dd>Testbart på historiska data</dd>" in content
    # an attestation with its source and edition
    assert "<h2>Belägg</h2>" in content
    assert "Samling af bemärkelsedagar" in content and "Antiqvarisk tidskrift för Sverige 7:2" in content
    assert "<dt>Ställe</dt><dd>s. 36 (bild 142)</dd>" in content
    assert "ännu inte granskat av en person" in content


def test_sjusovare_page_shows_day_name_date_and_its_attestations(site):
    content = read(site / "saying" / SJUSOVARE / "index.html")
    assert "<dt>Dag</dt><dd>Sjusovaredagen, 27 juli</dd>" in content
    assert content.count("<blockquote>") >= 81  # 81 in story 3.1, 99 after story 3.4
    assert "visa sidan" in content  # the Hildebrandsson page image


def test_saying_pages_list_at_most_a_few_sayings_on_the_same_topic(site):
    content = read(site / "saying" / SJUSOVARE / "index.html")
    section = content.split("<h2>Samma ämne</h2>", 1)[1].split("</section>", 1)[0]
    assert section.count('href="/saying/') == site_module.RELATED_SAYINGS
    assert re.search(r"… och \d+ ordspråk till på samma ämne", section)


def test_fixed_day_shows_its_name_and_date(tmp_path):
    graph = tmp_path / "graph"
    shutil.copytree(FIXTURES / "valid", graph)
    with (graph / "data.ttl").open("a", encoding="utf-8") as f:
        f.write('\n<https://example.org/vaderlore/saying/red-sv> '
                '<https://example.org/vaderlore/calendarDay> "--07-05"^^<http://www.w3.org/2001/XMLSchema#gMonthDay> ; '
                '<https://example.org/vaderlore/dayName> "Melker"@sv .\n')
    out = tmp_path / "site"
    assert build(out, graph) == 0
    content = read(out / "saying" / "red-sv" / "index.html")
    assert "<dt>Dag</dt><dd>Melker, 5 juli</dd>" in content
    assert "<dt>Observerbart</dt><dd>ja, det kan prövas genom att titta ute</dd>" in content


def test_movable_feast_shows_its_day_name_alone(tmp_path):
    graph = tmp_path / "graph"
    shutil.copytree(FIXTURES / "valid", graph)
    with (graph / "data.ttl").open("a", encoding="utf-8") as f:
        f.write('\n<https://example.org/vaderlore/saying/red-sv> '
                '<https://example.org/vaderlore/dayName> "Påskdagen"@sv .\n')
    out = tmp_path / "site"
    assert build(out, graph) == 0
    assert "<dt>Dag</dt><dd>Påskdagen</dd>" in read(out / "saying" / "red-sv" / "index.html")
