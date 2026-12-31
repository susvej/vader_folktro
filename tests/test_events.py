"""Real-graph tests for story 6.2: the verified history seeds as short factual event
pages (FR-HIS-01..08, NFR-UX-01, INV-1..4)."""

import re
import shutil
import pytest
from rdflib import RDF, RDFS
from rdflib.namespace import DCTERMS

from vaderlore.check import FIRST_INSTRUMENTAL_YEAR, check_graph, event_year
from vaderlore.graph import GRAPH_DIR, load, vocab
from vaderlore import site
from vaderlore.site import main as site_main

# The confirmed or revised seeds of the signed-off seed sheet (FR-HIS-08), by event slug.
SEEDS = {
    "1658-crossing-of-the-belts", "1719-armfeldts-karoliner", "1867-1869-nodaren",
    "1944-d-dagen", "1809-overgangen-over-kvarken", "1709-stora-frostvintern",
    "1632-slaget-vid-lutzen", "1601-finland-efter-huaynaputina", "1695-1697-stora-svalten",
    "1872-backafloden", "2005-stormen-gudrun", "1998-snofallet-i-gavle",
    "1783-1785-laki-och-moduhardindin", "1771-1773-svalten-i-sverige",
    "1897-andrees-ballongfard", "1722-uppsalaserien-borjar", "1743-1748-nigardsbreen",
}
# Story 6.4: the candidate events the owner has approved (research/history-candidates/sheet.jsonl).
SEEDS |= {
    "480-fkr-slaget-vid-salamis",
    "0800-1000-torkan-i-mayariket",
    "1628-vasa-sjunker",
    "1644-1645-campanius-vader-i-nya-sverige",
    "1779-1780-harda-vintern-i-nordamerika",
    "1788-1789-frankrike-fore-revolutionen",
    "1987-stora-stormen",
    "2018-torkan-och-skogsbranderna",
    "0009-teutoburgerskogen",
    "1274-1281-tyfonerna-mot-mongolerna",
    "1529-belagringen-av-wien",
    "1588-spanska-armadan",
    "1620-mayflower",
    "1666-stora-branden-i-london",
    "1776-britterna-lamnar-boston",
    "1776-dimman-pa-long-island",
    "1776-overgangen-av-delawarefloden",
    "1780-den-stora-orkanen",
    "1781-stormbyn-vid-yorktown",
    "1800-gabriels-uppror",
    "1812-napoleons-atertag",
    "1814-ovadret-over-washington",
    "1815-waterloo",
    "1816-aret-utan-sommar",
    "1841-harrisons-installation",
    "1845-1852-svalten-pa-irland",
    "1858-den-stora-stanken",
    "1863-lermarschen",
    "1863-regnet-efter-gettysburg",
    "1871-stora-branden-i-chicago",
    "1900-orkanen-i-galveston",
    "1912-titanic",
    "1925-serumloppet-till-nome",
    "1927-mississippioversvamningen",
    "1930-1940-dust-bowl",
    "1937-hindenburg",
    "1940-dunkerque",
    "1941-framfor-moskva",
    "1944-ardenneroffensiven",
    "1945-kokura-och-nagasaki",
    "1948-smogen-i-donora",
    "1952-den-stora-smogen-i-london",
    "1953-nordsjofloden",
    "1974-tornadoutbrottet",
    "1980-operation-eagle-claw",
    "1982-air-florida-90",
    "1985-delta-191",
    "1986-challenger",
    "1995-varmeboljan-i-chicago",
    "2005-orkanen-katrina",
    "2007-tornadon-i-greensburg",
    "2008-oversvamningen-i-iowa",
    "1300-1500-angkors-nedgang",
    "1644-mingdynastins-fall",
    "1769-1770-hungersnoden-i-bengalen",
    "1876-1878-den-stora-torksvalten",
    "1899-cyklonen-mahina",
    "1895-1902-federationstorkan",
    "1931-oversvamningarna-i-kina",
    "1938-gula-flodens-fordamning",
    "1939-svarta-fredagen",
    "1970-bholacyklonen",
    "1974-cyklonen-tracy",
    "2009-svarta-lordagen",
    "2019-2020-den-svarta-sommaren",
    "2026-flodvagen-i-nepal-och-tibet",
    "1872-zanzibarcyklonen",
}
MAX_WORDS = 110  # NFR-UX-01: about 100 words; the test fails above 110
# Words that name a climate period in a text; a text may use them only when the event
# carries a climate context with a cited source (FR-HIS-03). The Swedish labels of every
# :ClimatePeriod in the graph are added in climate_words().
CLIMATE_WORDS = [r"lilla\s+istid", r"maunder\W*s?\W*minimum"]


