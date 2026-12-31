"""Tests for the static site builder (story 2.5): one per I/O matrix row, plus
determinism and the output-directory guard. The fixture graphs are validated with the
real shapes in graph/shapes/.

Most tests read a site built from a *small real graph* (``small_graph``): every file of
the real graph except the imported sayings, plus a selection of real sayings that holds
what the tests look at (the Kyndelsmäss and Sjusovare pages, a Kyndelsmäss motif with its
English, German and French variants, enough sayings on Sjusovare's topic, the Matt. 16
pair). Building the whole real graph takes minutes since story 3.2; exactly one test
(``test_every_saying_and_event_has_a_page``) still builds it in full."""

import re
import shutil
from pathlib import Path
from urllib.parse import unquote

import pytest
from rdflib import RDF, Literal, URIRef
from rdflib.namespace import DCTERMS

from vaderlore.graph import GRAPH_DIR, configured_base, load, vocab
from vaderlore import site as site_module
from vaderlore.site import MARKER, SITE_NAME, event_date, main, render

SMHI_KURIOSA = "https://www.smhi.se/kunskapsbanken/meteorologi/kuriosa-om-vader"

FIXTURES = Path(__file__).parent / "fixtures"
SHAPES = GRAPH_DIR / "shapes"
EMAIL = "susanne+vader@vejdemo.se"
BASE = "https://vader.vejdemo.se/"


def build(out: Path, graph_dir: Path = GRAPH_DIR, shapes: Path | None = None) -> int:
    """Build ``graph_dir`` with its own shapes/ (a copy of the real graph) or the real shapes."""
    if shapes is None:
        shapes = graph_dir / "shapes" if (graph_dir / "shapes").is_dir() else SHAPES
    return main([str(graph_dir), "--shapes", str(shapes), "--out", str(out)])


from conftest import FLAX_GOOD, FLAX_POOR, KYNDELSMASS, KYNDELSMASS_WINTER, SJUSOVARE, WOLF  # noqa: E402  (the small graph holds them)


@pytest.fixture(scope="module")
def site(tmp_path_factory, small_graph) -> Path:
    out = tmp_path_factory.mktemp("site") / "site"
    assert build(out, small_graph) == 0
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


def test_every_saying_and_event_has_a_page(tmp_path, real_graph):
    """The one test that builds the site from the full real graph."""
    full = tmp_path / "site"
    assert build(full) == 0
    loaded = real_graph
    vb = vocab(loaded.base)
    nodes = set(loaded.data.subjects(RDF.type, vb.Saying)) | set(loaded.data.subjects(RDF.type, vb.WeatherRelatedEvent))
    assert len(nodes) > 12000  # 12,512 sayings after the owner's removals of 2026-12-26
    for node in nodes:
        assert (full / str(node)[len(BASE):] / "index.html").is_file(), node


def test_small_graph_holds_what_the_site_tests_need(small_graph):
    """The selection behind ``site``: every real source, the pages the tests read, and
    sayings in English, German and French sharing a motif with the Kyndelsmäss saying."""
    loaded = load(small_graph, small_graph / "shapes")
    vb = vocab(loaded.base)
    full_sources = {p.name for p in (GRAPH_DIR / "sources").glob("*.ttl")}
    assert {p.name for p in (small_graph / "sources").glob("*.ttl")} == full_sources
    sayings = {str(n).rsplit("/", 1)[1] for n in loaded.data.subjects(RDF.type, vb.Saying)}
    assert {KYNDELSMASS, SJUSOVARE, KYNDELSMASS_WINTER, "himmelen-ar-rod-matt-16", "the-sky-is-red-matt-16"} <= sayings
    assert {p.parent.name for p in (small_graph / "sayings").glob("*/*.ttl")} >= {"sv", "en", "de", "fr"}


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
    assert 'href="/event/frost-1658"' not in sv  # a shared topic alone lists no event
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
    about = read(out / "kallor" / "index.html")
    block = about.split("En alldeles ny källa", 1)[1].split("</li>", 1)[0]
    assert 'href="https://creativecommons.org/licenses/by/4.0/"' in block
    assert ">CC BY 4.0</a>" in block
    assert "Fixture source" in about


