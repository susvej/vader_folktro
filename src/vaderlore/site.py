"""Build the static Swedish site from the graph: ``uv run vaderlore-site``.

Reads the Turtle files under ``graph/`` (FR-KG-01), refuses to build when the graph
fails ``vaderlore-check``, and writes plain HTML (NFR-PRIV-01):

* ``saying/<id>/index.html`` and ``event/<id>/index.html``, at the path of the node's
  IRI minus the base, so the IRI opens its page (FR-WEB-03);
* ``om-sajten/index.html``, the "Om sajten" page, and ``kallor/index.html``, the
  "Källor" page listing every source and dataset with its licence (FR-WEB-08);
* ``index.html``, the start page: Dagens ordspråk and the day's history item (FR-WEB-01,
  FR-WEB-02), with ``today.js``, which shows the visitor's date, and ``weather.js``, which
  shows today's weather from ``vader/idag.json`` (written by ``vaderlore-weather``, not by
  this build) beside ``vader/MM-DD.json`` (FR-WEB-05);
* ``alla/index.html``, every saying, with ``filter.js``, the filter panel for them;
* ``historia/index.html``, every event on a timeline, with ``events.js``, its filter panel;
* ``404.html`` and ``site.css``.

Every page is in Swedish (``<html lang="sv">``, NFR-LANG-01), shows its sources and
their licences (NFR-LIC-01, INV-2) and carries the corrections ``mailto:`` link
(FR-WEB-09). The same graph always gives byte-identical output: no timestamps, and
every list is sorted (NFR-DUR-01).
"""

from __future__ import annotations

import argparse
import csv
import re
import shutil
import sys
import tempfile
import time
import tomllib
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta
from html import escape
from pathlib import Path
from urllib.parse import quote

from rdflib import RDF, RDFS, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, PROV, SKOS, SOSA, TIME
from rdflib.term import Node

from vaderlore import about
from vaderlore.check import check_graph, event_year
from vaderlore import diary
from vaderlore.weather_history import HistoryError, history_files
from vaderlore.daynames import is_weekday
from vaderlore.owntests import CSV_SUBDIR, csv_name
from vaderlore.pipeline import DERIVED_SUBDIR
from vaderlore.graph import (GRAPH_DIR, REPO_ROOT, LoadedGraph, child_motifs, contradicting_motifs, is_parent_motif, load, parent_motifs,
                             sharing_topic, variants_of, verdicts_of, vocab,
                             assessed_by_motif, assessed_mates)
from vaderlore.schedule import EDTF_SEASONS, fallback_sayings
from vaderlore.schedule import SEASONS as SEASON_MONTHS

# The Swedish name: "folktro" replaces "lore" in Swedish (builder, 2026-12-24).
SITE_NAME = "Väderfolktro & väderhistoria"
DEFAULT_OUT = REPO_ROOT / "site"
DEFAULT_CORRECTIONS_EMAIL = "susanne+vader@vejdemo.se"
CSS_FILE = Path(__file__).with_name("site.css")
SCRIPT_FILE = Path(__file__).with_name("today.js")
FILTER_FILE = Path(__file__).with_name("filter.js")
EVENTS_FILE = Path(__file__).with_name("events.js")
WEATHER_FILE = Path(__file__).with_name("weather.js")
# The plain wording of single tests' sections; see the file.
WORDING_FILE = Path(__file__).with_name("test_wording.toml")
WORDING = tomllib.loads(WORDING_FILE.read_text(encoding="utf-8"))
# The site's logo, drawn for the site; the header, the footer and "Om sajten" show it.
LOGO_FILE = Path(__file__).with_name("logo.png")
# The pictures on the event pages (story 6.5), copied to bild/ in the built site.
EVENT_PICTURES = Path(__file__).with_name("eventimg")
LOGO_SIZE = (480, 480)
# Written into every output directory, so a later build knows it may replace it.
MARKER = ".vaderlore-site"
# No third-party resources: only the site's own CSS and, on two pages, its own scripts. The start page may also read the site's own weather files.
# (frame-ancestors is ignored in a meta tag, so it is left out.)
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'"
# The graph node of SMHI's Kuriosa om väder, acknowledged as precedent (FR-WEB-08).
PRECEDENT_SOURCE = "source/smhi-kuriosa-om-vader"

# The page paths a content IRI may map to: <kind>/<slug>, nothing else.
_PAGE_PATH = re.compile(r"^(saying|event)/[A-Za-z0-9][A-Za-z0-9._-]*$")

# Swedish labels for the licence IRIs in use, keyed without scheme and trailing slash.
LICENCE_LABELS = {
    "creativecommons.org/publicdomain/mark/1.0": "Fri från upphovsrätt (Public Domain Mark 1.0)",
    "creativecommons.org/publicdomain/zero/1.0": "CC0 1.0 (avstår upphovsrätt)",
    "creativecommons.org/licenses/by/4.0": "CC BY 4.0",
    "creativecommons.org/licenses/by/1.0": "CC BY 1.0",
    "creativecommons.org/licenses/by/2.0": "CC BY 2.0",
    "creativecommons.org/licenses/by/2.5": "CC BY 2.5",
    "creativecommons.org/licenses/by/3.0": "CC BY 3.0",
    "creativecommons.org/licenses/by-sa/1.0": "CC BY-SA 1.0",
    "creativecommons.org/licenses/by-sa/2.0": "CC BY-SA 2.0",
    "creativecommons.org/licenses/by-sa/2.5": "CC BY-SA 2.5",
    "creativecommons.org/licenses/by-sa/3.0": "CC BY-SA 3.0",
    "creativecommons.org/licenses/by-sa/3.0/de": "CC BY-SA 3.0 Tyskland",
    "creativecommons.org/licenses/by-sa/2.0/de": "CC BY-SA 2.0 Tyskland",
    "www.gnu.org/licenses/fdl-1.3.html": "GNU FDL 1.3",
    "creativecommons.org/licenses/by-sa/4.0": "CC BY-SA 4.0",
    "creativecommons.org/licenses/by-nc/4.0": "CC BY-NC 4.0",
    "creativecommons.org/licenses/by-nc-nd/4.0": "CC BY-NC-ND 4.0",
    "creativecommons.org/licenses/by/2.5/se": "CC BY 2.5 Sverige",
    "opendatacommons.org/licenses/by/1-0": "ODC-BY 1.0",
    "www.nationalarchives.gov.uk/doc/open-government-licence/version/3": "Open Government Licence 3.0 (brittisk, Crown Copyright)",
    "rightsstatements.org/vocab/CNE/1.0": "Upphovsrätten ej utredd – vi länkar och citerar kort",
    "rightsstatements.org/vocab/InC/1.0": "Upphovsrättsskyddad – vi länkar och citerar kort",
    "rightsstatements.org/vocab/NoC-NC/1.0": "Ej upphovsrättsskyddad – endast icke-kommersiell användning (NoC-NC 1.0)",
}

# The country a historical result speaks of, by the series it was read from.
COUNTRY_OF = {"Uppsala": "Sverige", "Stockholm": "Sverige", "Potsdam": "Tyskland (Potsdam)",
              "mellersta England": "England", "Mellersta england": "England", "England och Wales": "England",
              "Stockholm och Uppsala": "Sverige"}

LANGUAGE_NAMES = {
    "sv": "svenska", "en": "engelska", "da": "danska", "no": "norska", "nb": "norska",
    "nn": "nynorska", "fi": "finska", "de": "tyska", "fr": "franska", "la": "latin",
    "is": "isländska", "nl": "nederländska", "et": "estniska", "se": "nordsamiska",
    "pl": "polska", "it": "italienska", "es": "spanska", "eu": "baskiska", "oc": "occitanska",
    "nds": "lågtyska", "ksh": "kölniska", "lmo": "lombardiska", "vec": "venetianska", "sc": "sardiska",
    "csb": "kasjubiska", "grc": "forngrekiska", "hi": "hindi", "zun": "zuni",
}

LONG_RANGE = 20  # years
MONTHS = ["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti",
          "september", "oktober", "november", "december"]
# Swedish names of the topics the importer writes (``TOPICS`` in import_sayings.py), for
# the filter on "Alla ordspråk".
TOPIC_LABELS = {
    "animals": "Djur", "calendar days": "Märkesdagar", "clouds and sky": "Moln och himmel",
    "drought": "Värme och torka", "frost": "Frost och kyla", "harvest": "Skörd och gröda",
    "plants": "Växter", "rain": "Regn", "red sky at evening": "Aftonrodnad",
    "red sky at morning": "Morgonrodnad", "seasons": "Årstider", "snow": "Snö",
    "sun, moon and stars": "Sol, måne och stjärnor", "thunder": "Åska",
    "weather signs": "Vädertecken", "wind": "Vind",
    # Topics that only events have.
    "cold summer": "Kall sommar", "fog": "Dimma", "glacier": "Glaciär", "harvest failure": "Missväxt",
    "ice": "Is", "sea ice": "Havsis", "storm": "Storm", "storm surge": "Stormflod",
    "temperature": "Temperatur", "volcano": "Vulkan",
}
# Above the list on "Alla ordspråk", which shows each translation under its wording.
TRANSLATIONS_NOTE = ('<p class="meta">Ordspråk på andra språk har en svensk översättning under sig. '
                     'Ordspråkets sida visar vem som har översatt och om en person har granskat '
                     'översättningen.</p>\n')
# How many sayings on the same topic a page lists before it says how many more there are.
RELATED_SAYINGS = 12
# The guesses offered on the start page: the verdict scale without "Kan ej avgöras".
GUESSES = ("Stämmer", "Stämmer delvis", "Stämmer inte")
UNTESTED = "Vi har inte prövat det här ännu."
NO_PRIOR_WORK = "Inget tidigare arbete funnet i vår genomgång"

SEASONS = {"21": "våren", "22": "sommaren", "23": "hösten", "24": "vintern"}

# Whether our verdict agrees with an external verdict (story 4.1, FR-TST-12), by the local
# name of the agreement property on our verdict.
AGREEMENT_LABELS = {"agreesWith": "vi håller med", "partlyAgreesWith": "vi håller delvis med",
                    "disagreesWith": "vi håller inte med"}
_DCAT = "http://www.w3.org/ns/dcat#"
_DISTRIBUTION = URIRef(_DCAT + "distribution")
_VERSION = URIRef(_DCAT + "version")
QUDT = Namespace("http://qudt.org/schema/qudt/")
SCHEMA = Namespace("https://schema.org/")
# Story 4.5: the story type "spread everywhere, yet not true" (FR-CNT-08).
WIDESPREAD_LABEL = "Spritt överallt, men stämmer inte"
NO_OWN_TEST = "Vi har inte gjort något eget test; bedömningen bygger på andras arbete."
LOW_TRUST_ONLY = "Bygger bara på källor med låg trovärdighet."
# Shown with Ordagrant and Testbart on every tested saying (FR-TST-05).
NOT_WORD_FOR_WORD_SHORT = "Ordspråk prövas inte ord för ord."
NOT_WORD_FOR_WORD = ("Ordspråk prövas inte ord för ord. Vi skiljer på vad ordspråket säger ordagrant "
                     "och det testbara påstående som bedömningen gäller.")


@dataclass(frozen=True)
class Config:
    base: str
    email: str


def corrections_email(pyproject: Path = REPO_ROOT / "pyproject.toml") -> str:
    """The corrections address from ``[tool.vaderlore] corrections-email``."""
    if not pyproject.is_file():
        return DEFAULT_CORRECTIONS_EMAIL
    with pyproject.open("rb") as f:
        config = tomllib.load(f)
    return config.get("tool", {}).get("vaderlore", {}).get("corrections-email", DEFAULT_CORRECTIONS_EMAIL)


class SiteError(Exception):
    """The graph passed the check but cannot be published as it stands."""


# --- small helpers -----------------------------------------------------------------------

def e(value: object) -> str:
    return escape(str(value), quote=True)


def _sorted_nodes(nodes: Iterable[Node]) -> list[Node]:
    return sorted(set(nodes), key=str)


def _pick(graph: Graph, node: Node, *preds: URIRef) -> Literal | None:
    """One literal of ``node`` under the first predicate that has any: Swedish first,
    then English, then the first in sorted order."""
    for pred in preds:
        lits = [o for o in graph.objects(node, pred) if isinstance(o, Literal)]
        if lits:
            for lang in ("sv", "en"):
                for lit in sorted(lits, key=str):
                    if lit.language == lang:
                        return lit
            return sorted(lits, key=lambda x: (x.language or "", str(x)))[0]
    return None


def _swedish(graph: Graph, node: Node, pred: URIRef) -> list[Literal]:
    return sorted((o for o in graph.objects(node, pred) if isinstance(o, Literal) and o.language == "sv"), key=str)


def text(lit: Literal | str | None) -> str:
    """Escaped text, wrapped in its language when that is not Swedish (NFR-LANG-02)."""
    if lit is None:
        return ""
    lang = lit.language if isinstance(lit, Literal) else None
    if lang and lang != "sv":
        return f'<span lang="{e(lang)}">{e(lit)}</span>'
    return e(lit)


def label(graph: Graph, node: Node, *more: URIRef) -> str:
    """A node's label (SKOS, then RDFS, then ``more``), Swedish first; else its local name."""
    lit = _pick(graph, node, SKOS.prefLabel, RDFS.label, *more)
    if lit is not None:
        return text(lit)
    return e(str(node).rstrip("/").rsplit("/", 1)[-1])


def external_link(url: Node, body: str) -> str:
    """A link to a page outside the site: only http(s), and never loaded by the page."""
    s = str(url)
    if s.startswith(("https://", "http://")):
        return f'<a href="{e(s)}" rel="noreferrer">{body}</a>'
    return body


def licence_label(iri: Node) -> str:
    key = re.sub(r"^https?://", "", str(iri)).rstrip("/")
    return LICENCE_LABELS.get(key, str(iri))


def licence_html(iri: Node) -> str:
    return external_link(iri, e(licence_label(iri)))


def _swedish_order(name: str) -> str:
    """A sort key in Swedish alphabetical order: å, ä and ö after z."""
    return name.casefold().translate(str.maketrans("åäö", "{|}"))


def share(k: int, n: int) -> str:
    return f"{k} av {n} ({100 * k / n:.0f} %)" if n else "–"