def climate_words(loaded) -> re.Pattern:
    v = vocab(loaded.base)
    labels = [re.escape(str(l)) for p in loaded.data.subjects(RDF.type, v.ClimatePeriod)
              for l in loaded.data.objects(p, RDFS.label) if getattr(l, "language", None) == "sv"]
    return re.compile("|".join(CLIMATE_WORDS + labels), re.I)


@pytest.fixture(scope="module")
def loaded(real_graph):
    return real_graph


@pytest.fixture(scope="module")
def event_site(tmp_path_factory, small_graph):
    """The site built once from the small graph, which holds every event of the real graph."""
    out = tmp_path_factory.mktemp("events") / "site"
    assert site_main([str(small_graph), "--shapes", str(small_graph / "shapes"), "--out", str(out)]) == 0
    return out


def events(loaded):
    v = vocab(loaded.base)
    return {str(e)[len(loaded.base) + len("event/"):]: e for e in loaded.data.subjects(RDF.type, v.WeatherRelatedEvent)}


def test_one_event_per_seed_and_the_graph_passes(loaded, small_graph):
    assert set(events(loaded)) == SEEDS
    # The full real graph is checked by test_check.test_real_graph_passes; the small graph
    # holds every event file, so this checks the events against the shapes.
    small = load(small_graph, small_graph / "shapes")
    assert set(events(small)) == SEEDS
    assert check_graph(small) == []


def test_every_event_has_one_swedish_text_of_at_most_110_words(loaded):
    v = vocab(loaded.base)
    for slug, event in sorted(events(loaded).items()):
        texts = list(loaded.data.objects(event, v.hasText))
        assert len(texts) == 1 and texts[0].language == "sv", slug
        words = len(str(texts[0]).split())
        assert words <= MAX_WORDS, f"{slug}: {words} words"


def test_every_event_has_evidence_and_licensed_sources(loaded):
    v = vocab(loaded.base)
    for slug, event in sorted(events(loaded).items()):
        assert list(loaded.data.objects(event, v.hasEvidenceType)), slug
        sources = list(loaded.data.objects(event, DCTERMS.source))
        assert sources, slug
        for source in sources:
            assert loaded.data.value(source, DCTERMS.license) is not None, (slug, source)  # INV-2


def test_nothing_before_1722_is_instrumental(loaded):
    v = vocab(loaded.base)
    for slug, event in sorted(events(loaded).items()):
        year = event_year(str(loaded.data.value(event, v.hasDate)))
        kinds = {str(x).rsplit("/", 1)[-1] for x in loaded.data.objects(event, v.hasEvidenceType)}
        if year < FIRST_INSTRUMENTAL_YEAR:
            assert "instrumental" not in kinds, slug


def test_climate_period_named_in_a_text_only_with_a_cited_context(loaded):
    v = vocab(loaded.base)
    words = climate_words(loaded)
    for slug, event in sorted(events(loaded).items()):
        text = str(loaded.data.value(event, v.hasText))
        if words.search(text):
            contexts = list(loaded.data.objects(event, v.hasClimateContext))
            assert contexts, slug
            assert all(list(loaded.data.objects(c, v.citedSource)) for c in contexts), slug


def test_ranges_are_used_where_the_seed_sheet_says_years(loaded):
    v = vocab(loaded.base)
    by_slug = events(loaded)
    for slug in ("1867-1869-nodaren", "1695-1697-stora-svalten", "1771-1773-svalten-i-sverige",
                 "1783-1785-laki-och-moduhardindin", "1743-1748-nigardsbreen"):
        event = by_slug[slug]
        assert str(loaded.data.value(event, v.hasDatePrecision)).endswith("/years"), slug
        assert "/" in str(loaded.data.value(event, v.hasDate)), slug


# --- The verify case: the 1658 Belts page -------------------------------------------------