def test_about_page_lists_every_real_source_and_smhi(site, small_graph):
    about = read(site / "kallor" / "index.html")
    loaded = load(small_graph, small_graph / "shapes")  # holds every real source file (test_small_graph_holds_what_the_site_tests_need)
    vb = vocab(loaded.base)
    sources = set(loaded.data.subjects(RDF.type, vb.Source))
    for source in sources:
        for url in loaded.data.objects(source, DCTERMS.source):
            assert f'href="{str(url)}"' in about, source
    assert f'href="{SMHI_KURIOSA}"' in about
    precedent = read(site / "om-sajten" / "index.html").split("<h2>Förebild</h2>", 1)[1].split("</section>", 1)[0]
    assert f'href="{SMHI_KURIOSA}"' in precedent and "Kuriosa om väder" in precedent
    assert 'href="http://rightsstatements.org/vocab/CNE/1.0/"' in precedent  # its licence, from the graph


def test_about_page_lists_every_dataset_with_licence_and_credit(site, small_graph):
    about = read(site / "kallor" / "index.html")
    shown = about.split("<h2>Datasamlingar</h2>", 1)[1].split("</section>", 1)[0]
    loaded = load(small_graph, small_graph / "shapes")
    vb = vocab(loaded.base)
    datasets = set(loaded.data.subjects(RDF.type, URIRef("http://www.w3.org/ns/dcat#Dataset")))
    assert len(datasets) >= 6 and shown.count("<cite>") == len(datasets)
    for data in datasets:
        for licence in loaded.data.objects(data, DCTERMS.license):
            assert f'href="{licence}"' in shown, data
        for predicate in (vb.creditText, vb.processingNote):  # NFR-LIC-03
            for note in loaded.data.objects(data, predicate):
                if note.language == "sv":
                    assert site_module.e(note) in shown, data
    assert ">ODC-BY 1.0</a>" in shown


def test_a_licence_in_use_is_never_shown_as_a_bare_address(site):
    for page in html_pages(site):
        assert re.search(r'rel="noreferrer">https?://(creativecommons|rightsstatements|opendatacommons)',
                         read(page)) is None, page


# --- FR-WEB-09: corrections link on every page --------------------------------------------

def test_every_page_has_the_corrections_link(site):
    pages = html_pages(site)
    assert len(pages) >= 6
    for page in pages:
        assert f'href="mailto:{EMAIL}?subject=' in read(page), page


def test_every_saying_page_ends_with_the_ways_to_report_an_error(site):
    pages = [p for p in html_pages(site) if p.parent.parent.name == "saying"]
    assert pages
    for page in pages:
        end = read(page).split("<h2>Rapportera ett fel</h2>")[1].split("</main>")[0]
        found = re.search(r'href="mailto:([^?"]+)\?subject=[^"]*&amp;body=([^"]*)"', end)
        assert found and found[1] == EMAIL, page
        assert "Översättningen är fel" in unquote(found[2]), page
        assert re.search(r'href="https://mail\.google\.com/mail/\?view=cm[^"]*" target="_blank"', end), page
        assert '<pre class="report-text">' in end, page
        assert end.count("<section>") == 0, page  # nothing follows it


# --- NFR-PRIV-01: no scripts or third-party resources ------------------------------------

def test_no_scripts_or_third_party_resources(site):
    """The only scripts are the site's own: ``today.js`` (story 7.3) and ``weather.js``
    (story 7.6) on the start page, ``filter.js`` on "Alla ordspråk" and ``events.js`` on "Väderhistoria"."""
    scripts = {site / "index.html": ("today.js", "weather.js"), site / "alla" / "index.html": ("filter.js",),
               site / "historia" / "index.html": ("events.js",)}
    for page in html_pages(site):
        content = read(page)
        for script in scripts.get(page, ()):
            own = f'<script src="/{script}" defer></script>'
            assert content.count(own) == 1
            content = content.replace(own, "")
        assert "<script" not in content.lower(), page
        # the only image is the site's own logo
        content = re.sub(r'<img (?:class="(?:footer-)?logo" )?src="/logo\.png" alt="[^"]*" width="\d+" height="\d+"(?: loading="lazy")?>', "", content)
        if page == site / "om-sajten" / "index.html":  # and its own pictures (story 7.10)
            content = re.sub(r'<img src="/om/[a-z]+\.jpg" alt="[^"]*" loading="lazy">', "", content)
        if page.parent.parent == site / "saying":  # and its painting from "Om sajten"
            content = re.sub(r'<img src="/om/[a-z]+\.jpg" alt="[^"]*">', "", content)
        if page.parent.parent in (site / "event", site / "saying"):  # and its copy of a free picture (story 6.5)
            content = re.sub(r'<img src="/bild/[a-z0-9-]+\.(?:jpg|png)" alt="[^"]*">', "", content)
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
        # Only the start page may read anything, and only from this site (story 7.6).
        assert ("connect-src 'self'" in content) == (page == site / "index.html"), page