def measured_value(mean: float | None, measure: str) -> str:
    """A mean from a yearly table, as a reader would say it."""
    if mean is None:
        return "–"
    if measure == "deg":
        return f"{mean:.1f} °C".replace(".", ",").replace("-", "−")
    if measure == "date":  # a day number counted from 1 January, in a year that is not a leap year
        day = date(2001, 1, 1) + timedelta(days=round(mean) - 1)
        return f"{day.day} {MONTHS[day.month - 1]}"
    return f"{mean:.0f} {'dagar' if measure == 'days' else measure}"


def language_name(code: str) -> str:
    return LANGUAGE_NAMES.get(code.lower(), code)


def swedish_date(value: str) -> str:
    """``2026-12-24`` as ``24 december 2026``; other forms unchanged."""
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", value)
    if m and 1 <= int(m.group(2)) <= 12:
        return f"{int(m.group(3))} {MONTHS[int(m.group(2)) - 1]} {m.group(1)}"
    return value


def year_name(year: int) -> str:
    """A year in Swedish. ``-479`` (astronomical) is ``480 f.Kr.``."""
    return f"{1 - year} f.Kr." if year <= 0 else str(year)


def event_date(value: str, precision: str | None) -> str:
    """An EDTF event date (Gregorian) in Swedish, at its precision. Years before 1000 are
    written without leading zeros, and as ``år 9`` where the number could be read as a day."""
    def year_text(year: int) -> str:
        return f"år {year}" if 0 < year < 1000 else year_name(year)

    if m := re.fullmatch(r"(-?\d{4})-(\d{2})-(\d{2})", value):
        year, month, day = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= month <= 12:
            return f"{day} {MONTHS[month - 1]} {year_text(year)}"
    if (m := re.fullmatch(r"(-?\d{4})-(\d{2})", value)) is not None:
        year, part = int(m.group(1)), m.group(2)
        if part in SEASONS:
            if part == "24":  # a winter takes the year of its January
                return f"vintern {year_name(year - 1).removesuffix(' f.Kr.')}–{year_name(year)}"
            return f"{SEASONS[part]} {year_text(year)}"
        if 1 <= int(part) <= 12:
            return f"{MONTHS[int(part) - 1]} {year_text(year)}"
    if (m := re.fullmatch(r"(-?\d{4})/(-?\d{4})", value)) is not None:
        first, last = int(m.group(1)), int(m.group(2))
        start = year_name(first)
        if first <= 0 and last <= 0:
            start = start.removesuffix(" f.Kr.")
        return f"{start}–{year_name(last)}"  # a range of years, with an en dash
    if (m := re.fullmatch(r"(\d{3})X", value)) is not None:
        return f"{m.group(1)}0-talet"  # a decade: 175X is 1750-talet
    if re.fullmatch(r"-?\d{4}", value):
        return year_name(int(value))
    return value


def event_span(value: str) -> tuple[list[int], list[int]]:
    """The years and the months an EDTF event date covers. A date of a year or more names
    no month. A winter (``1709-24``) is December to February, over two years."""
    if m := re.fullmatch(r"(-?\d{4})-(\d{2})-\d{2}", value):
        return [int(m.group(1))], [int(m.group(2))]
    if m := re.fullmatch(r"(-?\d{4})-(\d{2})", value):
        year, part = int(m.group(1)), m.group(2)
        if part in EDTF_SEASONS:
            years = [year - 1, year] if EDTF_SEASONS[part] == "winter" else [year]
            return years, list(SEASON_MONTHS[EDTF_SEASONS[part]])
        return [year], [int(part)]
    if m := re.fullmatch(r"(-?\d{4})/(-?\d{4})", value):
        return list(range(int(m.group(1)), int(m.group(2)) + 1)), []
    if m := re.fullmatch(r"(\d{3})X", value):
        return list(range(int(m.group(1)) * 10, int(m.group(1)) * 10 + 10)), []
    year = event_year(value)
    return ([year] if year is not None else []), []


def event_start(value: str) -> tuple[int, int, int]:
    """The first year, month and day an EDTF event date covers, to sort the timeline by;
    0 where the date does not say. A winter starts in December of the year before."""
    years, months = event_span(value)
    day = int(value[-2:]) if re.fullmatch(r"-?\d{4}-\d{2}-\d{2}", value) else 0
    return (years[0] if years else 0), (months[0] if months else 0), day


# Further reading on "Väderhistoria", from the owner's own suggestions (story 6.4). These are
# not the sources of the event texts. The paragraph about the two books is the owner's.
def _title(url: str, title: str) -> str:
    return external_link(URIRef(url), f"<em>{e(title)}</em>")


def further_reading() -> str:
    climate = _title("https://www.su.se/profiles/f/fchar", "Klimatet och människan under 12 000 år")
    ice = _title("https://opal.se/bocker/istider-och-varmeboljor-som-format-var-historia/",
                 "Istider och värmeböljor som format vår historia")
    others = [
        "David M. Ludlum, "
        + _title("https://link.springer.com/book/10.1007/978-1-935704-21-8", "The Weather Factor")
        + " (1984), på engelska: hur vädret har påverkat krig, val, idrott och flygning, främst i USA.",
        "Tv-serien " + _title("https://en.wikipedia.org/wiki/When_Weather_Changed_History",
                              "When Weather Changed History") + " från The Weather Channel.",
        "Old Farmer's Almanac, "
        + _title("https://www.almanac.com/ways-weather-changed-history", "Ways Weather Changed History")
        + ", en populär översikt på engelska.",
        "Loveexploring, "
        + _title("https://www.loveexploring.com/gallerylist/329000/30-world-weather-events-that-changed-the-course-of-history",
                 "30 world weather events that changed the course of history")
        + ", ett bildgalleri på engelska.",
    ]
    return ('<section>\n<h2>Fördjupningsmaterial</h2>\n'
            f"<p>Fredrik Charpentier Ljungqvist ger i boken {climate} historiska perspektiv på hur "
            f"klimatförändringar präglat samhällen och historiska skeenden. Mats Vänehems bok {ice} är ett "
            "illustrerat verk på samma tema, med ett format som uppmuntrar till samtal över "
            "generationsgränser om hur vi kan skapa ett hållbart samhälle.</p>\n"
            "<ul>\n" + "".join(f"<li>{x}</li>\n" for x in others) + "</ul>\n</section>\n")


# --- the site ----------------------------------------------------------------------------