def test_verify_case_1658_belts_page(event_site):
    out = event_site
    page = (out / "event" / "1658-crossing-of-the-belts" / "index.html").read_text(encoding="utf-8")
    story = re.search(r'<p class="story">(.*?)</p>', page, re.S).group(1)
    assert len(story.split()) < 100
    assert "Langeland, Lolland och Falster" in story  # the corrected island route
    assert "Dahlbergh hävdade senare" in story  # his role as his own claim
    assert "9 februari 1658" in page and "Dag" in page  # date and precision
    assert "Dokument eller krönika" in page and "Proxy eller rekonstruktion" in page
    for heading in ("Källor", "Ordspråk på samma ämne"):
        assert f'<details class="fold">\n<summary><h2>{heading}</h2></summary>' in page
    assert '<details class="fold" open' not in page
    sources = page.split("<h2>Källor</h2>", 1)[1].split("</section>", 1)[0]
    assert sources.count("<cite>") == 5 and sources.count("<dt>Licens</dt>") == 5
    related = page.split("<h2>Ordspråk på samma ämne</h2>", 1)[1].split("</section>", 1)[0]
    assert 'href="/saying/' in related or "Inget ordspråk på samma ämne finns på sajten ännu." in related


def test_range_dates_are_shown_on_the_pages(event_site):
    out = event_site
    page = (out / "event" / "1867-1869-nodaren" / "index.html").read_text(encoding="utf-8")
    assert "<dt>Datum</dt><dd>1867–1869 (gregorianska kalendern)</dd>" in page
    assert "<dt>Precision</dt><dd>Årsintervall</dd>" in page


def test_weather_claims_are_closed_on_the_page_with_quote_and_source(event_site):
    page = (event_site / "event" / "1628-vasa-sjunker" / "index.html").read_text(encoding="utf-8")
    claims = page.partition('<details class="claims">')[2].partition("</details>")[0]
    assert "<summary>Vad källorna säger om vädret</summary>" in claims
    assert '<blockquote lang="en">' in claims and 'href="https://en.wikipedia.org/wiki/Vasa_(ship)"' in claims
    assert "top-heavy" not in claims  # only the claims about the weather
    assert '<details class="claims" open' not in page



def test_a_picture_is_shown_with_its_licence_and_source(tmp_path, small_graph, monkeypatch):
    graph = tmp_path / "graph"
    shutil.copytree(small_graph, graph)
    shutil.rmtree(graph / "images", ignore_errors=True)  # only the test's own picture
    (graph / "images").mkdir()
    (graph / "images" / "test.ttl").write_text(
        '@prefix : <https://example.org/vaderlore/> .\n'
        '@prefix event: <https://example.org/vaderlore/event/> .\n'
        '@prefix dct: <http://purl.org/dc/terms/> .\n'
        '@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n'
        'event:1628-vasa-sjunker :hasPicture <https://example.org/vaderlore/picture/test> .\n'
        '<https://example.org/vaderlore/picture/test> a :Picture ; :fileName "test-picture.jpg"^^xsd:anyURI ;\n'
        '    :hasText "Skeppet Vasa"@sv ; :altText "Ett skepp"@sv ; dct:creator "A. Målare"@und ;\n'
        '    dct:license <https://creativecommons.org/licenses/by-sa/3.0/> ;\n'
        '    dct:source <https://commons.wikimedia.org/wiki/File:Test.jpg> .\n', encoding="utf-8")
    pictures = tmp_path / "pictures"
    pictures.mkdir()
    (pictures / "test-picture.jpg").write_bytes(b"jpg")
    monkeypatch.setattr(site, "EVENT_PICTURES", pictures)
    out = tmp_path / "site"
    assert site_main([str(graph), "--shapes", str(graph / "shapes"), "--out", str(out)]) == 0
    page = (out / "event" / "1628-vasa-sjunker" / "index.html").read_text(encoding="utf-8")
    figure = page.partition('<figure class="event-picture">')[2].partition("</figure>")[0]
    assert '<img src="/bild/test-picture.jpg" alt="Ett skepp">' in figure
    assert "Skeppet Vasa" in figure and "A. Målare" in figure and "CC BY-SA 3.0" in figure
    assert 'href="https://commons.wikimedia.org/wiki/File:Test.jpg"' in figure
    assert (out / "bild" / "test-picture.jpg").read_bytes() == b"jpg"