def test_every_page_is_swedish(site):
    for page in html_pages(site):
        content = read(page)
        assert content.startswith('<!DOCTYPE html>\n<html lang="sv">'), page
        assert '<nav><a href="/">Dagens ordspråk</a> <a href="/alla">Alla ordspråk</a> <a href="/historia">Väderhistoria</a> <a href="/om-sajten">Om sajten</a> <a href="/kallor">Källor</a></nav>' in content, page
        footer = content.split("<footer>", 1)[1]
        assert '<p><a href="/om-sajten">Om sajten</a>. <a href="/kallor">Källor</a>.</p>' in footer, page
        assert "Ingen inloggning" not in footer, page
        assert "Skicka en rättelse" in content, page


def test_content_in_another_language_is_tagged(site):
    content = read(site / "saying" / "the-sky-is-red-matt-16" / "index.html")
    assert '<h1><span lang="en">It will be fair weather' in content
    assert "<dt>Språk</dt><dd>engelska</dd>" in content
    assert "<dt>Svensk översättning</dt>" in content


# --- NFR-DUR-01: rebuildable, byte for byte -----------------------------------------------

def tree(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def test_two_builds_are_byte_identical(tmp_path, site, small_graph):
    # The second build reads a copy of the graph from another directory, as a fresh
    # clone would.
    graph_copy = tmp_path / "clone" / "graph"
    shutil.copytree(small_graph, graph_copy)
    out = tmp_path / "second"
    assert build(out, graph_copy, graph_copy / "shapes") == 0
    assert tree(out) == tree(site)


def test_rebuild_replaces_an_earlier_build(tmp_path, small_graph):
    out = tmp_path / "site"
    assert build(out, small_graph) == 0
    stale = out / "saying" / "gone" / "index.html"
    stale.parent.mkdir(parents=True)
    stale.write_text("stale", encoding="utf-8")
    assert build(out, small_graph) == 0
    assert not stale.exists()
    assert (out / MARKER).is_file()


def test_refuses_to_replace_a_directory_that_is_not_a_build(tmp_path, capsys, small_graph):
    out = tmp_path / "mine"
    out.mkdir()
    keep = out / "keep.txt"
    keep.write_text("mine", encoding="utf-8")
    assert build(out, small_graph) == 2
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


def test_bad_graph_leaves_an_earlier_build_untouched(tmp_path, small_graph):
    out = tmp_path / "site"
    assert build(out, small_graph) == 0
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
    ("-0479-09", "month", "september 480 f.Kr."),
    ("-0479", "year", "480 f.Kr."),
    ("-0479/-0477", "years", "480–478 f.Kr."),
    ("0009-09", "month", "september år 9"),
    ("0800/0950", "years", "800–950"),
])
def test_event_dates_in_swedish(value, precision, expected):
    assert event_date(value, precision) == expected


def test_swedish_name_uses_folktro_not_lore(site, small_graph):
    """Builder's decision (2026-12-24): in Swedish, "folktro" replaces "lore". Checks the
    interface text only (site name, header, title suffix, fixed strings), not graph content."""
    assert SITE_NAME == "Väderfolktro & väderhistoria"
    loaded = load(small_graph, small_graph / "shapes")
    s = site_module.Site(loaded, site_module.Config(loaded.base, EMAIL))
    shell = s.page("x", f"T – {SITE_NAME}", "")
    home = re.sub(r"<q>.*?</q>", "", s.home_page(), flags=re.S)  # Årstafrun's words are not ours
    fixed = shell + home.split("<article")[0] + s.all_page().split("<section>")[0] + s.not_found_page()
    assert "lore" not in fixed.lower().replace("vaderlore", "")
    for page in html_pages(site):
        content = read(page)
        assert re.search(r'<a class="site-name" href="/"><img [^>]*>Väderfolktro &amp; väderhistoria</a>', content), page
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