class Site:
    def __init__(self, loaded: LoadedGraph, config: Config, graph_dir: Path = GRAPH_DIR):
        self.graph_dir = Path(graph_dir)
        self.g = loaded.data
        self.base = loaded.base
        self.config = config
        self.v = vocab(loaded.base)
        self.sayings = _sorted_nodes(s for s in self.g.subjects(RDF.type, self.v.Saying) if isinstance(s, URIRef))
        self.events = _sorted_nodes(s for s in self.g.subjects(RDF.type, self.v.WeatherRelatedEvent) if isinstance(s, URIRef))
        self.sources = _sorted_nodes(s for s in self.g.subjects(RDF.type, self.v.Source) if isinstance(s, URIRef))
        self.saying_set, self.event_set = set(self.sayings), set(self.events)
        self.ours_agent = URIRef(self.base + "agent/vaderlore")
        self.claude = URIRef(self.base + "agent/claude")
        # Sayings with a verdict of their own, and by motif, for the verdicts reached through
        # a motif and the "a variant has been assessed" line (stories 4.1 and 4.6).
        self.assessed_by_motif = assessed_by_motif(self.g, self.base)
        # "Spread everywhere, yet not true" (story 4.5): the stories each saying is marked by.
        self.stories_of: dict[Node, list[Node]] = {}
        for story in _sorted_nodes(self.g.subjects(RDF.type, self.v.WidespreadStory)):
            for s in self.g.objects(story, self.v.storyMember):
                self.stories_of.setdefault(s, []).append(story)
        self.page_set = self.saying_set | self.event_set
        for node in self.sayings + self.events:
            self.page_path(node)  # fail early on an IRI that cannot be a page

    def label(self, node: Node) -> str:
        return label(self.g, node, self.v.hasTitle)

    # paths and links

    def page_path(self, node: Node) -> str:
        s = str(node)
        if not s.startswith(self.base) or not _PAGE_PATH.fullmatch(s[len(self.base):]):
            raise SiteError(f"{s} is not <base>saying/<id> or <base>event/<id> and cannot be a page")
        return s[len(self.base):]

    def link(self, node: Node) -> str:
        return f'<a href="/{e(self.page_path(node))}">{self.title_html(node)}</a>'

    def title_html(self, node: Node) -> str:
        if (node, RDF.type, self.v.Saying) in self.g:
            return text(_pick(self.g, node, self.v.hasText))
        return self.label(node)

    def title_plain(self, node: Node) -> str:
        # A saying's title is its wording; an event's is its name, never its story text.
        if (node, RDF.type, self.v.Saying) in self.g:
            lit = _pick(self.g, node, self.v.hasText, RDFS.label)
        else:
            lit = _pick(self.g, node, RDFS.label)
        return str(lit) if lit is not None else self.page_path(node)

    # layout

    def page(self, path: str, title: str, body: str, canonical: bool = True, kind: str = "",
             csp: str = CSP) -> str:
        # "Om sajten" already shows the logo large in its text.
        logo = "" if path == "om-sajten" else (
            f'<img class="footer-logo" src="/logo.png" alt="" width="{LOGO_SIZE[0]}" height="{LOGO_SIZE[1]}" loading="lazy">\n'
        )
        subject = quote(f"Rättelse: /{path}" if path else "Rättelse", safe="")
        canon = f'\n<link rel="canonical" href="{e(self.base + path)}">' if canonical else ""
        return (
            "<!DOCTYPE html>\n"
            '<html lang="sv">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            # GitHub Pages sends no custom headers, so the policy rides in the page.
            f'<meta http-equiv="Content-Security-Policy" content="{csp}">\n'
            '<meta name="referrer" content="no-referrer">\n'
            f"<title>{e(title)}</title>\n"
            f'<link rel="stylesheet" href="/site.css">{canon}\n'
            "</head>\n"
            + (f'<body class="{kind}">\n' if kind else "<body>\n") +
            f'<header><a class="site-name" href="/"><img src="/logo.png" alt="" width="{LOGO_SIZE[0]}" height="{LOGO_SIZE[1]}">{e(SITE_NAME)}</a>\n'
            '<nav><a href="/">Dagens ordspråk</a> <a href="/alla">Alla ordspråk</a> <a href="/historia">Väderhistoria</a> <a href="/om-sajten">Om sajten</a> <a href="/kallor">Källor</a></nav></header>\n'
            f"<main>\n{body}</main>\n"
            "<footer>\n"
            f'<p>Hittat ett fel? <a href="mailto:{e(self.config.email)}?subject={e(subject)}">'
            f"Skicka en rättelse med e-post</a> ({e(self.config.email)}).</p>\n"
            '<p><a href="/om-sajten">Om sajten</a>. <a href="/kallor">Källor</a>.</p>\n'
            f"{logo}"
            "</footer>\n</body>\n</html>\n"
        )

    @staticmethod
    def section(heading: str, inner: str) -> str:
        return f"<section>\n<h2>{e(heading)}</h2>\n{inner}</section>\n" if inner else ""

    @staticmethod
    def folded(heading: str, inner: str) -> str:
        """A section that shows only its heading until the reader opens it."""
        return (f'<section>\n<details class="fold">\n<summary><h2>{e(heading)}</h2></summary>\n{inner}</details>\n</section>\n'
                if inner else "")

    @staticmethod
    def fold_all(sections: str) -> str:
        """Every section in ``sections``, folded: a heading that the reader opens."""
        return re.sub(r'<section([^>]*)>\n<h2>(.*?)</h2>\n(.*?)</section>\n',
                      r'<section\1>\n<details class="fold">\n<summary><h2>\2</h2></summary>\n\3</details>\n</section>\n',
                      sections, flags=re.S)

    @staticmethod
    def dl(rows: list[tuple[str, str]]) -> str:
        rows = [(k, v) for k, v in rows if v]
        if not rows:
            return ""
        return "<dl>\n" + "".join(f"<dt>{e(k)}</dt><dd>{v}</dd>\n" for k, v in rows) + "</dl>\n"

    @staticmethod
    def ul(items: list[str]) -> str:
        return "<ul>\n" + "".join(f"<li>{i}</li>\n" for i in items) + "</ul>\n" if items else ""

    def agents(self, node: Node, pred: URIRef) -> str:
        return ", ".join(self.label(a) for a in _sorted_nodes(self.g.objects(node, pred)))

    def licences(self, node: Node) -> str:
        return ", ".join(licence_html(lic) for lic in _sorted_nodes(self.g.objects(node, DCTERMS.license)))

    def topics(self, node: Node) -> str:
        lits = sorted(self.g.objects(node, self.v.hasTopic), key=lambda x: (getattr(x, "language", "") or "", str(x)))
        return ", ".join(e(TOPIC_LABELS[str(t)]) if str(t) in TOPIC_LABELS else text(t) for t in lits)

    # sources (NFR-LIC-01, INV-2)

    def cited_title(self, source: Node) -> str:
        """A source's title, linked to the copy consulted."""
        title_lit = _pick(self.g, source, self.v.hasTitle)
        title = text(title_lit) if title_lit is not None else self.label(source)
        copies = _sorted_nodes(self.g.objects(source, DCTERMS.source))
        return external_link(copies[0], title) if copies else title

    def source_html(self, source: Node, uses: bool = False) -> str:
        """A source with its title, maker, copy consulted and licence."""
        parts = [f"<cite>{self.cited_title(source)}</cite>"]
        if by := self.agents(source, PROV.wasAttributedTo):
            parts.append(f"av {by}")
        year = self.g.value(source, self.v.hasPublicationYear)
        edition = _pick(self.g, source, self.v.hasEdition)
        details = ", ".join(x for x in (text(edition) if edition is not None else "", e(year) if year is not None else "") if x)
        line = " ".join(parts) + (f". {details}" if details else "")
        rows = [("Licens", self.licences(source) or "<strong>Licens saknas</strong>")]
        accessed = self.g.value(source, self.v.accessedOn)
        if accessed is not None:
            rows.append(("Läst", e(swedish_date(str(accessed)))))
        if uses:
            rows.append(("Används på", ", ".join(self.link(n) for n in self.users_of(source))))
        return f"<p>{line}</p>\n" + self.dl(rows)

    def users_of(self, source: Node) -> list[Node]:
        """The sayings and events whose pages show ``source``."""
        g, v = self.g, self.v
        found: set[Node] = set(g.subjects(v.hasPrimarySource, source)) | set(g.subjects(DCTERMS.source, source))
        found -= set(g.subjects(RDF.type, v.WeatherClaim))  # its event carries the source too
        for att in g.subjects(v.hasSource, source):
            found |= set(g.objects(att, v.attests))
        for verdict in g.subjects(v.verdictSource, source):
            found |= set(g.subjects(v.hasTruthVerdict, verdict))
        for ctx in g.subjects(v.citedSource, source):
            found |= set(g.subjects(v.hasClimateContext, ctx))
        for story, tested in g.subject_objects(v.testedSaying):  # the mark shows its verdict's sources
            if any((d, v.verdictSource, source) in g for ours in verdicts_of(g, tested, self.base)
                   if self.is_ours(ours) for d in g.objects(ours, PROV.wasDerivedFrom)):
                found |= set(g.objects(story, v.storyMember))
        return sorted((n for n in found if n in self.page_set), key=str)

    def sources_list(self, sources: Iterable[Node]) -> str:
        return self.ul([self.source_html(s) for s in self.sorted_sources(sources)])

    def sorted_sources(self, sources: Iterable[Node]) -> list[Node]:
        return sorted(set(sources), key=lambda s: (self._source_sort(s), str(s)))

    # shared blocks

    def weather_claims(self, event: Node) -> str:
        """The event's statements about the weather, each with the sentence that supports
        it, closed until the reader opens it (story 6.4)."""
        g, v = self.g, self.v
        items = []
        for claim in _sorted_nodes(g.objects(event, v.hasWeatherClaim)):
            said = " ".join(text(t) for t in _swedish(g, claim, v.hasText))
            quotes = "".join(f'<blockquote lang="{e(q.language or "")}">{e(str(q))}</blockquote>\n'
                             for q in g.objects(claim, v.quotation))
            source = ", ".join(self.cited_title(s) for s in g.objects(claim, DCTERMS.source))
            items.append(f'<p>{said}</p>\n{quotes}<p class="meta">Källa: {source}</p>\n')
        if not items:
            return ""
        return ('<details class="claims">\n<summary>Vad källorna säger om vädret</summary>\n'
                + self.ul(items) + "</details>\n")

    def climate_contexts(self, node: Node, fold: bool = False) -> str:
        items = []
        for ctx in _sorted_nodes(self.g.objects(node, self.v.hasClimateContext)):
            period = self.g.value(ctx, self.v.climatePeriod)
            rows = [("Period", self.label(period) if period is not None else "")]
            comment = _swedish(self.g, period, RDFS.comment) if period is not None else []
            rows.append(("Om perioden", " ".join(text(c) for c in comment)))
            rows.append(("Osäkerhet", " ".join(text(u) for u in _swedish(self.g, ctx, self.v.uncertainty))))
            items.append(self.dl(rows) + "<p>Källa för kopplingen:</p>\n"
                         + self.sources_list(self.g.objects(ctx, self.v.citedSource)))
        return (self.folded if fold else self.section)("Klimatsammanhang", self.ul(items))

    def capped_sayings(self, nodes: list[Node]) -> tuple[list[Node], int]:
        """At most ``RELATED_SAYINGS`` of the sayings in ``nodes`` (in order), and how many
        more there are. With thousands of sayings on a few topics, listing every one on
        every page would make each page long and the site huge (story 3.1)."""
        sayings = [n for n in nodes if n in self.saying_set]
        return sayings[:RELATED_SAYINGS], max(0, len(sayings) - RELATED_SAYINGS)

    @staticmethod
    def more(count: int) -> str:
        return f"<p>… och {count} ordspråk till på samma ämne.</p>\n" if count else ""

    def related(self, node: Node) -> str:
        shared = sorted(sharing_topic(self.g, node, self.base), key=str)
        shown, more = self.capped_sayings(shared)
        # No events: a shared topic tag does not say that the event has to do with the saying.
        items = [self.link(n) for n in shown]
        return self.section("Samma ämne", self.ul(items) + (self.more(more) if items else ""))

    def event_related(self, event: Node) -> str:
        """The sayings that share a topic with an event, or a line saying that none does
        yet (FR-HIS-04); then the other events on the same topics."""
        shared = sorted(sharing_topic(self.g, event, self.base), key=str)
        shown, more = self.capped_sayings(shared)
        sayings = [self.link(n) for n in shown]
        events = [self.link(n) for n in shared if n in self.event_set]
        inner = (self.ul(sayings) + self.more(more)) if sayings else "<p>Inget ordspråk på samma ämne finns på sajten ännu.</p>\n"
        return (self.folded("Ordspråk på samma ämne", inner)
                + self.folded("Händelser på samma ämne", self.ul(events)))

    # saying pages (FR-WEB-03)

    def is_ours(self, verdict: Node) -> bool:
        """Our verdict: the one attributed to the site (story 2.3)."""
        return (verdict, PROV.wasAttributedTo, self.ours_agent) in self.g

    def _verdict_order(self, verdict: Node) -> tuple:
        """Ours first, then external verdicts by tier (T1 first) and source, then others."""
        g, v = self.g, self.v
        if self.is_ours(verdict):
            return (0, "", str(verdict))
        tier = g.value(verdict, v.hasTier)
        if tier is not None:
            source = g.value(verdict, v.verdictSource)
            return (1, str(tier), self._source_sort(source) if source is not None else "", str(verdict))
        return (2, "", str(verdict))

    def agreement(self, external: Node) -> str:
        """Whether our verdict on the same saying agrees with ``external`` (FR-TST-12), or ""."""
        g, v = self.g, self.v
        same = {o for s in g.subjects(v.hasTruthVerdict, external) for o in g.objects(s, v.hasTruthVerdict)}
        for local, words in AGREEMENT_LABELS.items():
            for ours in g.subjects(v[local], external):
                if ours in same and self.is_ours(ours):
                    return words
        value = g.value(external, v.hasVerdictValue)
        undecided = URIRef(self.base + "verdict-value/kan-ej-avgoras")
        if value != undecided and any(self.is_ours(x) and g.value(x, v.hasVerdictValue) == undecided for x in same):
            return "vi kan inte avgöra, så vi varken håller med eller säger emot"
        return ""

    def review_status(self, verdict: Node) -> str:
        """Who reviewed our verdict, or that no person has yet (A-08, story 4.1)."""
        reviewed = self.agents(verdict, self.v.reviewedBy)
        drafted = (verdict, PROV.wasAttributedTo, self.claude) in self.g
        if reviewed:
            return (f"utkast av {self.label(self.claude)}, granskat av {reviewed}" if drafted
                    else f"granskat av {reviewed}")
        if drafted:
            return f"utkast av {self.label(self.claude)}, ännu inte granskat av en person"
        return "ännu inte granskat av en person"

    def _dates(self, verdict: Node) -> list[tuple[str, str]]:
        """The verdict's date and, for an external verdict, when its source was read. An
        undated page carries the date it was read as its date, so only "Läst" is shown."""
        g, v = self.g, self.v
        dates = [str(d) for d in _sorted_nodes(g.objects(verdict, DCTERMS.date))]
        accessed = [str(d) for d in _sorted_nodes(g.objects(verdict, v.accessedOn))]
        shown = [d for d in dates if d not in accessed]
        return [("Datum", ", ".join(e(swedish_date(d)) for d in shown)),
                ("Läst", ", ".join(e(swedish_date(d)) for d in accessed))]

    def verdict_html(self, verdict: Node) -> str:
        g, v = self.g, self.v
        value = g.value(verdict, v.hasVerdictValue)
        value_html = self.label(value) if value is not None else "Bedömning"
        conditions = ("Villkor", self.ul([text(c) for c in _swedish(g, verdict, v.hasCondition)]))
        basis = ("Grund", ", ".join(self.label(b) for b in _sorted_nodes(g.objects(verdict, v.hasBasis))))
        comment = " ".join(text(c) for c in _swedish(g, verdict, v.hasTruthComment))
        if self.is_ours(verdict):
            comment_rows = []
            if test := self.test_link(verdict):
                comment_rows = [("Vår prövning", test)]
            heading = self.our_heading(verdict, value_html)
            rows = [
                conditions,
                ("Vår analys", comment),
                ("Osäkerhet", " ".join(text(u) for u in _swedish(g, verdict, v.uncertainty))),
                basis,
                *comment_rows,
                ("Bygger på", self.derived_from(verdict)),
                ("Bedömd av", self.label(self.ours_agent)),
                ("Datum", ", ".join(e(swedish_date(str(d))) for d in _sorted_nodes(g.objects(verdict, DCTERMS.date)))),
                ("Granskning", self.review_status(verdict)),
            ]
            return heading + self.dl(rows)
        sources = _sorted_nodes(g.objects(verdict, v.verdictSource))
        by = self.agents(verdict, PROV.wasAttributedTo)
        heading = f"<p><strong>{value_html}</strong>" + (f" – källa: {by}" if sources and by else "") + "</p>\n"
        rows = [conditions]
        if sources:
            rows.append(("Vad källan kom fram till", comment))
        else:
            rows.append(("Kommentar", comment))
        rows.append(basis)
        rows.append(("Bedömd av", by))
        rows += self._dates(verdict)
        rows.append(("Källa", "".join(self.source_html(s) for s in sources)))
        tier = g.value(verdict, v.hasTier)
        if tier is not None:
            reason = _pick(g, verdict, v.tierReason)
            who = []
            if proposed := self.agents(verdict, v.tierProposedBy):
                who.append(f"föreslagen av {proposed}")
            if confirmed := self.agents(verdict, v.tierConfirmedBy):
                who.append(f"bekräftad av {confirmed}")
            rows.append(("Källans trovärdighet", self.label(tier) + (f" – {text(reason)}" if reason is not None else "")
                         + (f" ({', '.join(who)})" if who else "")))
        cites = g.value(verdict, v.citesData)
        if cites is not None:
            rows.append(("Hänvisar till data", "ja" if cites.toPython() is True else "nej"))
        if agree := self.agreement(verdict):
            rows.append(("Vår syn", agree))
        if not sources and (derived := self.derived_from(verdict)):
            rows.append(("Bygger på", derived))
        return heading + self.dl(rows)

    def derived_from(self, verdict: Node) -> str:
        g, v = self.g, self.v
        based = []
        for d in sorted((d for d in g.objects(verdict, PROV.wasDerivedFrom) if (d, RDF.type, v.Verdict) in g),
                        key=self._verdict_order):
            dv = g.value(d, v.hasVerdictValue)
            based.append(f"bedömningen av {self.agents(d, PROV.wasAttributedTo)}"
                         + (f" ({self.label(dv)})" if dv is not None else ""))
        return ", ".join(based)

    # our own tests (FR-TST-07, NFR-RIG-01)

    def wording(self, verdict: Node) -> dict | None:
        """The plain wording of the test our verdict rests on, if it has one and the
        verdicts are still the ones it was worded for."""
        g, v = self.g, self.v
        history = self.historical_of(verdict)
        result = g.value(verdict, v.supportedBy)
        if history is None or result is None:
            return None
        words = WORDING.get(str(g.value(result, v.testId)))
        if words is None:
            return None
        for key, node in (("today", verdict), ("history", history)):
            if str(g.value(node, v.hasVerdictValue)).rsplit("/", 1)[-1] != words[key]:
                raise SiteError(f"{WORDING_FILE.name}: {g.value(result, v.testId)}: the verdict is no longer "
                                f"the one the {key} summary was worded for")
        return words

    def yearly_table(self, result: Node) -> list[dict[str, str]]:
        """The rows of the yearly table behind ``result``, for the years it covers."""
        g, v = self.g, self.v
        path = (REPO_ROOT / DERIVED_SUBDIR / CSV_SUBDIR
                / csv_name(str(g.value(result, v.testId)), str(g.value(result, v.testVariant))))
        begin, end = self.years(result)
        with path.open(encoding="utf-8", newline="") as file:
            return [r for r in csv.DictReader(file) if begin <= r["year"] <= end]

    def years(self, result: Node) -> tuple[str, str]:
        span = self.g.value(result, SOSA.phenomenonTime)
        begin, end = (str(self.g.value(self.g.value(span, p), TIME.inXSDDate))[:4]
                      for p in (TIME.hasBeginning, TIME.hasEnd))
        return begin, end

    def groups(self, result: Node) -> list[tuple[int, int, float | None]]:
        """Per group compared: its size, how many had the outcome and the mean measured value
        (``None`` when nothing was measured). A test with a sign: years with it and without.
        A day against the days around it: the day, then the days around. A day against a fixed
        share: that day only."""
        rows = self.yearly_table(result)
        if "dry" in rows[0]:
            day = (len(rows), sum(int(r["dry"]) for r in rows), None)
            around = sum(int(r["neighbours"]) for r in rows)
            return [day] if not around else [day, (around, sum(int(r["dry_neighbours"]) for r in rows), None)]
        out = []
        for sign in ("1", "0"):
            mine = [r for r in rows if r["sign"] == sign]
            out.append((len(mine), sum(r["outcome"] == "1" for r in mine),
                        sum(float(r["outcome_value"]) for r in mine) / len(mine) if mine else None))
        return out

    def plain_answer(self, verdict: Node, words: dict, place: str, summary: str, link: str,
                     after: str = "", note: str = "") -> str:
        g, v = self.g, self.v
        result = g.value(verdict, v.supportedBy)
        begin, end = self.years(result)
        measured = words.get("measure")
        rows = ""
        for key, (n, k, mean) in zip(("with_sign", "without_sign"), self.groups(result)):
            rows += (f'<tr><th scope="row">{e(words[key])}</th><td>{n}</td>'
                     + (f"<td>{measured_value(mean, measured)}</td>" if measured else "")
                     + f"<td>{share(k, n)}</td></tr>\n")
        heads = (words["if_column"], words.get("number_column", "Antal år"),
                 *((words["mean_column"],) if measured else ()), words["count_column"])
        conditions = [text(c) for c in _swedish(g, verdict, v.hasCondition)]
        return (f"<p><strong>Vår bedömning: {self.label(g.value(verdict, v.hasVerdictValue))}</strong></p>\n"
                f'<p class="meta">{e(place)} {begin}–{end}</p>\n'
                '<div class="table-scroll">\n<table>\n<thead><tr>'
                + "".join(f'<th scope="col">{e(h)}</th>' for h in heads)
                + f"</tr></thead>\n<tbody>\n{rows}</tbody>\n</table>\n</div>\n<p>{e(summary)}</p>\n"
                + "".join(f"<p>{e(x)}</p>\n" for x in (note, after) if x)
                + self.dl([("Villkor", self.ul(conditions) if conditions else ""),
                           ("Granskning", self.review_status(verdict)), ("Vår prövning", link)]))

    def side_note(self, verdict: Node, deciding: Node) -> str:
        """When the deciding result shows nothing certain but another way of counting does,
        the answer says so (owner, 2026-12-29)."""
        g, v = self.g, self.v

        def bounds(node: Node) -> tuple[float, float]:
            return tuple(float(g.value(node, p).toPython()) for p in (v.intervalLow, v.intervalHigh))

        result = g.value(deciding, v.supportedBy)
        low, high = bounds(result)
        if not low <= 0 <= high:
            return ""
        others = [bounds(n) for n in g.subjects(v.testId, g.value(g.value(verdict, v.supportedBy), v.testId))
                  if str(g.value(n, v.testVariant)) not in ("main", "historiskt")
                  and not str(g.value(n, v.testVariant)).startswith("period-")]
        found = [words for words, clear in (("ett samband", any(lo > 0 for lo, _ in others)),
                                            ("ett samband åt motsatt håll mot vad ordspråket säger",
                                             any(hi < 0 for _, hi in others))) if clear]
        if not found:
            return ""
        return (f"Räknar man på andra sätt syns {' och '.join(found)}, se ”Andra sätt att räkna”. "
                "Det avgör inte bedömningen.")

    def plain_sides(self, verdict: Node, words: dict) -> str:
        """The other ways of counting, each as one sentence and what it shows."""
        g, v = self.g, self.v
        test = g.value(g.value(verdict, v.supportedBy), v.testId)
        out = []
        for node in sorted(g.subjects(v.testId, test), key=lambda n: str(g.value(n, v.testVariant))):
            variant = str(g.value(node, v.testVariant))
            if variant in ("main", "historiskt") or variant.startswith("period-"):
                continue
            counts = [f"{k} av {n} {'gånger' if 'number_column' in words else 'år'} ({100 * k / n:.0f} %)"
                      for n, k, _ in self.groups(node)]
            sentence = words["sides"][variant].format(**dict(zip(("with", "without"), counts)))
            low, high = (float(g.value(node, p).toPython()) for p in (v.intervalLow, v.intervalHigh))
            above, below, neither = (
                ("Tydligt oftare än vartannat år.", "Tydligt mer sällan än vartannat år.",
                 "Inte tydligt skilt från vartannat år.") if "without_sign" not in words else
                ("Här syns ett samband.", "Här syns ett samband åt motsatt håll.", "Inget säkert samband."))
            shows = above if low > 0 else below if high < 0 else neither
            begin, end = self.years(node)
            name = label(g, node).split(": ", 1)[-1]
            out.append(f"<strong>{e(name)}</strong> ({begin}–{end}): {e(sentence)} {shows}")
        if not out:
            return ""
        intro = ("Andra val vi kunde ha gjort. De avgör inte bedömningen, och för dem har vi inte tagit hänsyn "
                 "till att vi har gjort många test.")
        return f"<p>{intro}</p>\n" + self.ul(out)

    def plain_sections(self, verdict: Node, words: dict, on_test_page: bool) -> str:
        """``tested_sections`` in the plain wording."""
        g, v = self.g, self.v
        history = self.historical_of(verdict)
        saying = g.value(None, v.hasTruthVerdict, verdict)
        literal = " ".join(text(x) for x in _swedish(g, saying, v.literalClaim))
        question = (e(words["question"]) if "question" in words else
                    f"<strong>OM</strong> {e(words['if'])} → <strong>BLIR DÅ</strong> {e(words['if_then'])}?")
        how = (f'<p class="not-literal" id="ordagrant">{e(NOT_WORD_FOR_WORD_SHORT)}</p>\n'
               f"<p><strong>Ordspråket säger:</strong> {literal}</p>\n"
               f"<p><strong>Det vi kunde pröva:</strong><br>\n{question}</p>\n"
               f"<p>{' '.join(x for x in (words.get('proxy'), words['why']) if x)}</p>\n")
        link = "" if on_test_page else self.test_link(verdict)
        past = words["place_history"]
        # A share test has no sign, so another way of counting shows no "samband".
        aside = (lambda node: "") if words.get("rule") == "spring_by" else (lambda node: self.side_note(verdict, node))
        sides = self.plain_sides(verdict, words)
        return (self.section("Så prövade vi ordspråket", how)
                + self.section("Stämmer det i dag i Sverige?",
                               self.plain_answer(verdict, words, words["place"], words["today_summary"], link,
                                                 words.get("after", ""), aside(verdict)))
                + self.section(f"Stämde det historiskt i {COUNTRY_OF.get(past, past)}?",
                               self.plain_answer(history, words, past, words["history_summary"], link,
                                                 note=aside(history)))
                + (self.section("Andra sätt att räkna", sides) if sides else ""))

    def tested_sections(self, verdict: Node, on_test_page: bool = False) -> str:
        """For a saying tested with two verdicts: how it was made measurable, whether it holds
        today and whether it held historically, and the other ways of counting (story 4.7)."""
        g, v = self.g, self.v
        if words := self.wording(verdict):
            return self.plain_sections(verdict, words, on_test_page)
        history = self.historical_of(verdict)
        result = g.value(verdict, v.supportedBy)
        test, procedure = g.value(result, v.testId), g.value(result, SOSA.usedProcedure)
        saying = g.value(None, v.hasTruthVerdict, verdict)
        others = sorted((n for n in g.subjects(v.testId, test)
                         if str(g.value(n, v.testVariant)) not in ("main", "historiskt")
                         and not str(g.value(n, v.testVariant)).startswith("period-")),
                        key=lambda n: str(g.value(n, v.testVariant)))

        def name(node: Node) -> str:
            return label(g, node).split(": ", 1)[-1]

        def years(node: Node) -> str:
            span = g.value(node, SOSA.phenomenonTime)
            return "–".join(str(g.value(g.value(span, p), TIME.inXSDDate))[:4]
                            for p in (TIME.hasBeginning, TIME.hasEnd))

        def points(x: float) -> str:
            return f"{x:+.0f}".replace("-", "−")

        def other(node: Node) -> str:
            low, high = (float(g.value(node, p).toPython()) for p in (v.intervalLow, v.intervalHigh))
            d = float(g.value(g.value(node, SOSA.hasResult), QUDT.numericValue).toPython())
            found = "samband" if low > 0 else "samband åt motsatt håll" if high < 0 else "inget säkert samband"
            return (f"{e(name(node))} ({years(node)}): {found} – {points(d)} procentenheter "
                    f"(95 % intervall {points(low)} till {points(high)})")

        def answer(x: Node) -> str:
            conditions = [text(c) for c in _swedish(g, x, v.hasCondition)]
            return (f"<p><strong>Vår bedömning: {self.label(g.value(x, v.hasVerdictValue))}</strong></p>\n" + self.dl([
                ("Vår analys", " ".join(text(c) for c in _swedish(g, x, v.hasTruthComment))),
                ("Osäkerhet", " ".join(text(u) for u in _swedish(g, x, v.uncertainty))),
                ("Villkor", self.ul(conditions) if conditions else ""),
                ("Granskning", self.review_status(x)),
                ("Vår prövning", "" if on_test_page else self.test_link(x)),
            ]))

        historical = g.value(history, v.supportedBy)
        where = label(g, historical).split(": ")[-1].removesuffix(", alla år")
        where = COUNTRY_OF.get(where, where)
        how = self.claims(saying) + self.dl([
            ("Det vi mäter", " ".join(text(x) for x in _swedish(g, procedure, v.operationalisation))),
            ("Andra sätt", self.ul([e(name(n)) for n in others]) if others else ""),
        ])
        out = (self.section("Sätt att operationalisera", how)
               + self.section("Stämmer det i dag i Sverige?", answer(verdict))
               + self.section(f"Stämde det historiskt i {where}?",
                              f'<p class="meta">{years(historical)}</p>\n' + answer(history)))
        if others:
            out += self.section("Andra sätt att räkna",
                                "<p>Sidoresultat på den historiska serien. De avgör inte bedömningen.</p>\n"
                                + self.ul([other(n) for n in others]))
        return out

    def historical_of(self, verdict: Node) -> Node | None:
        """Our historical verdict on the saying whose verdict for today is ``verdict``."""
        saying = self.g.value(None, self.v.hasTruthVerdict, verdict)
        return self.g.value(saying, self.v.hasHistoricalVerdict) if saying is not None else None

    def our_heading(self, verdict: Node, value_html: str) -> str:
        """Our verdict; for a saying with two, today's and directly under it the historical one
        (story 4.7)."""
        g, v = self.g, self.v
        history = self.historical_of(verdict)
        if history is None:
            return f"<p><strong>Vår bedömning: {value_html}</strong></p>\n"
        result = g.value(history, v.supportedBy)
        where = label(g, result).split(": ", 1)[-1].removeprefix("Historiskt: ").removesuffix(", alla år")
        years = g.value(result, SOSA.phenomenonTime)
        begin, end = (str(g.value(g.value(years, p), TIME.inXSDDate))[:4] for p in (TIME.hasBeginning, TIME.hasEnd))
        conditions = " ".join(text(c) for c in _swedish(g, history, v.hasCondition))
        return (f"<p><strong>Vår bedömning i dag: {value_html}</strong></p>\n"
                f'<p class="history-verdict">Historiskt ({e(where)}, {begin}–{end}): '
                f"<strong>{self.label(g.value(history, v.hasVerdictValue))}</strong>"
                + (f" – {conditions}" if conditions else "") + "</p>\n")

    def test_link(self, verdict: Node) -> str:
        """A link to the page of the test our verdict rests on."""
        for result in _sorted_nodes(self.g.objects(verdict, self.v.supportedBy)):
            if (test := self.g.value(result, self.v.testId)) is not None:
                title = label(self.g, self.g.value(result, SOSA.usedProcedure))
                return f'<a href="/test/{e(test)}">{e(title)}: metod, data och resultat</a>'
        return ""

    def tested(self) -> dict[str, tuple[Node, Node, Node]]:
        """test id -> (main result, our verdict resting on it, the saying)."""
        g, v = self.g, self.v
        found = {}
        for verdict, result in sorted(g.subject_objects(v.supportedBy), key=str):
            test = g.value(result, v.testId)
            saying = g.value(None, v.hasTruthVerdict, verdict)
            if test is not None and saying is not None:
                found[str(test)] = (result, verdict, saying)
        return found

    def test_results(self, test: str) -> str:
        """One row per variant and period: years, rates, difference, interval and p."""
        g, v = self.g, self.v

        def number(node: Node, pred: URIRef) -> float:
            return float(g.value(node, pred).toPython())

        def decimal(x: float) -> str:  # one decimal, as stored
            return f"{abs(x):.1f}".replace(".", ",")

        def points(x: float) -> str:
            return ("+" if x > 0 else "−" if x < 0 else "") + decimal(x)

        def order(node: Node) -> tuple:
            variant = str(g.value(node, v.testVariant))
            return (variant != "main", variant.startswith("period-"), variant != "historiskt", variant)

        rows, no_sign = "", True
        for node in sorted(g.subjects(v.testId, g.value(self.tested()[test][0], v.testId)), key=order):
            # A test with a sign always has years without it; a test without one has the sign every year.
            no_sign = no_sign and number(node, v.signYears) == number(node, v.sampleSize)
            years = g.value(node, SOSA.phenomenonTime)
            begin, end = (str(g.value(g.value(years, p), TIME.inXSDDate))[:4]
                          for p in (TIME.hasBeginning, TIME.hasEnd))
            name = label(g, node).split(": ", 1)[-1]
            p = number(node, v.pValue)
            cells = [
                f"{begin}–{end}",
                str(int(number(node, v.sampleSize))),
                str(int(number(node, v.signYears))),
                f"{decimal(number(node, v.rateWithSign))} %",
                f"{decimal(number(node, v.rateWithoutSign))} %",
                points(float(g.value(g.value(node, SOSA.hasResult), QUDT.numericValue).toPython())),
                f"{points(number(node, v.intervalLow))} till {points(number(node, v.intervalHigh))}",
                "under 0,001" if p < 0.001 else f"{p:.3f}".replace(".", ","),
                str(int(number(node, v.yearsLeftOut))),
            ]
            rows += f'<tr><th scope="row">{e(name)}</th>' + "".join(f"<td>{e(c)}</td>" for c in cells) + "</tr>\n"
        heads = ("Prövning", "Period", "År", "År med tecknet", "Utfall med tecknet", "Utfall utan tecknet",
                 "Skillnad, procentenheter", "95 % intervall", "p", "Utelämnade år")
        if no_sign:
            heads = (*heads[:3], "År jämförda", "Andel år det slog in", "Jämförelsetal", *heads[6:])
        return ('<div class="table-scroll">\n<table>\n<thead><tr>'
                + "".join(f'<th scope="col">{e(h)}</th>' for h in heads)
                + f"</tr></thead>\n<tbody>\n{rows}</tbody>\n</table>\n</div>\n")

    def test_data(self, result: Node) -> str:
        """The raw series with their versions and the derived tables of the test."""
        g, v = self.g, self.v
        run = g.value(result, PROV.wasGeneratedBy)
        used = set(g.objects(run, PROV.used))
        derived = [d for d in _sorted_nodes(g.objects(result, PROV.wasDerivedFrom))
                   if (g.value(d, PROV.wasDerivedFrom) is not None)]
        items = []
        for table in derived:
            for raw in _sorted_nodes(g.objects(table, PROV.wasDerivedFrom)):
                versions = sorted(str(g.value(d, _VERSION) or g.value(d, DCTERMS.issued))
                                  for d in g.objects(raw, _DISTRIBUTION) if d in used)
                pages = _sorted_nodes(g.objects(raw, URIRef(_DCAT + "landingPage")))
                title = text(_pick(g, raw, DCTERMS.title))
                items.append((external_link(pages[0], title) if pages else title)
                             + f", version {e(', '.join(versions))}. "
                             + " ".join(text(c) for c in _swedish(g, raw, v.creditText))
                             + f" Licens: {self.licences(raw)}.")
        out = self.ul(items)
        for table in derived:
            links = [f'<a href="/{e(path)}" download>{e(path.rsplit("/", 1)[-1])}</a>'
                     for path in self.table_paths(table)]
            out += f"<p>Våra tabeller, år för år ({self.licences(table)}): " + ", ".join(links) + ".</p>\n"
        return out

    def table_paths(self, table: Node) -> list[str]:
        return sorted(str(self.g.value(d, self.v.localPath)) for d in self.g.objects(table, _DISTRIBUTION))

    def test_page(self, test: str) -> str:
        g, v = self.g, self.v
        result, verdict, saying = self.tested()[test]
        procedure = g.value(result, SOSA.usedProcedure)
        title = label(g, procedure)
        run = g.value(result, PROV.wasGeneratedBy)
        script = next(s for s in g.objects(run, PROV.used) if g.value(s, v.gitCommit) is not None)
        commit, repo = str(g.value(script, v.gitCommit)), str(g.value(script, SCHEMA.codeRepository))
        value = g.value(verdict, v.hasVerdictValue)
        verdict_rows = self.dl([
            ("Ordspråket", self.link(saying)),
            ("Vår analys", " ".join(text(c) for c in _swedish(g, verdict, v.hasTruthComment))),
            ("Osäkerhet", " ".join(text(u) for u in _swedish(g, verdict, v.uncertainty))),
            ("Villkor", self.ul([text(c) for c in _swedish(g, verdict, v.hasCondition)])),
        ])
        definitions = {"jan": "tests-january.toml", "feb": "tests-february.toml"}.get(test[:3], "tests.toml")
        method = "".join(f"<p>{text(d)}</p>\n" for d in _swedish(g, procedure, DCTERMS.description))
        results = self.section("Resultat", self.test_results(test))
        if words := self.wording(verdict):
            statistics = "".join(
                f"<p>{text(c)}</p>\n" for x in (verdict, self.historical_of(verdict))
                for c in _swedish(g, x, v.hasTruthComment))
            method, results = (
                "".join(f"<p>{p}</p>\n" for p in (
                    *words["method"],
                    WORDING["rules"][words.get("rule") or (
                        "compare" if "number_column" in words else
                        "share" if "without_sign" not in words else "if")])),
                self.section("För den som vill ha statistiken",
                             statistics + method + self.test_results(test)))
        body = (f"<h1>Vår prövning: {e(title)}</h1>\n"
                + self.our_heading(verdict, self.label(value))
                + (f"<p>Ordspråket: {self.link(saying)}</p>\n" + self.tested_sections(verdict, on_test_page=True)
                   if self.historical_of(verdict) is not None
                   else verdict_rows + self.section("Vad vi prövade", self.claims(saying)))
                + self.section("Metod", method)
                + results
                + self.section("Data", self.test_data(result))
                + self.section("Skript", self.dl([
                    ("Version", external_link(URIRef(f"{repo}/blob/{commit}/src/vaderlore/owntests.py"),
                                              f"vaderlore-owntests, commit {e(commit[:8])}")),
                    ("Prövningarna som de bestämdes", external_link(
                        URIRef(f"{repo}/blob/{commit}/_bmad-output/initiative-vaderlore-och-historia/"
                               f"research/own-tests/{definitions}"), definitions)),
                    ("Kört", e(swedish_date(str(g.value(run, PROV.endedAtTime))[:10]))),
                ])))
        return self.page(f"test/{test}", f"{title} – {SITE_NAME}", body)

    def claims(self, saying: Node) -> str:
        """Ordagrant and Testbart with the statement that sayings are not tested word for
        word (FR-TST-05)."""
        g, v = self.g, self.v
        literal = " ".join(text(x) for x in _swedish(g, saying, v.literalClaim))
        testable = " ".join(text(x) for x in _swedish(g, saying, v.testableClaim))
        if not literal and not testable:
            return ""
        return (f'<p class="not-literal" id="ordagrant">{e(NOT_WORD_FOR_WORD)}</p>\n'
                + self.dl([("Ordagrant", literal), ("Testbart", testable)]))

    def assessed_variants(self, saying: Node) -> str:
        """A line linking to the variants (same motif, or :variantOf) that have been
        assessed, since each finding sits on its best-matching saying only (story 4.1)."""
        found = assessed_mates(self.g, saying, self.assessed_by_motif, self.base)
        if not found:
            return ""
        links = ", ".join(self.link(x) for x in sorted(found, key=self._variant_key))
        one = len(found) == 1
        return (f'<p class="assessed-variant">{"En variant" if one else "Varianter"} av det här ordspråket '
                f'har bedömts: {links}.</p>\n')

    def test_methods(self, saying: Node) -> str:
        """The test recipe or observation protocol (FR-TST-06, FR-TST-08): the method, then
        the data for a recipe, or season and age for a protocol."""
        out = ""
        for m in _sorted_nodes(self.g.objects(saying, self.v.hasPossibleTestMethod)):
            out += "".join(f"<p>{text(d)}</p>\n" for d in _swedish(self.g, m, self.v.hasDescription))
            rows = [(heading, " ".join(text(o) for o in _swedish(self.g, m, pred)))
                    for heading, pred in (("Data", self.v.hasDataDescription),
                                          ("Årstid", self.v.hasSeasonFeasibility),
                                          ("För barn", self.v.hasChildFeasibility))]
            rows = [(heading, value) for heading, value in rows if value]
            out += self.dl(rows) if rows else ""
        return out

    def verdicts_section(self, saying: Node) -> str:
        """Our analysis first, then each external verdict cited and linked with whether we
        agree (FR-TST-11, FR-TST-12), Ordagrant and Testbart (FR-TST-05), and a line on
        assessed variants."""
        verdicts = sorted(verdicts_of(self.g, saying, self.base), key=self._verdict_order)
        tested = next((x for x in verdicts if self.is_ours(x) and self.historical_of(x) is not None), None)
        listed = [x for x in verdicts if x != tested]
        inner = (("" if tested is not None else self.claims(saying))
                 + self.ul([self.verdict_html(x) for x in listed]) + self.assessed_variants(saying))
        if not verdicts:
            inner += self.via_motif(saying) or self.no_prior_work(saying)
        before = self.tested_sections(tested) if tested is not None else ""
        return before + self.section("Andra bedömningar" if tested is not None and listed else "Bedömningar", inner)

    def via_motif(self, saying: Node) -> str:
        """The verdicts of the assessed variants as prior work, each with its saying, marked
        "via motivet" and never merged, since variants may disagree (story 4.6)."""
        g, v = self.g, self.v
        items = []
        cited: set[Node] = set()
        for mate in sorted(assessed_mates(g, saying, self.assessed_by_motif, self.base), key=self._variant_key):
            lines = []
            for verdict in sorted(verdicts_of(g, mate, self.base), key=self._verdict_order):
                value = g.value(verdict, v.hasVerdictValue)
                value_html = self.label(value) if value is not None else "Bedömning"
                conditions = " ".join(text(c) for c in _swedish(g, verdict, v.hasCondition))
                only_if = f" – villkor: {conditions}" if conditions else ""
                if self.is_ours(verdict):
                    lines.append(f"Vår bedömning: <strong>{value_html}</strong> ({self.review_status(verdict)}){only_if}")
                    continue
                sources = []
                for source in _sorted_nodes(g.objects(verdict, v.verdictSource)):
                    cited.add(source)
                    title_lit = _pick(g, source, v.hasTitle)
                    title = text(title_lit) if title_lit is not None else self.label(source)
                    copies = _sorted_nodes(g.objects(source, DCTERMS.source))
                    sources.append(external_link(copies[0], title) if copies else title)
                by = self.agents(verdict, PROV.wasAttributedTo)
                who = ", ".join(x for x in (by, *sources) if x)
                tier = g.value(verdict, v.hasTier)
                trust = f" (källans trovärdighet: {self.label(tier)})" if tier is not None else ""
                lines.append(f"<strong>{value_html}</strong>" + (f" – källa: {who}" if who else "") + trust + only_if)
            items.append(f"<p>Via motivet, från {self.link(mate)}:</p>\n" + self.ul(lines))
        if cited:  # each source once, with its licence (INV-2, story 8.2)
            items.append('<p class="meta">Källor till bedömningarna:</p>\n' + self.sources_list(cited))
        return f'<div class="via-motif">\n{"".join(items)}</div>\n' if items else ""

    def no_prior_work(self, saying: Node) -> str:
        """The recorded outcome of a saying with no verdict, of its own or through a motif."""
        on = self.g.value(saying, self.v.noPriorWorkAsOf)
        if on is None:
            return ""
        return f'<p class="no-prior-work">{e(NO_PRIOR_WORK)} ({e(swedish_date(str(on)))}).</p>\n'

    def widespread(self, saying: Node) -> str:
        """The mark "spread everywhere, yet not true" (FR-CNT-08), one block per tested saying
        however many motifs rest on it: each motif's anecdote, the tested saying with our
        verdict, its basis, uncertainty and sources, and the other marked variants. The
        verdict stays on the tested saying; this page only links to it (INV-1)."""
        g, v = self.g, self.v
        by_tested: dict[Node, list[Node]] = {}
        for story in self.stories_of.get(saying, []):
            by_tested.setdefault(g.value(story, v.testedSaying), []).append(story)
        return "".join(self.widespread_block(saying, tested, stories)
                       for tested, stories in sorted(by_tested.items(), key=lambda i: str(i[0])))

    def widespread_block(self, saying: Node, tested: Node, stories: list[Node]) -> str:
        g, v = self.g, self.v
        members = {m for story in stories for m in g.objects(story, v.storyMember)}
        languages = {t.language.split("-")[0] for m in members for t in g.objects(m, v.hasText)
                     if isinstance(t, Literal) and t.language}
        motifs = sorted((g.value(story, v.storyMotif) for story in stories), key=lambda m: (self.label(m), str(m)))
        inner = (f'<p>Ordspråk om {" och ".join("”" + self.label(m) + "”" for m in motifs)} finns på '
                 f"{len(languages)} språk, men påståendet har fått vår bedömning <strong>Stämmer inte</strong>.</p>\n")
        for story in sorted(stories, key=lambda x: (self.label(g.value(x, v.storyMotif)), str(x))):
            inner += "".join(f'<p class="anecdote">{text(t)}</p>\n' for t in _swedish(g, story, v.anecdote))
        writers = ", ".join(sorted({self.agents(story, PROV.wasAttributedTo) for story in stories}))
        inner += f'<p class="meta">Anekdoten är skriven av {writers} och inte granskad av en person.</p>\n'
        inner += self.widespread_basis(saying, tested)
        others = sorted(members - {saying}, key=self._variant_key)
        inner += (f"<details>\n<summary>Fler ordspråk med märkningen ({len(others)})</summary>\n"
                  + self.ul([self.variant_html(x) for x in others]) + "</details>\n")
        return f'<section class="widespread">\n<h2>{e(WIDESPREAD_LABEL)}</h2>\n{inner}</section>\n'

    def widespread_basis(self, saying: Node, tested: Node) -> str:
        """What the mark rests on: our verdict on the tested saying."""
        g, v = self.g, self.v
        ours = sorted((x for x in verdicts_of(g, tested, self.base) if self.is_ours(x)), key=str)[0]
        externals = sorted((d for d in g.objects(ours, PROV.wasDerivedFrom) if (d, RDF.type, v.Verdict) in g),
                           key=self._verdict_order)
        sources = {s for d in externals for s in g.objects(d, v.verdictSource)}
        words = self.wording(ours)
        which = ("Det är det här ordspråket vi har bedömt." if saying == tested
                 else f"Märkningen bygger på vår bedömning av en annan variant: {self.link(tested)}.")
        out = f"<p>{which}</p>\n" + self.dl([("I korthet", e(words["today_summary"]))] if words else [
            ("Testbart", " ".join(text(x) for x in _swedish(g, tested, v.testableClaim))),
            ("Vår analys", " ".join(text(c) for c in _swedish(g, ours, v.hasTruthComment))),
            ("Osäkerhet", " ".join(text(u) for u in _swedish(g, ours, v.uncertainty))),
            ("Grund", ", ".join(self.label(b) for b in _sorted_nodes(g.objects(ours, v.hasBasis)))),
        ])
        if (ours, v.hasBasis, URIRef(self.base + "basis/own-test")) not in g:
            out += f"<p>{e(NO_OWN_TEST)}</p>\n"
        elif test := self.test_link(ours):
            out += f"<p>Vår prövning: {test}.</p>\n"
        tiers = {g.value(d, v.hasTier) for d in externals}
        if tiers == {URIRef(self.base + "tier/t3")}:
            out += f"<p><strong>{e(LOW_TRUST_ONLY)}</strong></p>\n"
        if sources:  # a verdict from our own test alone has none: its test is linked above
            out += "<p>Källor till bedömningen:</p>\n" + self.sources_list(sources)
        return out

    def attestation_html(self, att: Node) -> str:
        g, v = self.g, self.v
        original = sorted((o for o in g.objects(att, v.originalText) if isinstance(o, Literal)), key=str)
        quote_html = "".join(f"<blockquote><p>{text(o)}</p></blockquote>\n" for o in original)
        rows = [
            ("Ställe", ", ".join(text(x) for x in sorted(g.objects(att, v.locator), key=str))),
            ("År", ", ".join(e(x) for x in sorted(g.objects(att, v.attestedDate), key=str))),
            ("Svensk översättning", " ".join(text(s) for s in _swedish(g, att, v.swedishText))),
            ("Översatt av", self.agents(att, v.translatedBy)),
            ("Översättningen granskad av", self.agents(att, v.translationCheckedBy)),
            ("Licens", self.licences(att)),
            ("Sidbild", external_link(scan, "visa sidan") if (scan := g.value(att, v.hasScan)) is not None else ""),
        ]
        return quote_html + self.dl(rows) + self.sources_list(g.objects(att, v.hasSource))

    def saying_sources(self, saying: Node) -> str:
        """Each attestation with its source, then any primary source that no attestation
        shows, so that no source is told twice."""
        g, v = self.g, self.v
        attestations = self.attestations_by_date(saying)
        shown = {s for a in attestations for s in g.objects(a, v.hasSource)}
        rest = set(g.objects(saying, v.hasPrimarySource)) - shown
        return self.ul([self.attestation_html(a) for a in attestations]) + self.sources_list(rest)

    def calendar_day(self, saying: Node) -> str:
        """The old Swedish day name and the modern date, such as "Sjusovaredagen, 27 juli"
        (FR-CNT-07). A movable feast has a day name and no date, and shows the name alone
        ("Påskdagen")."""
        day = self.g.value(saying, self.v.calendarDay)
        if day is None:
            return e(", ".join(str(n) for n in _swedish(self.g, saying, self.v.dayName)))
        m = re.fullmatch(r"--(\d{2})-(\d{2})", str(day))
        date = f"{int(m.group(2))} {MONTHS[int(m.group(1)) - 1]}" if m and 1 <= int(m.group(1)) <= 12 else str(day)
        names = [str(n) for n in _swedish(self.g, saying, self.v.dayName)]
        return e(", ".join(names + [date]))

    def observable(self, saying: Node) -> str:
        """Whether the saying can be checked outdoors by looking (FR-CNT-06)."""
        value = self.g.value(saying, self.v.observable)
        if value is None:
            return ""
        if value.toPython() is True:
            return "ja, det kan prövas genom att titta ute"
        return "nej"

    def review(self, saying: Node) -> str:
        """The A-08 marker: machine-extracted, and whether a person has reviewed it."""
        g, v = self.g, self.v
        extracted = self.agents(saying, v.extractedBy)
        reviewed = self.agents(saying, v.reviewedBy)
        if reviewed:
            return (f"utdraget maskinellt av {extracted}, granskat av {reviewed}" if extracted
                    else f"granskat av {reviewed}")
        if extracted:
            return f"utdraget maskinellt av {extracted}, ännu inte granskat av en person"
        return ""

    def correction_note(self, saying: Node) -> str:
        """Says that the wording is repaired, so that it is not read as the source's own."""
        by = self.agents(saying, self.v.textCorrectedBy)
        return f"rättad av {by}; den ursprungliga står under Källa. Ännu inte granskad av en person." if by else ""

    def translation_note(self, saying: Node) -> str:
        """Who translated the saying's wording into Swedish, and whether a person has
        checked it (story 3.2)."""
        g, v = self.g, self.v
        if not _swedish(g, saying, v.swedishText):
            return ""
        by = self.agents(saying, v.translatedBy)
        checked = self.agents(saying, v.translationCheckedBy)
        note = f"översatt till svenska av {by}" if by else "översatt till svenska"
        return note + (f", granskad av {checked}" if checked else ", ännu inte granskad av en person")

    def modern(self, saying: Node, fold: bool = False) -> str:
        """The saying in modern Swedish, its old words and its explanation (story 3.10), each
        part shown only where there is one, with who wrote them and whether a person checked.
        With ``fold`` the explanation waits behind a click, so that the start page stays
        bite-sized (NFR-UX-02)."""
        g, v = self.g, self.v
        out, writers, checkers, unchecked = "", set(), set(), False
        for pred, by, checked, label in (
                (v.modernText, v.modernTextBy, v.modernTextCheckedBy, "På dagens svenska: "),
                (v.wordNote, v.wordNoteBy, v.wordNoteCheckedBy, ""),
                (v.explanationText, v.explanationBy, v.explanationCheckedBy, "Förklaring: ")):
            values = _swedish(g, saying, pred)
            if not values:
                continue
            if fold and pred == v.explanationText:
                out += "".join(f'<details class="explanation">\n<summary>Förklaring</summary>\n<p>{text(t)}</p>\n</details>\n'
                               for t in values)
            else:
                out += "".join(f"<p>{label}{text(t)}</p>\n" for t in values)
            writers |= set(g.objects(saying, by))
            found = set(g.objects(saying, checked))
            checkers |= found
            unchecked = unchecked or not found
        if not out:
            return ""
        note = f"Skrivet av {', '.join(self.label(a) for a in _sorted_nodes(writers))}, " + (
            "ännu inte granskat av en person." if unchecked
            else f"granskat av {', '.join(self.label(a) for a in _sorted_nodes(checkers))}.")
        if str(g.value(saying, v.explanationIsInterpretation)).lower() == "true":
            note += " Förklaringen är vår tolkning."
        return f'<div class="modern">\n{out}<p class="meta">{note}</p>\n</div>\n'

    def attestations_by_date(self, saying: Node) -> list[Node]:
        """The saying's attestations, oldest first; those without a year last (FR-CNT-05)."""
        def key(att: Node) -> tuple:
            years = sorted(str(y) for y in self.g.objects(att, self.v.attestedDate))
            return (0, years[0], str(att)) if years else (1, "", str(att))
        return sorted(set(self.g.subjects(self.v.attests, saying)), key=key)

    def _variant_key(self, node: Node) -> tuple:
        """Swedish first, then by language name and wording."""
        lit = _pick(self.g, node, self.v.hasText)
        lang = (lit.language or "") if lit is not None else ""
        return (lang != "sv", language_name(lang), str(lit or ""), str(node))

    def variants(self, saying: Node) -> str:
        """The saying's variants (FR-CNT-04): for each of its motifs, the motif's Swedish
        label and kind, the other sayings of that motif (story 3.2) and the sayings of any
        motif that contradicts it (story 3.6); then any sayings linked by :variantOf that no
        motif already shows. Last, for each parent motif the saying belongs to, directly or
        through one of its motifs, the family: the parent's other motifs and sayings (story 3.8)."""
        g, v = self.g, self.v
        blocks, shown = [], {saying}
        motifs = sorted(g.objects(saying, v.hasMotif), key=lambda m: (self.label(m), str(m)))
        families: set[Node] = set()
        for motif in motifs:
            if is_parent_motif(motif):
                families.add(motif)
                continue
            families |= parent_motifs(g, motif, self.base)
            others = self.motif_sayings(motif, saying)
            opposed = self.contradictions(motif, saying)
            if others or opposed:
                shown |= set(others)
                blocks.append(f'<p class="motif">Motiv: {self.motif_html(motif)}</p>\n'
                              + self.ul([self.variant_html(x) for x in others]) + opposed)
        for parent in sorted(families, key=lambda m: (self.label(m), str(m))):
            blocks.append(self.family(parent, saying, set(motifs), shown))
        plain = sorted((x for x in variants_of(g, saying, self.base) if x in self.saying_set and x not in shown),
                       key=self._variant_key)
        if plain:
            blocks.append(self.ul([self.variant_html(x) for x in plain]))
        return self.section("Varianter", "".join(blocks))

    def family(self, parent: Node, saying: Node, own: set[Node], shown: set[Node]) -> str:
        """A parent motif's family (story 3.8): its label and kind, then each child motif other
        than the saying's own with its sayings, then the sayings linked to the parent directly.
        Leaves out sayings already in ``shown`` and adds the ones it lists."""
        out = f'<p class="family">Samma idé: {self.motif_html(parent)}</p>\n'
        for child in sorted(child_motifs(self.g, parent, self.base) - own, key=lambda m: (self.label(m), str(m))):
            sayings = [x for x in self.motif_sayings(child, saying) if x not in shown]
            if sayings:
                shown |= set(sayings)
                out += f'<p class="motif">Motiv: {self.motif_html(child)}</p>\n' + self.ul([self.variant_html(x) for x in sayings])
        direct = [x for x in self.motif_sayings(parent, saying) if x not in shown]
        if direct:
            shown |= set(direct)
            out += '<p class="motif">Fler ordspråk med samma idé</p>\n' + self.ul([self.variant_html(x) for x in direct])
        return out

    def motif_sayings(self, motif: Node, saying: Node) -> list[Node]:
        """The motif's sayings other than ``saying``, Swedish first."""
        return sorted((x for x in self.g.subjects(self.v.hasMotif, motif) if x in self.saying_set and x != saying),
                      key=self._variant_key)

    def motif_html(self, motif: Node) -> str:
        """The motif's Swedish label and, when it has one, its kind."""
        kind = self.g.value(motif, self.v.hasMotifKind)
        return self.label(motif) + (f' <span class="meta">({self.label(kind)})</span>' if kind is not None else "")

    def contradictions(self, motif: Node, saying: Node) -> str:
        """The motifs that contradict ``motif`` (story 3.6), each with links to its sayings."""
        out = ""
        for other in sorted(contradicting_motifs(self.g, motif, self.base), key=lambda m: (self.label(m), str(m))):
            sayings = self.motif_sayings(other, saying)
            if sayings:
                out += (f'<p class="contradicts">Andra sade tvärtom: {self.motif_html(other)}</p>\n'
                        + self.ul([self.variant_html(x) for x in sayings]))
        return out

    def variant_html(self, node: Node) -> str:
        """A variant: its original wording (linked), its language and its Swedish translation."""
        g, v = self.g, self.v
        langs = sorted({t.language for t in g.objects(node, v.hasText) if isinstance(t, Literal) and t.language})
        meta = f' <span class="meta">({e(", ".join(language_name(x) for x in langs))})</span>' if langs else ""
        sv = "".join(f'<br>\n<span class="translation">{text(t)}</span>' for t in _swedish(g, node, v.swedishText))
        return self.link(node) + meta + sv

    def report(self, path: str) -> str:
        """How to report an error in a saying: a mail link, the same mail in Gmail's web page
        (a ``mailto:`` link does nothing for many who read mail in a browser), and the text to
        copy into any other mail. The site itself sends nothing."""
        message = "\n".join((
            f"Ordspråk: {self.base}{path}", "",
            "Sätt ett kryss:",
            "[ ] Översättningen är fel",
            "[ ] Förklaringen är fel",
            "[ ] Något verkar konstigt med bedömningen",
            "[ ] Annat", "",
            "Beskriv gärna:", ""))
        subject = f"Rapport: /{path}"
        su, body = quote(subject, safe=""), quote(message.replace("\n", "\r\n"), safe="")
        mail = f"mailto:{self.config.email}?subject={su}&body={body}"
        gmail = (f"https://mail.google.com/mail/?view=cm&fs=1&to={quote(self.config.email, safe='@')}"
                 f"&su={su}&body={body}")
        return self.section("Rapportera ett fel", (
            f'<p class="report"><a href="{e(mail)}">Skicka med e-post</a> · '
            f'<a href="{e(gmail)}" target="_blank" rel="noopener noreferrer">Skicka med Gmail</a></p>\n'
            "<details>\n<summary>Annan webbmejl? Kopiera texten</summary>\n"
            f"<p>Till: {e(self.config.email)}<br>Ämne: {e(subject)}</p>\n"
            f'<pre class="report-text">{e(message)}</pre>\n</details>\n'))

    def saying_page(self, saying: Node) -> str:
        g, v = self.g, self.v
        path = self.page_path(saying)
        texts = sorted((o for o in g.objects(saying, v.hasText) if isinstance(o, Literal)), key=str)
        langs = sorted({t.language for t in texts if t.language})
        h1 = "<br>\n".join(text(t) for t in texts)
        testability = ", ".join(self.label(c) for c in _sorted_nodes(g.objects(saying, v.hasTestabilityClass)))
        translation = "".join(f'<p class="translation">{text(t)}</p>\n' for t in _swedish(g, saying, v.swedishText))
        body = f"<p class=\"kind\">Ordspråk</p>\n<h1>{h1}</h1>\n{translation}{self.modern(saying)}{about.saying_picture(self, saying)}{self.pictures(saying)}" + self.dl([
            ("Kommentar", " ".join(text(c) for c in g.objects(saying, v.hasSayingComment))),
            ("Språk", ", ".join(e(language_name(x)) for x in langs)),
            ("Avskriften", self.correction_note(saying)),
            ("Översättning", self.translation_note(saying)),
            ("Dag", self.calendar_day(saying)),
            ("Ämnen", self.topics(saying)),
            ("Observerbart", self.observable(saying)),
            ("Testbarhet", testability),
            ("Licens för texten", self.licences(saying)),
            ("Granskning", self.review(saying)),
        ])
        body += self.fold_all(self.widespread(saying)
                              + self.verdicts_section(saying)
                              + self.section("Hur det kan testas", self.test_methods(saying))
                              + self.section("Källa", self.saying_sources(saying))
                              + self.climate_contexts(saying)
                              + self.variants(saying)
                              + self.related(saying)
                              + self.report(path))
        return self.page(path, f"{self.title_plain(saying)} – {SITE_NAME}", body)

    # event pages (FR-WEB-03)

    def pictures(self, node: Node) -> str:
        """An event's or a saying's pictures, each with its caption, maker, licence and file page
        (story 6.5; on sayings, one for the saint and one for the plant it names)."""
        g, v = self.g, self.v
        out = ""
        for picture in _sorted_nodes(g.objects(node, v.hasPicture)):
            alt = " ".join(str(t) for t in _swedish(g, picture, v.altText))
            caption = " ".join(text(t) for t in _swedish(g, picture, v.hasText))
            maker = ", ".join(text(t) for t in sorted(g.objects(picture, DCTERMS.creator), key=str))
            pages = "".join(f" · {external_link(url, 'källa')}" for url in _sorted_nodes(g.objects(picture, DCTERMS.source)))
            credit = f"Bild: {maker or 'okänd upphovsperson'} · {self.licences(picture)}{pages}"
            out += (f'<figure class="event-picture"><img src="/bild/{e(str(g.value(picture, v.fileName)))}" alt="{e(alt)}">\n'
                    f'<figcaption>{caption}<span class="meta">{credit}</span></figcaption></figure>\n')
        return out

    def event_page(self, event: Node) -> str:
        g, v = self.g, self.v
        path = self.page_path(event)
        name = _swedish(g, event, RDFS.label)
        h1 = text(name[0]) if name else self.label(event)
        precision = g.value(event, v.hasDatePrecision)
        precision_local = str(precision).rstrip("/").rsplit("/", 1)[-1] if precision is not None else None
        dates = sorted(str(d) for d in g.objects(event, v.hasDate))
        calendar = g.value(event, v.hasCalendar)
        source_date = " ".join(text(x) for x in _swedish(g, event, v.sourceDate))
        story = "".join(f'<p class="story">{text(t)}</p>\n' for t in _swedish(g, event, v.hasText))
        body = f"<p class=\"kind\">Händelse</p>\n<h1>{h1}</h1>\n{self.pictures(event)}{story}" + self.dl([
            ("Datum", ", ".join(e(event_date(d, precision_local))
                                # a calendar note says nothing about a date before year 1
                                + ("" if d.startswith("-") else " (gregorianska kalendern)") for d in dates)),
            ("Precision", self.label(precision) if precision is not None else ""),
            ("Datum i källorna", source_date),
            ("Källornas kalender", self.label(calendar) if calendar is not None else ""),
            ("Belagt genom", ", ".join(self.label(x) for x in _sorted_nodes(g.objects(event, v.hasEvidenceType)))),
            ("Ämnen", self.topics(event)),
        ])
        body += self.weather_claims(event)
        body += self.folded("Källor", self.sources_list(g.objects(event, DCTERMS.source)))
        body += self.climate_contexts(event, fold=True)
        body += self.event_related(event)
        plain = str(name[0]) if name else self.title_plain(event)
        return self.page(path, f"{plain} – {SITE_NAME}", body)

    # the start page (story 7.3)

    def answer(self, saying: Node) -> str:
        """What the reveal shows, in one step: our verdict, else each external one with
        its source and trust level (FR-TST-04), and the way to Ordagrant and Testbart (FR-TST-05). An untested
        saying says so, with any assessed variant and any way it could be tested."""
        g, v = self.g, self.v
        href = "/" + e(self.page_path(saying))
        verdicts = sorted(verdicts_of(g, saying, self.base), key=self._verdict_order)
        if not verdicts:
            methods = " ".join(text(d) for m in _sorted_nodes(g.objects(saying, v.hasPossibleTestMethod))
                               for d in _swedish(g, m, v.hasDescription))
            return (f"<p>{UNTESTED}</p>\n" + self.assessed_variants(saying)
                    + (f"<p>Så kan det prövas: {methods}</p>\n" if methods else "")
                    + f'<p><a href="{href}">Mer om ordspråket och källan</a></p>\n')
        # Ours when we have one; the others are on the saying's page.
        lines = []
        for verdict in [x for x in verdicts if self.is_ours(x)] or verdicts:
            value = g.value(verdict, v.hasVerdictValue)
            value_html = self.label(value) if value is not None else "Bedömning"
            conditions = [("Villkor", " ".join(text(c) for c in _swedish(g, verdict, v.hasCondition)))]
            if self.is_ours(verdict):
                words = self.wording(verdict)
                doubt = (("I korthet", e(" ".join(x for x in (words["today_summary"], words.get("proxy")) if x)))
                          if words else
                         ("Osäkerhet", " ".join(text(u) for u in _swedish(g, verdict, v.uncertainty))))
                lines.append(self.our_heading(verdict, value_html) + self.dl(conditions + [
                    doubt,
                    ("Granskning", self.review_status(verdict)),
                ]))
            else:
                by = self.agents(verdict, PROV.wasAttributedTo)
                tier = g.value(verdict, v.hasTier)
                sources = _sorted_nodes(g.objects(verdict, v.verdictSource))
                lines.append(f"<p><strong>{value_html}</strong>" + (f" – källa: {by}" if sources and by else "") + "</p>\n"
                             + self.dl(conditions + [("Källans trovärdighet", self.label(tier) if tier is not None else "")])
                             + "".join(self.source_html(s) for s in sources))
        claims = _swedish(g, saying, v.literalClaim) + _swedish(g, saying, v.testableClaim)
        plain = any(self.is_ours(x) and self.wording(x) for x in verdicts)
        link = (f'<a href="{href}#ordagrant">{"Så prövade vi" if plain else "Ordagrant och Testbart"}</a>' if claims
                else f'<a href="{href}">Mer om ordspråket och källan</a>')
        return "".join(lines) + f"<p>{link}</p>\n"

    def daily_saying(self, saying: Node, key: str) -> str:
        """The saying, its translation and our comment, a guess that is kept nowhere
        (NFR-PRIV-01), and the reveal."""
        g, v = self.g, self.v
        wordings = sorted((o for o in g.objects(saying, v.hasText) if isinstance(o, Literal)), key=str)
        out = f'<p class="daily-saying">{"<br>".join(text(t) for t in wordings)}</p>\n'
        if translations := _swedish(g, saying, v.swedishText):
            languages = ", ".join(language_name(x) for x in sorted({t.language for t in wordings if t.language}))
            note = "; ".join(x for x in (languages, self.translation_note(saying)) if x)
            out += "".join(f'<p class="translation">{text(t)}</p>\n' for t in translations)
            out += f'<p class="meta">({note})</p>\n'
        out += "".join(f'<p class="comment">{text(c)}</p>\n' for c in _swedish(g, saying, v.hasSayingComment))
        out += self.modern(saying, fold=True)
        choices = "".join(f'<label><input type="radio" name="gissning-{e(key)}" autocomplete="off"> {e(x)}</label>\n'
                          for x in GUESSES)
        return (out + f'<fieldset class="guess">\n<legend>Vad tror du?</legend>\n{choices}</fieldset>\n'
                + f'<details class="reveal">\n<summary>Visa svaret</summary>\n{self.answer(saying)}'
                + self.saying_credit(saying) + "</details>\n")

    def saying_credit(self, saying: Node) -> str:
        """The wording's source and licence, for the start page (NFR-LIC-01, story 8.2)."""
        return ('<p class="meta">Källa till ordspråket:</p>\n'
                + self.sources_list(self.g.objects(saying, self.v.hasPrimarySource))
                + self.dl([("Licens för texten", self.licences(saying))]))

    def daily_event(self, event: Node) -> str:
        """The history item, with its date at its own precision (FR-WEB-02)."""
        g, v = self.g, self.v
        precision = g.value(event, v.hasDatePrecision)
        local = str(precision).rstrip("/").rsplit("/", 1)[-1] if precision is not None else None
        dates = ", ".join(e(event_date(d, local)) for d in sorted(str(d) for d in g.objects(event, v.hasDate)))
        story = "".join(f"<p>{text(t)}</p>\n" for t in _swedish(g, event, v.hasText))
        return ('<div class="history">\n<h2>Väderhistoria</h2>\n'
                f'<p>{self.link(event)} <span class="meta">({dates})</span></p>\n{story}'
                + '<details class="sources">\n<summary>Källor</summary>\n'
                + self.sources_list(g.objects(event, DCTERMS.source)) + "</details>\n</div>\n")

    def diary_blocks(self) -> str:
        """Årstafrun's weather notes, one hidden block for every calendar date (story 7.9),
        so that fallback days have them too; ``today.js`` shows one. Nothing without the
        dataset in the graph."""
        g, v = self.g, self.v
        dataset = URIRef(f"{self.base}dataset/{diary.DATASET_SLUG}")
        paths = [p for d in g.objects(dataset, URIRef(_DCAT + "distribution")) for p in g.objects(d, v.localPath)]
        if not paths:
            return ""
        path = REPO_ROOT / str(paths[0])
        if not path.is_file():
            raise SiteError(f"{path}: the file of dataset:{diary.DATASET_SLUG} is not there")
        database = external_link(g.value(dataset, URIRef(_DCAT + "landingPage")), text(_pick(g, dataset, DCTERMS.title)))
        credit = (f"Ur {database} (Stockholms universitet), ordagrant som databasen återger dem, "
                  f"med nutida stavning. Licens: {self.licences(dataset)}.")
        blocks = []
        for month_day, notes in diary.notes_by_date(path).items():
            if len(notes) < 2:
                print(f"warning: only {len(notes)} diary note(s) for {month_day}", file=sys.stderr)
            if not notes:
                continue
            on = f"{int(month_day[3:])} {MONTHS[int(month_day[:2]) - 1]}"
            items = self.ul([f"<strong>{n.year}:</strong> <q>{e(n.text)}</q>" for n in notes])
            blocks.append(f'<div class="diary" data-diary="{month_day}" hidden>\n<h2 class="page-heading">Dagens väder</h2>\n'
                          '<details class="fold">\n<summary><h3>Ur Årstafruns dagbok</h3></summary>\n'
                          f"<p>Vad Märta Helena Reenstierna på Årsta noterade om vädret den {on}:</p>\n"
                          f'{items}<p class="meta">{credit}</p>\n</details>\n</div>\n')
        return "".join(blocks)

    def scheduled_days(self) -> list[tuple[str, Node, Node | None]]:
        """(date, saying, event) of every stored slot, by date."""
        g, v = self.g, self.v
        return sorted(((str(on), g.value(slot, v.scheduledSaying), g.value(slot, v.scheduledEvent))
                       for slot, on in g.subject_objects(v.scheduledOn)), key=lambda x: x[0])

    def home_page(self) -> str:
        """Every stored day and the fallback days, all hidden: ``today.js`` shows one. The
        build never depends on today's date (NFR-DUR-01)."""
        blocks = []
        for on, saying, event in self.scheduled_days():
            blocks.append(f'<article class="daily" data-day="{e(on)}" hidden>\n'
                          f'<p class="kind">{e(swedish_date(on))}</p>\n' + self.daily_saying(saying, on)
                          + (self.daily_event(event) if event is not None else "") + "</article>\n")
        for number, saying in enumerate(fallback_sayings(self.g, self.base, self.graph_dir)):
            blocks.append(f'<article class="daily" data-fallback="{number}" hidden>\n'
                          + self.daily_saying(saying, f"reserv-{number}") + "</article>\n")
        body = (
            "<h1>Dagens ordspråk</h1>\n"
            '<noscript><p>Dagens ordspråk väljs med ett litet skript, som är avstängt i din webbläsare. '
            'Se <a href="/alla">alla ordspråk</a> eller <a href="/historia">väderhistorien</a>.</p></noscript>\n'
            + "".join(blocks)
            # weather.js fills this and moves it under the shown "Dagens väder" heading.
            + '<div id="vader" class="weather" hidden></div>\n'
            + self.diary_blocks()
            + '<script src="/today.js" defer></script>\n'
            + '<script src="/weather.js" defer></script>\n'
        )
        return self.page("", SITE_NAME, body, csp=CSP + "; connect-src 'self'")

    # everything, about and 404

    def all_page(self) -> str:
        panel, lines = self.filtered_sayings()
        body = (
            "<h1>Alla ordspråk</h1>\n"
            "<p>Väderspråk och bondepraktika prövade mot källor och mätningar. Sajten byggs upp "
            'steg för steg. Väder som ändrade historien finns under <a href="/historia">Väderhistoria</a>.</p>\n'
            + self.section("Ordspråk", (TRANSLATIONS_NOTE if 'class="translation"' in lines else "") + panel + lines)
            + '<script src="/filter.js" defer></script>\n'
        )
        return self.page("alla", f"Alla ordspråk – {SITE_NAME}", body)

    def history_page(self) -> str:
        """Every event on one timeline, oldest first (story 6.3). Each entry carries what it
        can be filtered on as ``data-`` attributes; ``events.js`` shows the filter panel,
        which is hidden without it."""
        g, v = self.g, self.v
        entries, all_years = [], set()
        for ev in self.events:
            precision = g.value(ev, v.hasDatePrecision)
            local = str(precision).rstrip("/").rsplit("/", 1)[-1] if precision is not None else None
            dates = sorted(str(d) for d in g.objects(ev, v.hasDate))
            months: set[int] = set()
            years: set[int] = set()
            for value in dates:
                found_years, found_months = event_span(value)
                years.update(found_years)
                months.update(found_months)
            # A long range would flood the year list: offer only its first and last year.
            all_years |= years if len(years) <= LONG_RANGE else {min(years), max(years)}
            story = " ".join(str(t) for t in _swedish(g, ev, v.hasText))
            attrs = [("m", " ".join(f"{m:02d}" for m in sorted(months))),
                     ("y", " ".join(str(y) for y in sorted(years))),
                     ("x", story)]
            data = "".join(f' data-{key}="{e(value)}"' for key, value in attrs if value)
            shown = ", ".join(e(event_date(d, local)) for d in dates)
            entries.append(((min(map(event_start, dates), default=(0, 0, 0)), self.page_path(ev)),
                            f'<li{data}><span class="when">{shown}</span>{self.link(ev)}</li>\n'))

        def select(key: str, heading: str, choices: list[tuple[str, str]]) -> str:
            found = "".join(f'<option value="{e(value)}">{e(shown)}</option>\n' for value, shown in choices)
            return (f'<p><label for="events-{key}">{e(heading)}</label>\n<select id="events-{key}">\n'
                    f'<option value="">Alla</option>\n{found}</select></p>\n')

        panel = (
            '<div id="events-filter" class="filter" hidden>\n'
            '<div class="filter-fields">\n'
            '<p><label for="events-q">Sök i rubrik och text</label>\n'
            '<input type="search" id="events-q"></p>\n'
            + select("m", "Månad", [(f"{i:02d}", name) for i, name in enumerate(MONTHS, 1)])
            + select("y", "År", [(str(y), year_name(y)) for y in sorted(all_years)])
            + "</div>\n"
            '<p class="meta">En händelse som bara är daterad till år visas inte när en månad är vald. '
            'En händelse som är daterad till en årstid visas för årstidens månader.</p>\n'
            '<p><button type="button" id="events-clear">Rensa</button></p>\n'
            '<p id="events-count" role="status"></p>\n</div>\n'
        )
        listed = "".join(entry for _, entry in sorted(entries))
        body = (
            "<h1>Väderhistoria</h1>\n"
            "<p>Väder som ändrade historien, i tidsordning med det äldsta först.</p>\n"
            + (panel + f'<ol id="events" class="timeline">\n{listed}</ol>\n' if listed else "")
            + further_reading()
            + '<script src="/events.js" defer></script>\n'
        )
        return self.page("historia", f"Väderhistoria – {SITE_NAME}", body)

    def filtered_sayings(self) -> tuple[str, str]:
        """The filter panel and the list of every saying on "Alla ordspråk". Each line carries
        what it can be filtered on as ``data-`` attributes; ``filter.js`` shows the panel,
        which is hidden without it, and hides the lines that do not match."""
        g, v = self.g, self.v
        sources_of: dict[Node, set[Node]] = {}
        for att, saying in g.subject_objects(v.attests):
            sources_of.setdefault(saying, set()).update(g.objects(att, v.hasSource))
        facets = []  # per saying: the values it has, by filter
        for s in self.sayings:
            wordings = sorted(o for o in g.objects(s, v.hasText) if isinstance(o, Literal))
            day = g.value(s, v.calendarDay)
            shown = _pick(g, s, v.hasText)
            facets.append({
                "t": {str(t) for t in g.objects(s, v.hasTopic)},
                "d": str(day)[2:].replace("-", "") if day is not None else "",
                "n": {str(n) for n in _swedish(g, s, v.dayName) if not is_weekday(str(n))},
                "k": sources_of.get(s, set()) | set(g.objects(s, v.hasPrimarySource)),
                "l": {t.language for t in wordings if t.language},
                # The link shows one wording; search the others too.
                "x": " ".join(str(t) for t in [*(w for w in wordings if w != shown), *_swedish(g, s, v.modernText)]),
            })

        def options(key: str, name) -> tuple[list[tuple[int, str, int]], dict]:
            """(number, name, count) of every value of filter ``key``, by name, and the
            number of each value."""
            counts: dict = {}
            for f in facets:
                for value in f[key]:
                    counts[value] = counts.get(value, 0) + 1
            ordered = sorted(counts, key=lambda x: (_swedish_order(name(x)), str(x)))
            return ([(i, name(x), counts[x]) for i, x in enumerate(ordered)],
                    {x: i for i, x in enumerate(ordered)})

        def source_name(source: Node) -> str:
            lit = _pick(g, source, SKOS.prefLabel, RDFS.label, v.hasTitle)
            return str(lit) if lit is not None else str(source).rsplit("/", 1)[-1]

        topics, topic_number = options("t", lambda t: TOPIC_LABELS.get(t, t))
        names, name_number = options("n", str)
        sources, source_number = options("k", source_name)
        # Languages keep their code as the value: two codes may share a Swedish name.
        languages, language_number = options("l", language_name)
        language_choices = [(code, f"{name} ({n})")
                            for (_, name, n), code in zip(languages, language_number)]

        lines = []
        for s, f in zip(self.sayings, facets):
            attrs = [("t", " ".join(str(i) for i in sorted(topic_number[x] for x in f["t"]))),
                     ("d", f["d"]),
                     ("n", " ".join(str(i) for i in sorted(name_number[x] for x in f["n"]))),
                     ("k", " ".join(str(i) for i in sorted(source_number[x] for x in f["k"]))),
                     ("l", " ".join(sorted(f["l"]))),
                     ("x", f["x"])]
            data = "".join(f' data-{key}="{e(value)}"' for key, value in attrs if value)
            meta = e(", ".join(language_name(x) for x in sorted(f["l"])))
            translation = "".join(f'<span class="translation">{text(t)}</span>'
                                  for t in _swedish(g, s, v.swedishText))
            lines.append(f'<li{data}>{self.link(s)} <span class="meta">({meta})</span>{translation}</li>\n')

        def select(key: str, heading: str, choices: list[tuple[str, str]]) -> str:
            found = "".join(f'<option value="{e(value)}">{e(shown)}</option>\n' for value, shown in choices)
            return (f'<p><label for="filter-{key}">{e(heading)}</label>\n<select id="filter-{key}">\n'
                    f'<option value="">Alla</option>\n{found}</select></p>\n')

        boxes = "".join(f'<label><input type="checkbox" name="filter-t" value="{i}"> {e(name)} ({n})</label>\n'
                        for i, name, n in topics)
        panel = (
            '<div id="filter" class="filter" hidden>\n'
            f'<fieldset>\n<legend>Ämne (ett eller flera)</legend>\n{boxes}</fieldset>\n'
            '<div class="filter-fields">\n'
            '<p><label for="filter-q">Sök i ordalydelse och översättning</label>\n'
            '<input type="search" id="filter-q"></p>\n'
            '<p><label for="filter-w">Sökordet ska vara</label>\n<select id="filter-w">\n'
            '<option value="">var som helst i ett ord</option>\n'
            '<option value="word">ett helt ord</option>\n'
            '<option value="start">början av ett ord</option>\n</select></p>\n'
            + select("m", "Månad", [(f"{i:02d}", name) for i, name in enumerate(MONTHS, 1)])
            + select("d", "Dag", [(f"{i:02d}", str(i)) for i in range(1, 32)])
            + select("n", "Helgdag eller namnsdag", [(str(i), f"{name} ({n})") for i, name, n in names])
            + select("k", "Källa", [(str(i), f"{name} ({n})") for i, name, n in sources])
            + select("l", "Språk", language_choices)
            + "</div>\n"
            '<p class="meta">Sökningen gäller både ordalydelsen och den svenska översättningen. '
            'Månad och dag gäller de ordspråk som hör till en bestämd dag.</p>\n'
            '<p><button type="button" id="filter-clear">Rensa</button></p>\n'
            '<p id="filter-count" role="status"></p>\n</div>\n'
        )
        if not lines:
            return "", ""  # no sayings: no panel, and all_page leaves the section out
        return panel, "<ul id=\"sayings\">\n" + "".join(lines) + "</ul>\n"

    def about_page(self) -> str:
        return self.page("om-sajten", f"Om sajten – {SITE_NAME}", about.body(self), kind="about-page")

    def sources_page(self) -> str:
        """Every source and dataset in the graph with its licence (FR-WEB-08)."""
        body = (
            "<h1>Källor</h1>\n"
            "<section>\n<h2>Verk och webbsidor</h2>\n"
            "<p>Alla källor som sajten bygger på, med licens. Texter som inte är fria länkar vi "
            "till och citerar bara kort, med källa.</p>\n"
            + self.ul([self.source_html(s, uses=True) for s in self.sorted_sources(self.sources)])
            + "</section>\n"
            + self.datasets()
        )
        return self.page("kallor", f"Källor – {SITE_NAME}", body)

    def datasets(self) -> str:
        """Every dataset in the graph with its publisher, licences, credit and what we did
        with it (FR-WEB-08, NFR-LIC-03)."""
        g, v = self.g, self.v
        found = _sorted_nodes(g.subjects(RDF.type, URIRef(_DCAT + "Dataset")))
        items = []
        for node in sorted(found, key=lambda n: (str(_pick(g, n, DCTERMS.title) or n).casefold(), str(n))):
            title = _pick(g, node, DCTERMS.title)
            heading = text(title) if title is not None else self.label(node)
            # A derived table's landing page is its own IRI, which has no page: no link.
            pages = [p for p in _sorted_nodes(g.objects(node, URIRef(_DCAT + "landingPage")))
                     if not str(p).startswith(self.base)]
            if pages:
                heading = external_link(pages[0], heading)
            items.append(f"<p><cite>{heading}</cite></p>\n" + self.dl([
                ("Licens", self.licences(node) or "<strong>Licens saknas</strong>"),
                ("Utgivare", self.agents(node, DCTERMS.publisher)),
                ("Erkännande", " ".join(text(c) for c in _swedish(g, node, v.creditText))),
                ("Bearbetning", " ".join(text(n) for n in _swedish(g, node, v.processingNote))),
            ]))
        return self.section("Datasamlingar", self.ul(items))

    def precedent(self) -> str:
        """The acknowledgement of SMHI's Kuriosa om väder (FR-WEB-08). The citation, link
        and licence come from its source node in the graph; without it, nothing is shown."""
        source = URIRef(self.base + PRECEDENT_SOURCE)
        if source not in self.sources:
            return ""
        return self.section("Förebild", (
            "<p><a href=\"https://www.smhi.se/\" rel=\"noreferrer\">SMHI</a>:s artikelserie nedan prövar några kända väderspråk mot SMHI:s mätningar och "
            "är en förebild för den här sajten. Vi bygger vidare på den med egna analyser och "
            "hänvisar till SMHI; vi kopierar inte SMHI:s texter eller bilder.</p>\n"
            + self.source_html(source)
        ))

    def _source_sort(self, source: Node) -> str:
        lit = _pick(self.g, source, self.v.hasTitle, RDFS.label)
        return str(lit).casefold() if lit is not None else str(source)

    def not_found_page(self) -> str:
        body = ("<h1>Sidan finns inte</h1>\n"
                '<p>Adressen leder inte till någon sida. Börja på <a href="/">startsidan</a>.</p>\n')
        return self.page("", f"Sidan finns inte – {SITE_NAME}", body, canonical=False)

    def pages(self) -> dict[str, bytes]:
        """Every output file, by its path under the output directory."""
        out: dict[str, str] = {
            "index.html": self.home_page(),
            "alla/index.html": self.all_page(),
            "historia/index.html": self.history_page(),
            "om-sajten/index.html": self.about_page(),
            "kallor/index.html": self.sources_page(),
            "404.html": self.not_found_page(),
        }
        for s in self.sayings:
            out[f"{self.page_path(s)}/index.html"] = self.saying_page(s)
        for ev in self.events:
            out[f"{self.page_path(ev)}/index.html"] = self.event_page(ev)
        tested = self.tested()
        for test in sorted(tested):
            out[f"test/{test}/index.html"] = self.test_page(test)
        files = {path: content.encode("utf-8") for path, content in out.items()}
        # The derived tables the test pages offer, at the path their access URL names.
        for result, _, _ in tested.values():
            for table in self.g.objects(result, PROV.wasDerivedFrom):
                if self.g.value(table, PROV.wasDerivedFrom) is None:
                    continue
                for path in self.table_paths(table):
                    files[path] = (REPO_ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        files["site.css"] = CSS_FILE.read_bytes().replace(b"\r\n", b"\n")
        files["today.js"] = SCRIPT_FILE.read_bytes().replace(b"\r\n", b"\n")
        files["filter.js"] = FILTER_FILE.read_bytes().replace(b"\r\n", b"\n")
        files["events.js"] = EVENTS_FILE.read_bytes().replace(b"\r\n", b"\n")
        files["weather.js"] = WEATHER_FILE.read_bytes().replace(b"\r\n", b"\n")
        try:
            files.update(history_files(self.g, self.base))
        except HistoryError as exc:
            raise SiteError(str(exc)) from exc
        files["logo.png"] = LOGO_FILE.read_bytes()
        for picture in sorted(about.PICTURES.glob("*.jpg")):
            files[f"om/{picture.name}"] = picture.read_bytes()
        for name in sorted(str(x) for x in self.g.objects(None, self.v.fileName)):
            path = EVENT_PICTURES / name
            if not path.is_file():
                raise SiteError(f"{path}: the picture named in the graph is not there")
            files[f"bild/{name}"] = path.read_bytes()
        files[MARKER] = b"Built by vaderlore-site; this directory is replaced on every build.\n"
        return dict(sorted(files.items()))


# --- building ----------------------------------------------------------------------------

def render(loaded: LoadedGraph, email: str | None = None, graph_dir: Path = GRAPH_DIR) -> dict[str, bytes]:
    """The site for a graph that has already passed the check."""
    return Site(loaded, Config(loaded.base, email or corrections_email()), graph_dir).pages()


# Windows can refuse a rename for a moment while another program (a virus scanner, the
# search indexer) still holds a file in a freshly written tree: retry briefly.
RENAME_ATTEMPTS = 10
RENAME_DELAY = 0.5  # seconds between attempts


def _rename(src: Path, dst: Path) -> None:
    """``src.rename(dst)``, retried briefly on a permission error."""
    for attempt in range(RENAME_ATTEMPTS):
        try:
            src.rename(dst)
            return
        except PermissionError:
            if attempt == RENAME_ATTEMPTS - 1:
                raise
            time.sleep(RENAME_DELAY)


def write(files: dict[str, bytes], out: Path) -> None:
    """Replace ``out`` with ``files``. ``out`` must be absent, empty or an earlier build.

    The new site is written to a temporary directory next to ``out``; the earlier build is
    moved aside, the new one renamed into place, and only then is the earlier one deleted.
    If the new one cannot be renamed into place (after brief retries), the earlier build
    is put back and ``SiteError`` is raised: ``out`` is never left missing."""
    out = out.resolve()
    if out.exists():
        if not out.is_dir():
            raise SiteError(f"{out} exists and is not a directory")
        if any(out.iterdir()) and not (out / MARKER).is_file():
            raise SiteError(f"{out} is not empty and is not an earlier site build; refusing to replace it")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".{out.name}-", dir=out.parent))
    try:
        for rel, content in files.items():
            path = tmp / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    old = None
    if out.exists():
        old = Path(tempfile.mkdtemp(prefix=f".{out.name}-old-", dir=out.parent))
        old.rmdir()
        try:
            _rename(out, old)
        except OSError as exc:
            shutil.rmtree(tmp, ignore_errors=True)
            raise SiteError(f"could not move the earlier build {out} aside ({exc}); it was kept as it was, "
                            "and no new site was written") from exc
    try:
        _rename(tmp, out)
    except OSError as exc:
        restored = False
        if old is not None:
            try:
                _rename(old, out)
                restored = True
            except OSError:
                pass
        shutil.rmtree(tmp, ignore_errors=True)
        if old is None:
            raise SiteError(f"could not rename the new site into place at {out} ({exc}); no site was written") from exc
        if restored:
            raise SiteError(f"could not rename the new site into place at {out} ({exc}); "
                            "the earlier build was kept") from exc
        raise SiteError(f"could not rename the new site into place at {out} ({exc}), and could not put the "
                        f"earlier build back: it is in {old}") from exc
    if old is not None:
        shutil.rmtree(old, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="vaderlore-site", description=__doc__.splitlines()[0])
    parser.add_argument("graph_dir", nargs="?", default=str(GRAPH_DIR), help="graph directory (default: graph/)")
    parser.add_argument("--shapes", default=None, help="shapes directory (default: GRAPH_DIR/shapes)")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="output directory (default: site/)")
    args = parser.parse_args(argv)

    try:
        loaded = load(args.graph_dir, args.shapes)
    except Exception as exc:
        print(f"FAIL could not load the graph: {exc}")
        return 1
    problems = check_graph(loaded)
    if problems:
        for problem in problems:
            print(problem)
        print(f"{len(problems)} problem(s): the graph fails vaderlore-check, so no site was built")
        return 1
    try:
        files = render(loaded, graph_dir=Path(args.graph_dir))
        write(files, Path(args.out))
    except SiteError as exc:
        print(f"FAIL {exc}")
        return 2
    pages = sum(1 for p in files if p.endswith(".html"))
    print(f"OK: {pages} pages written to {Path(args.out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