def test_kyndelsmass_page_shows_day_name_date_attestation_flag_and_class(site):
    content = read(site / "saying" / KYNDELSMASS / "index.html")
    assert "<dt>Dag</dt><dd>Kyndelsmäss, 2 februari</dd>" in content
    assert "<dt>Observerbart</dt><dd>ja" in content
    assert "<dt>Testbarhet</dt><dd>Testbart på historiska data</dd>" in content
    # an attestation with its source and edition
    assert "<h2>Källa</h2>" in content
    # every section waits behind its heading
    assert content.count("<h2>") == content.count('<details class="fold">\n<summary><h2>')
    assert '<details class="fold" open' not in content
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


# --- Story 3.2: translations, Candlemas variants and attestations in date order -------------

def test_kyndelsmass_page_lists_english_german_and_french_variants_with_swedish(site):
    """FR-CNT-04 acceptance and matrix row: a Kyndelsmäss page lists English, German and
    French Candlemas variants, each with its original (tagged) and its Swedish translation."""
    content = read(site / "saying" / KYNDELSMASS_WINTER / "index.html")
    assert "<dt>Dag</dt><dd>Kyndelsmäss, 2 februari</dd>" in content
    section = content.split("<h2>Varianter</h2>", 1)[1].split("</section>", 1)[0]
    assert '<p class="motif">Motiv: Kyndelsmäss: ' in section  # the shared motif's Swedish label
    items = section.split("<li>")[1:]
    for lang, name in (("en", "engelska"), ("de", "tyska"), ("fr", "franska")):
        item = next(i for i in items if f'<span lang="{lang}">' in i)
        assert f'<span class="meta">({name})</span>' in item
        assert '<span class="translation">' in item
    # and each variant's page lists this saying back (they share the motif)
    first = re.search(r'href="/(saying/[^"]+)"', items[0]).group(1)
    assert f'href="/saying/{KYNDELSMASS_WINTER}"' in read(site / first / "index.html")


def _variants_section(page):
    return read(page).split("<h2>Varianter</h2>", 1)[1].split("</section>", 1)[0]


def test_wolf_page_lists_both_its_motifs_with_their_kind(site):
    """FR-CNT-04 matrix row, several motifs (story 3.6)."""
    section = _variants_section(site / "saying" / WOLF / "index.html")
    for label, kind in (("klart och soligt väder ger dåligt år, mörkt väder ger gott år", "Förutsägelse"),
                        ("hellre vargen i fållan, eller hustrun på bår, än sol", "Bild")):
        assert f'<p class="motif">Motiv: Kyndelsmäss: {label} <span class="meta">({kind})</span></p>' in section


def test_pages_of_contradicting_motifs_link_to_each_others_sayings(site):
    """FR-CNT-04 matrix row, contradiction: asserted once, shown on both sides."""
    for saying, other, outcome in ((FLAX_GOOD, FLAX_POOR, "dåligt"), (FLAX_POOR, FLAX_GOOD, "gott")):
        section = _variants_section(site / "saying" / saying / "index.html")
        opposed = section.split('<p class="contradicts">', 1)[1].split("<p ", 1)[0]
        assert opposed.startswith(f"Andra sade tvärtom: Kyndelsmäss: solsken ger {outcome} lin ")
        assert f'href="/saying/{other}"' in opposed and f'href="/saying/{saying}"' not in opposed
    assert "Andra sade tvärtom" not in read(site / "saying" / WOLF / "index.html")


def test_german_page_shows_original_and_swedish_translation(site):
    """FR-CNT-03 matrix row on the real site: the German original, then the Swedish
    translation, marked as Claude's and not yet checked by a person."""
    pages = [p for p in (site / "saying").glob("*/index.html") if 'lang="de"' in read(p).split("<h1>", 1)[1][:200]]
    assert pages
    content = read(pages[0])
    assert re.search(r'<h1><span lang="de">.+</span></h1>\n<p class="translation">.+</p>', content)
    assert "<dt>Översättning</dt><dd>översatt till svenska av Claude" in content
    assert "ännu inte granskad av en person" in content


def test_attestations_are_listed_in_date_order(tmp_path):
    """FR-CNT-05 matrix row: a saying with three attestations lists them oldest first."""
    graph = tmp_path / "graph"
    shutil.copytree(FIXTURES / "valid", graph)
    ttl = []
    for name, year in (("b-1890", 1890), ("c-1650", 1650), ("a-1777", 1777)):
        ttl.append(f'''
<https://example.org/vaderlore/attestation/{name}> a <https://example.org/vaderlore/Attestation> ;
    <https://example.org/vaderlore/attests> <https://example.org/vaderlore/saying/red-sv> ;
    <https://example.org/vaderlore/hasSource> <https://example.org/vaderlore/source/s> ;
    <http://www.w3.org/ns/prov#wasDerivedFrom> <https://example.org/vaderlore/source/s> ;
    <https://example.org/vaderlore/locator> "s. {year}"@sv ;
    <https://example.org/vaderlore/attestedDate> "{year}"^^<http://www.w3.org/2001/XMLSchema#gYear> ;
    <https://example.org/vaderlore/originalText> "Belägg från {year}."@sv .
''')
    with (graph / "data.ttl").open("a", encoding="utf-8") as f:
        f.write("".join(ttl))
    out = tmp_path / "site"
    assert build(out, graph) == 0
    content = read(out / "saying" / "red-sv" / "index.html")
    section = content.split("<h2>Källa</h2>", 1)[1].split("</section>", 1)[0]
    years = [int(y) for y in re.findall(r"<dt>År</dt><dd>(\d{4})</dd>", section)]
    assert len(years) >= 3 and years == sorted(years)


# --- a failed final rename keeps the earlier build (Windows, plan change log) ---------------

def test_failed_rename_keeps_the_earlier_site_and_exits_non_zero(tmp_path, capsys, small_graph, monkeypatch):
    out = tmp_path / "site"
    assert build(out, small_graph) == 0
    before = tree(out)
    real_rename = Path.rename
    attempts = []

    def refuse_new_site(self, target):
        if Path(self).name.startswith(".site-") and "-old-" not in Path(self).name:
            attempts.append(self)
            raise PermissionError(13, "Access is denied", str(self))
        return real_rename(self, target)

    monkeypatch.setattr(Path, "rename", refuse_new_site)
    monkeypatch.setattr(site_module, "RENAME_DELAY", 0)
    assert build(out, small_graph) == 2
    assert len(attempts) == site_module.RENAME_ATTEMPTS  # retried briefly
    assert tree(out) == before  # the earlier build is back, unchanged
    assert [p.name for p in tmp_path.iterdir()] == ["site"]  # no temporary directory left behind
    printed = capsys.readouterr().out
    assert "FAIL could not rename the new site into place" in printed and "the earlier build was kept" in printed


def test_rename_succeeds_after_a_brief_permission_error(tmp_path, small_graph, monkeypatch):
    out = tmp_path / "site"
    real_rename = Path.rename
    refused = []

    def refuse_once(self, target):
        if Path(self).name.startswith(".site-") and not refused:
            refused.append(self)
            raise PermissionError(13, "Access is denied", str(self))
        return real_rename(self, target)

    monkeypatch.setattr(Path, "rename", refuse_once)
    monkeypatch.setattr(site_module, "RENAME_DELAY", 0)
    assert build(out, small_graph) == 0
    assert refused and (out / MARKER).is_file()


def test_a_saying_page_shows_its_parent_family(small_graph):
    """Story 3.8 matrix rows, rain in sunshine and child's page: the family is listed by motif,
    then the sayings linked to the parent directly, and the saying's own motif is not repeated."""
    from rdflib import URIRef
    loaded = load(small_graph, small_graph / "shapes")
    v = vocab(loaded.base)
    m = lambda local: URIRef(loaded.base + local)  # noqa: E731
    parent, own, sibling = m("motif/fam-test"), m("motif/test-own"), m("motif/test-sibling")
    lone, child_saying, sibling_saying = (m(f"saying/{x}") for x in (SJUSOVARE, WOLF, KYNDELSMASS))
    for motif, label in ((parent, "Regn i solsken: något ovanligt händer"), (own, "Eget motiv"), (sibling, "Syskonmotiv")):
        loaded.data.add((motif, RDF.type, v.Motif))
        loaded.data.add((motif, v.hasMotifKind, m("motif-kind/image")))
        loaded.data.add((motif, URIRef("http://www.w3.org/2000/01/rdf-schema#label"), Literal(label, lang="sv")))
    loaded.data.add((own, v.broaderMotif, parent))
    loaded.data.add((sibling, v.broaderMotif, parent))
    loaded.data.add((child_saying, v.hasMotif, own))
    loaded.data.add((sibling_saying, v.hasMotif, sibling))
    loaded.data.add((lone, v.hasMotif, parent))
    s = site_module.Site(loaded, site_module.Config(loaded.base, EMAIL))
    for saying, expect in ((lone, [sibling_saying, child_saying]), (child_saying, [sibling_saying, lone])):
        section = s.variants(saying)
        family = section.split('<p class="family">Samma idé: Regn i solsken: något ovanligt händer', 1)[1]
        for x in expect:
            assert f'href="/saying/{str(x).rsplit("/", 1)[-1]}"' in family
    child_family = s.variants(child_saying).split('<p class="family">', 1)[1]
    assert "Motiv: Syskonmotiv" in child_family and "Motiv: Eget motiv" not in child_family
    assert "Fler ordspråk med samma idé" in child_family


def test_a_parent_without_child_motifs_is_shown_as_a_family(small_graph):
    """Story 3.8: 20 shipped parents hold only lone sayings; their members see the family block."""
    from rdflib import URIRef
    loaded = load(small_graph, small_graph / "shapes")
    v = vocab(loaded.base)
    parent = URIRef(loaded.base + "motif/fam-only-lone")
    loaded.data.add((parent, RDF.type, v.Motif))
    loaded.data.add((parent, v.hasMotifKind, URIRef(loaded.base + "motif-kind/prediction")))
    loaded.data.add((parent, URIRef("http://www.w3.org/2000/01/rdf-schema#label"), Literal("Kroppen: krämpor bådar väderomslag", lang="sv")))
    a, b = (URIRef(loaded.base + f"saying/{x}") for x in (SJUSOVARE, WOLF))
    loaded.data.add((a, v.hasMotif, parent))
    loaded.data.add((b, v.hasMotif, parent))
    section = site_module.Site(loaded, site_module.Config(loaded.base, EMAIL)).variants(a)
    assert '<p class="family">Samma idé: Kroppen: krämpor bådar väderomslag' in section
    assert "Motiv: Kroppen" not in section and f'href="/saying/{WOLF}"' in section


# --- story 7.10: the new "Om sajten" ------------------------------------------------------

def test_about_page_is_dedicated_and_has_no_inline_style_or_script(site):
    content = read(site / "om-sajten" / "index.html")
    assert "Kerstin V</strong>, pensionerad meteorolog, av hennes dotter <strong>Susanne V" in content
    assert " style=" not in content and "<style" not in content and "<script" not in content
    assert '<body class="about-page">' in content
    assert 'href="https://www.smhi.se/"' in content


def test_about_page_pictures_are_the_sites_own_files(site):
    for name in re.findall(r'src="/(om/[^"]+)"', read(site / "om-sajten" / "index.html")):
        assert (site / name).is_file(), name
    assert {p.name for p in (site / "om").iterdir()} == {p.name for p in site_module.about.PICTURES.glob("*.jpg")}


def test_bird_saying_page_shows_its_painting(real_graph):
    site = site_module.Site(real_graph, site_module.Config(real_graph.base, EMAIL))
    picture, alt, slug, credit, _ = site_module.about.BIRDS[0]
    shown = site_module.about.saying_picture(site, URIRef(f"{real_graph.base}saying/{slug}"))
    assert f'<img src="/om/{picture}.jpg" alt="{alt}">' in shown
    assert credit in shown and "commons.wikimedia.org/wiki/File:" in shown
    assert site_module.about.saying_picture(site, URIRef(f"{real_graph.base}saying/{SJUSOVARE}")) == ""


def test_a_saying_shows_its_saint_plant_and_animal_pictures(real_graph):
    """At most one saint, one plant and one animal (tools/saying-pictures/apply.py)."""
    v = vocab(real_graph.base)
    site = site_module.Site(real_graph, site_module.Config(real_graph.base, EMAIL))
    pictured = [s for s in real_graph.data.subjects(RDF.type, v.Saying) if (s, v.hasPicture, None) in real_graph.data]
    assert pictured
    for saying in pictured:
        names = [str(p).rsplit("/", 1)[-1].split("-", 1)[0] for p in real_graph.data.objects(saying, v.hasPicture)]
        assert len(names) == len(set(names)) <= 3, saying
    shown = site.pictures(sorted(pictured)[0])
    assert '<img src="/bild/' in shown and '<span class="meta">Bild: ' in shown and "creativecommons.org" in shown


def test_about_page_bird_sayings_are_in_the_real_graph(real_graph):
    saying = vocab(real_graph.base).Saying
    for _, _, slug, _, _ in site_module.about.BIRDS:
        assert (URIRef(f"{real_graph.base}saying/{slug}"), RDF.type, saying) in real_graph.data, slug
