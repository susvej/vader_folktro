"""Import the weather sayings of spike 6 into the graph: ``uv run vaderlore-import``.

Reads ``sayings.jsonl`` (spike 6, one row per attestation; read only) and writes Turtle:

* ``graph/sayings/sv/<id>.ttl``: one file per unique Swedish saying (the spike's
  ``unique_id``), with all its attestations (story 3.1);
* ``graph/sayings/<lang>/<id>.ttl``: the same for every other language (story 3.2), each
  saying with its Swedish translation (``:swedishText``, ``:translatedBy agent:claude``),
  read from ``digests/translations-*.jsonl`` in the spike 6 run folder;
* ``graph/variants/motifs.ttl``: the motifs (story 3.2): one ``:Motif`` with a Swedish
  label per variant group in ``digests/variants-*.jsonl`` (dated sayings, grouped by the
  prediction, image or advice they share) and per motif Gemini made of the other sayings, and one
  ``:hasMotif`` per member saying. Variants of a saying are the other sayings of its
  motif(s). A group may state its motif's kind and the motifs that contradict it (story 3.6);
* ``graph/sources/<source>.ttl``: one file per source the sayings come from;
* ``graph/sayings/sv/import-report.md`` and ``graph/sayings/import-report-other-languages.md``:
  counts per source, the rows left out and why, and the resolution rules used.

Rows taken: not excluded, strand ``saying``, not figurative (weather as metaphor only is
left out). A row from a source that is not cleared (NFR-LIC-04) is skipped and listed in
the report: a Swedish row needs a source vetted for Swedish sayings (spike 1.2 or the
Swedish sources sweep), any other row a source vetted in spike 1.2 or 1.3. A source vetted
for Swedish sayings also clears the other-language quotations printed in it; a source's
``langs``, when set, limits it to the named languages. A row with no year whose source has no publication year to fall back on is
kept, without a year, and listed in the report (plan change log, 2026-12-25).

Every taken saying of every language is written; none is left out for its date or
content (story 3.2 widened the Candlemas tracer to all languages, plan change log
2026-12-25).

A saying's values are resolved from its rows by majority, ties broken stably:

* wording (``:hasText``): the most common normalised text; ties go to the lowest row id.
  That row is the saying's *main row*: its source is ``:hasPrimarySource`` and its
  licence the saying's licence;
* date precision, date, observable flag and theme: the most common value; a tie in the
  precision goes to the more specific one (day, movable, month, season, none), in the
  date to the earliest date, and in the flag and theme to the main row's value;
* class (FR-TST-06): a dated saying (day, movable feast, month or season) is
  historical-data; an undated observable sign is observation; the rest not-testable. A
  saying whose movable day is a weekday counts as undated;
* a saying dated to a fixed day gets ``:calendarDay`` and ``:dayName``, the old almanac
  name from the table in ``vaderlore.daynames`` (FR-CNT-07); a date not in the table
  stops the import. A saying dated to a movable feast whose rows give a fixed month and
  day by majority (e.g. "Jule-Dag", 25 December) is treated as a fixed day: the date wins.
  Otherwise it gets ``:dayName`` only: the majority of its rows' feasts or weekdays, each
  mapped to one name by ``movable_feast``; when none is recognised, or the string names
  several feasts, it gets no day name and is listed in the report.

Every saying is marked ``:extractedBy agent:claude`` with no ``:reviewedBy`` (A-08). The
output is deterministic: the same input gives byte-identical files and the same IDs. A
saying's ID is a slug of the text of its lowest-id row (which rows added later do not
displace) plus a short hash of its ``unique_id``. Files this
importer wrote earlier and no longer writes are removed; other files are never touched.

A non-Swedish saying groups every non-Swedish row of its ``unique_id`` (spike 6 merged a
few Low German and German, or Lombard and Italian, wordings into one); its language is
its main row's. Its translation is looked up by ``unique_id`` and the exact main text:
when none matches, the import stops and names the saying, so a changed main wording never
shows a stale translation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from vaderlore.daynames import day_name, is_weekday, movable_feast
from vaderlore.graph import GRAPH_DIR, REPO_ROOT

RUN_DIR = REPO_ROOT / "_bmad-output" / "initiative-vaderlore-och-historia" / "research" / "content-volume"
DEFAULT_INPUT = RUN_DIR / "sayings.jsonl"
DIGESTS_DIR = RUN_DIR / "digests"
CORPUS_DIR = REPO_ROOT / "corpus"
INPUT_LABEL = "research/content-volume/sayings.jsonl"

# The first line of every file the importer writes: one importer owns them all, so its
# stale-file removal never touches a file it did not write. The Swedish files (story 3.1:
# Swedish sayings, their report and Swedish sources) keep their original header so they
# stay byte-identical; the files story 3.2 added carry GENERATED_32. Both mark a file as
# the importer's.
GENERATED = "# Generated by vaderlore-import (story 3.1). Do not edit by hand: change the importer and re-run it."
GENERATED_32 = ("# Generated by vaderlore-import (stories 3.1 and 3.2). Do not edit by hand: "
                "change the importer and re-run it.")
GENERATED_HEADERS = (GENERATED, GENERATED_32)

PDM = "https://creativecommons.org/publicdomain/mark/1.0/"
CC0 = "http://creativecommons.org/publicdomain/zero/1.0/"
CC_BY_4 = "https://creativecommons.org/licenses/by/4.0/"
CC_BY_25_SE = "https://creativecommons.org/licenses/by/2.5/se/"
CNE = "http://rightsstatements.org/vocab/CNE/1.0/"  # copyright not evaluated
NOC_NC = "http://rightsstatements.org/vocab/NoC-NC/1.0/"  # no copyright, non-commercial use only

TESTABILITY = {"historical": "historical-data", "observation": "observation", "none": "not-testable"}
PRECISION_ORDER = ["day", "movable", "month", "season", "none"]
DATED = {"day", "movable", "month", "season"}

# The spike 6 themes as short English topics (FR-KG-04). Frost, snow, rain, wind and
# drought use the same text as the events' topics, so sayings and events meet on them.
TOPICS = {
    "calendar": "calendar days", "rain": "rain", "wind": "wind", "snow": "snow",
    "frost-cold": "frost", "heat-drought": "drought", "thunder": "thunder",
    "clouds-sky": "clouds and sky", "sun-moon-stars": "sun, moon and stars",
    "animals": "animals", "plants": "plants", "seasons": "seasons",
    "crops-harvest": "harvest", "general": "weather signs",
}


@dataclass(frozen=True)
class Agent:
    id: str
    label: str
    kind: str = "Person"  # Person or Organization


@dataclass(frozen=True)
class SourceInfo:
    """Bibliographic data for one source, from the spike 1.2 source sheet, the Swedish
    sources sweep and the spike 6 source appendix (all accessed 2026-12-24)."""
    id: str
    label: str
    title: str
    edition: str
    copies: tuple[str, ...]
    agents: tuple[Agent, ...]
    licences: tuple[str, ...]
    year: int | None = None
    sweep: str = ""  # where the source was vetted
    kind: str = "book"  # book, folke, ifgh, korp
    unit: str = "bild"  # what a row's page number counts
    lang: str = "sv"  # the language of the work (dct:language)
    swedish: bool = True  # vetted for Swedish sayings (spike 1.2 Swedish rows, Swedish sweep)
    langs: tuple[str, ...] = ()  # when set, only rows in these languages are cleared
    text_year: int | None = None  # the year of the text, when an edition reprints an older one
    not_text_note: str = ""  # a row whose note holds this is not from that text: publication year

    def cleared(self, lang: str) -> bool:
        """Whether a row in ``lang`` from this source is cleared (NFR-LIC-04). A source vetted
        for Swedish sayings also clears the other-language quotations printed in it; ``langs``,
        when set, limits the source to the named languages."""
        if lang == "sv":
            return self.swedish
        return not self.langs or lang in self.langs


HILDEBRANDSSON = Agent("hildebrandsson", "Hugo Hildebrand Hildebrandsson (1838–1925)")
ISOF = Agent("isof", "Institutet för språk och folkminnen (ISOF)", "Organization")
WIGSTROM = Agent("wigstrom", "Eva Wigström")

SOURCES: dict[str, SourceInfo] = {s.id: s for s in [
    SourceInfo(
        "bondepraktikan-1662", "Bondepraktikan 1662",
        "En lijten Book, Som kallas Bonde-Practica, Eller Wädher-Book",
        "Första svenska upplagan, Stockholm: Ignatius Meurer, 1662. Kungl. bibliotekets exemplar "
        "F 1700/3529 Ex A, faksimil i Litteraturbanken. Källhänvisning: Kungl. biblioteket – Litteraturbanken.se",
        ("https://litteraturbanken.se/forfattare/ArosiandrinusAJ/titlar/BondePractica/sida/7/faksimil",),
        (Agent("arosiandrinus", "Andreas Johannis Arosiandrinus (utgivare enligt Litteraturbanken)"),),
        (PDM,), 1662, "spike 1.2, S1",
    ),
    SourceInfo(
        "bondepraktikan-1892", "Bondepraktikan 1892",
        "En förnyad och tillökt bonde-practica eller väder-bok",
        "Ulricehamn: S. M. Kjöllerström, 1892. Digitaliserad av Kungliga biblioteket (digitalt.kb.se)",
        ("https://digitalt.kb.se/dark-27575661",),
        (Agent("kjollerstrom", "S. M. Kjöllerström (tryckare och förläggare, Ulricehamn)", "Organization"),),
        (PDM,), 1892, "spike 1.2, S4b",
    ),
    SourceInfo(
        "hildebrandsson-1883", "Hildebrandsson 1883",
        "Samling af bemärkelsedagar, tecken, märken, ordspråk och skrock rörande väderleken",
        "Antiqvarisk tidskrift för Sverige 7:2, s. 1–106 (Stockholm: Norstedt). Skanning i Internet Archive",
        ("https://archive.org/details/antiqvarisktidsk07kung",),
        (HILDEBRANDSSON,), (PDM,), 1883, "spike 1.2, S7",
    ),
    SourceInfo(
        "hildebrandsson-1894", "Hildebrandsson 1894",
        "Om väderleksmärken. Deras betydelse och ursprung",
        "Heimdals folkskrifter 12 (Stockholm: F. & G. Beijer, 1894), via Projekt Runeberg",
        ("https://runeberg.org/hhhomvader/",),
        (HILDEBRANDSSON,), (PDM,), 1894, "spike 1.2, S6",
    ),
    SourceInfo(
        "isof-folke-weather", "ISOF Folke, uppteckningar om väder",
        "Folke: avskrivna uppteckningar om väder",
        "Uppteckningar i ISOF:s arkiv (mest IFGH Göteborg, 1927–1941), avskrivna av frivilliga; "
        "hämtade via Folkes öppna API 2026-12-24. Licens per uppteckning: CC BY 2.5 SE eller ingen angiven",
        ("https://sok.folke.isof.se/",),
        (ISOF,), (CC_BY_25_SE, CNE), None, "Swedish sources sweep, rank 2", "folke",
    ),
    SourceInfo(
        "isof-ifgh-forms", "ISOF Folke, ej avskrivna blanketter om väder",
        "Folke: ej avskrivna uppteckningsblanketter om väder (IFGH, VFF, LiU)",
        "Handskrivna blanketter 1926–1940-tal i ISOF:s arkiv, lästa från ISOF:s bilder av Claude "
        "2026-12-24 och ännu inte granskade av en person. Ingen licens angiven",
        ("https://sok.folke.isof.se/",),
        (ISOF,), (CNE,), None, "Swedish sources sweep, IFGH forms", "ifgh",
    ),
    SourceInfo(
        "korp-fragelistor-weather", "Nordiska museets frågelistor (Korp)",
        "Frågelistor: svar på Nordiska museets frågelistor 1926–1988 (korpusen FRAGELISTOR i Korp)",
        "Maskinskrivna avskrifter, OCR-lästa, i Språkbanken Texts Korp; DOI 10.23695/4WTF-AP88. "
        "Hämtade via Korps API 2026-12-24",
        ("https://spraakbanken.gu.se/en/resources/fragelistor",),
        (Agent("nordiska-museet", "Nordiska museet", "Organization"),
         Agent("sprakbanken-text", "Språkbanken Text, Göteborgs universitet", "Organization")),
        (CC_BY_4,), None, "Swedish sources sweep, rank 1", "korp",
    ),
    SourceInfo(
        "wigstrom-1880", "Wigström 1880",
        "Folkdiktning, visor, sägner, sagor, gåtor, ordspråk … samlad och upptecknad i Skåne",
        "1880, korrekturläst text i Projekt Runeberg",
        ("https://runeberg.org/wefolkdikt/",), (WIGSTROM,), (PDM,), 1880, "Swedish sources sweep, rank 3",
    ),
    SourceInfo(
        "wigstrom-1881", "Wigström 1881",
        "Folkdiktning, andra samlingen",
        "1881, skanning i Internet Archive (Google-digitaliserad), OCR ej korrekturläst",
        ("https://archive.org/details/folkdiktningvis00wigsgoog",), (WIGSTROM,), (PDM,), 1881,
        "Swedish sources sweep, rank 7",
    ),
    SourceInfo(
        "strom-1926", "Ström 1926",
        "Svenskarna i sina ordspråk jämte sju tusen svenska ordspråk",
        "1926, Litteraturbanken (lb1192030), OCR-text ej korrekturläst",
        ("https://litteraturbanken.se/api/get_work_info?lbworkid=lb1192030",),
        (Agent("strom", "Fredrik Ström"),), (PDM,), 1926, "Swedish sources sweep, rank 5",
    ),
    SourceInfo(
        "rhodin-1807", "Rhodin 1807",
        "Samling af swenska ordspråk",
        "1807, korrekturläst e-text i Project Gutenberg (nr 56567)",
        ("https://www.gutenberg.org/ebooks/56567",),
        (Agent("rhodin", "Rhodin (utgivare)"),), (PDM,), 1807, "Swedish sources sweep, rank 6",
        unit="rad",
    ),
    SourceInfo(
        "ordspraksboken-1865", "Ordspråksboken 1865",
        "Den svenska ordspråksboken, innehållande 3160 ordspråk",
        "1865, korrekturläst text i Projekt Runeberg",
        ("https://runeberg.org/dsordspr/",),
        (Agent("ordspraksboken-1865-utgivare", "Ordspråksbokens utgivare (1865, inte namngiven)"),),
        (PDM,), 1865, "Swedish sources sweep, rank 4",
    ),
    SourceInfo(
        "hylten-cavallius-1921", "Hyltén-Cavallius 1921",
        "Wärend och wirdarne, del 1",
        "1921 års upplaga (första upplagan 1863–68), skanning i Internet Archive, OCR ej korrekturläst",
        ("https://archive.org/details/wrendochwirdar01hylt",),
        (Agent("hylten-cavallius", "Gunnar Olof Hyltén-Cavallius (1818–1889)"),), (PDM,), 1921,
        "Swedish sources sweep, rank 9",
    ),
    SourceInfo(
        "grip-1917-allmogeliv", "Grip 1917",
        "Några bidrag till kännedom om svenskt allmogeliv",
        "Uppland, 1917. Faksimil i Litteraturbanken (lb1180356). Källhänvisning: Litteraturbanken.se",
        ("https://litteraturbanken.se/api/get_work_info?lbworkid=lb1180356",),
        (Agent("grip", "Erik Grip"),), (PDM,), 1917, "Swedish sources sweep [28]",
    ),
    SourceInfo(
        "berg-1846-ordsprak", "Berg 1846",
        "Svenska folkets seder",
        "1846, kapitlet ”Svenska ordspråk”. Faksimil i Litteraturbanken (lb11477572). Källhänvisning: Litteraturbanken.se",
        ("https://litteraturbanken.se/api/get_work_info?lbworkid=lb11477572",),
        (Agent("berg", "P. G. Berg"),), (PDM,), 1846, "Swedish sources sweep [27]",
    ),
]}

# Sources of the non-Swedish sayings (story 3.2): the cleared rows of the spike 1.2 sheet
# (research/lore-sources/source-sheet.md, English) and the spike 1.3 sheet
# (research/other-language-sources/source-sheet.md), with the copy spike 6 read (its
# source appendix, research/content-volume/content-volume.md). Old books whose copy is
# marked NOT_IN_COPYRIGHT or Public Domain Mark carry the Public Domain Mark, as in 3.1.
# None of them is vetted for Swedish rows: a stray Swedish row from one of them is skipped.
INWARDS = Agent("inwards", "Richard Inwards (1840–1937)")
WANDER = Agent("wander", "Karl Friedrich Wilhelm Wander (1803–1879)")
HARREBOMEE = Agent("harrebomee", "Pieter Jacobus Harrebomée (1809–1880)")
MAU = Agent("mau", "Edvard Mau (1820–1885)")
ADALBERG = Agent("adalberg", "Samuel Adalberg (1868–1939)")
_WANDER_TITLE = "Deutsches Sprichwörter-Lexikon. Ein Hausschatz für das deutsche Volk"
_HARREBOMEE_TITLE = "Spreekwoordenboek der Nederlandsche taal"
_MAU_TITLE = "Dansk Ordsprogs-Skat"
_ADALBERG_TITLE = "Księga przysłów, przypowieści i wyrażeń przysłowiowych polskich"


def _other(*args, **kw) -> SourceInfo:
    return SourceInfo(*args, swedish=False, **kw)


SOURCES.update({s.id: s for s in [
    _other(
        "inwards-1898", "Inwards 1898",
        "Weather Lore: A Collection of Proverbs, Sayings, and Rules Concerning the Weather",
        "3rd ed., revised and augmented, London: Elliot Stock, 1898. Wellcome Collection (b24870638), Public Domain Mark",
        ("https://wellcomecollection.org/works/gsn9jhvj",), (INWARDS,), (PDM,), 1898, "spike 1.2, E3", lang="en",
    ),
    _other(
        "swainson-1873", "Swainson 1873",
        "A Handbook of Weather Folk-Lore; being a collection of proverbial sayings in various languages relating to the weather",
        "Edinburgh and London: William Blackwood and Sons, 1873. Skanning i Internet Archive (University of Toronto)",
        ("https://archive.org/details/handbookofweathe00swaiuoft",),
        (Agent("swainson", "Charles Swainson"),), (PDM,), 1873, "spike 1.2, W2", lang="en",
    ),
    _other(
        "dunwoody-1883", "Dunwoody 1883",
        "Weather Proverbs (Signal Service Notes, no. IX)",
        "Washington: Government Printing Office, 1883. E-text i Project Gutenberg (nr 74916), från "
        "HathiTrusts bilder (https://catalog.hathitrust.org/Record/006808478); radnummer i e-texten",
        ("https://www.gutenberg.org/ebooks/74916",),
        (Agent("dunwoody", "Henry Harrison Chase Dunwoody (1842–1933)"),), (PDM,), 1883, "spike 1.2, D1–D2",
        unit="rad", lang="en",
    ),
    _other(
        "garriott-1903", "Garriott 1903",
        "Weather Folk-Lore and Local Weather Signs (U.S. Weather Bureau, Bulletin no. 33)",
        "Washington: Government Printing Office, 1903. Skanning i Internet Archive (University of California)",
        ("https://archive.org/details/weatherfolklorel00garrrich",),
        (Agent("garriott", "Edward B. Garriott (1853–1910)"),), (PDM,), 1903, "spike 1.2, G2", lang="en",
    ),
    _other(
        "reinsberg-1864", "Reinsberg-Düringsfeld 1864",
        "Das Wetter im Sprichwort",
        "Leipzig: Hermann Fries, 1864. Google-skanning (University of Michigan) i Internet Archive, Public Domain Mark",
        ("https://archive.org/details/bub_gb_rBCMWgIlMO4C",),
        (Agent("reinsberg-duringsfeld", "Otto von Reinsberg-Düringsfeld (1822–1876)"),), (PDM,), 1864,
        "spike 1.3, G-3", lang="de",
    ),
    _other(
        "mueldener-1880", "Müldener 1880",
        "Das Buch vom Wetter oder das Wetter im Sprüchwort",
        "Bernburg und Leipzig: J. Bacmeister, [1880]. Digitalisat: Bayerische Staatsbibliothek München, "
        "urn:nbn:de:bvb:12-bsb11641441-4",
        ("https://mdz-nbn-resolving.de/details:bsb11641441",),
        (Agent("muldener", "Rudolph Müldener (född 1829)"),), (NOC_NC,), 1880, "spike 1.3, G-5", lang="de",
    ),
    _other(
        "hellmann-bauernpraktik-1508", "Bauern-Praktik 1508 (Hellmann 1896)",
        "Die Bauern-Praktik 1508 (Neudrucke von Schriften und Karten über Meteorologie und Erdmagnetismus, Nr. 5)",
        "Faksimil av 1508 års tryck med inledning av Gustav Hellmann, Berlin: A. Asher & Co., 1896. "
        "Google-skanning i Internet Archive, Public Domain Mark. Beläggsår: 1508, textens år",
        ("https://archive.org/details/bub_gb_fDQ7AQAAIAAJ",),
        (Agent("hellmann", "Gustav Hellmann (1854–1939), utgivare"),), (PDM,), 1896, "spike 1.3, G-7",
        lang="de", text_year=1508, not_text_note="not the 1508 print",  # Hellmann's introduction quotes
    ),
    *[_other(
        f"wander-{year}-v{vol}", f"Wander {year} (band {vol})", f"{_WANDER_TITLE}, Band {vol}",
        f"Leipzig: F. A. Brockhaus, {year}. Volltext: Deutsches Textarchiv, "
        f"https://www.deutschestextarchiv.de/wander_sprichwoerterlexikon0{vol}_{year} " + (
            "(CC0)" if cc0 else
            "(kopian är Deutsches Textarchivs transkription; texten är fri genom sin ålder, Wander dog 1879, "
            "Public Domain Mark)"),
        (f"https://www.deutschestextarchiv.de/wander_sprichwoerterlexikon0{vol}_{year}",),
        (WANDER,), (CC0 if cc0 else PDM,), year, "spike 1.3, G-1", lang="de",
    # spike 1.3 G-1 confirms the DTA CC0 header for volumes 1, 3 and 4 only
    ) for vol, year, cc0 in ((1, 1867, True), (2, 1870, False), (3, 1873, True), (4, 1876, True), (5, 1880, False))],
    _other(
        "leroux-1859-v1", "Le Roux de Lincy 1859",
        "Le livre des proverbes français, tome 1",
        "2e éd., revue, corrigée et augmentée, Paris: Adolphe Delahays, 1859. Google-skanning (Biblioteca "
        "Nazionale Centrale di Firenze) i Internet Archive, Public Domain Mark",
        ("https://archive.org/details/bub_gb_EFhsyJFJKqsC",),
        (Agent("le-roux-de-lincy", "Antoine Le Roux de Lincy (1806–1869)"),), (PDM,), 1859, "spike 1.3, FR-1",
        lang="fr",
    ),
    *[_other(
        f"harrebomee-{vol}", f"Harrebomée {year} (deel {roman})", f"{_HARREBOMEE_TITLE}, deel {roman}",
        f"Utrecht: Kemink en Zoon, {year}. Google-skanning i Internet Archive ({ref})",
        (f"https://archive.org/details/{ref}",), (HARREBOMEE,), (PDM,), year, "spike 1.3, NL-1", lang="nl",
    ) for vol, roman, year, ref in ((1, "I", 1858, "spreekwoordenbo02harrgoog"),
                                    (2, "II", 1861, "spreekwoordenbo03harrgoog"),
                                    (3, "III", 1870, "spreekwoordenbo01harrgoog"))],
    *[_other(
        f"mau-1879-v{vol}", f"Mau 1879 (bind {vol})", f"{_MAU_TITLE}, bind {vol}",
        f"Kjøbenhavn: G. E. C. Gad, 1879. Skanning i Internet Archive (University of Toronto, {ref})",
        (f"https://archive.org/details/{ref}",), (MAU,), (PDM,), 1879, "spike 1.3, DA-1", lang="da",
    ) for vol, ref in ((1, "danskordsprogssk01maueuoft"), (2, "danskordsprogssk02maueuoft"))],
    _other(
        "aasen-1881", "Aasen 1881",
        "Norske Ordsprog",
        "2. udg., Christiania: P. T. Malling, 1881. Google-skanning (University of Michigan) i Internet Archive",
        ("https://archive.org/details/norskeordsprog00aasegoog",),
        (Agent("aasen", "Ivar Aasen (1813–1896)"),), (PDM,), 1881, "spike 1.3, NO-1", lang="no",
    ),
    _other(
        "lonnrot-1842", "Lönnrot 1842",
        "Suomen Kansan Sanalaskuja (Suomalaisen Kirjallisuuden Seuran Toimituksia 4)",
        "Helsingissä: J. Simeliuksen Leski, 1842. E-text i Project Gutenberg (nr 65851, transkription Jari "
        "Koivisto); radnummer i e-texten",
        ("https://www.gutenberg.org/ebooks/65851",),
        (Agent("lonnrot", "Elias Lönnrot (1802–1884), utgivare"),), (PDM,), 1842, "spike 1.3, FI-1",
        unit="rad", lang="fi",
    ),
    _other(
        "wiedemann-1876", "Wiedemann 1876",
        "Aus dem inneren und äusseren Leben der Ehsten",
        "St. Petersburg: Kaiserliche Akademie der Wissenschaften, 1876. Google-skanning i Internet Archive",
        ("https://archive.org/details/ausdeminnerenun00wiedgoog",),
        (Agent("wiedemann", "Ferdinand Johann Wiedemann (1805–1887)"),), (PDM,), 1876, "spike 1.3, ET-1",
        lang="de", langs=("et",),  # the sheet clears the Estonian-original sayings only
    ),
    _other(
        "adalberg", "Adalberg 1889–1894 (skanning)", _ADALBERG_TITLE,
        "Warszawa: Druk Emila Skiwskiego, 1889–1894. Skanning i Wikimedia Commons (Wielkopolska Biblioteka "
        "Cyfrowa), andra halvan av boken",
        ("https://commons.wikimedia.org/wiki/File:Samuel_-_Adalberg_-_Ksi%C4%99ga_przys%C5%82%C3%B3w.djvu",),
        (ADALBERG,), (PDM,), 1889, "spike 1.3, PL-1", lang="pl",
    ),
    _other(
        "adalberg-ws", "Adalberg 1889–1894 (Wikiźródła)", _ADALBERG_TITLE,
        "Warszawa: Druk Emila Skiwskiego, 1889–1894. Transkription: Wikiźródła (polska Wikisource), "
        "korrekturläst mot skanningen, första halvan av boken",
        ("https://pl.wikisource.org/wiki/Ksi%C4%99ga_przys%C5%82%C3%B3w,_przypowie%C5%9Bci_i_wyra%C5%BCe%C5%84_przys%C5%82owiowych_polskich",),
        (ADALBERG,), (PDM,), 1889, "spike 1.3, PL-1", lang="pl",
    ),
    _other(
        "arnason-1864", "Jón Árnason 1864",
        "Íslenzkar þjóðsögur og æfintýri, bindi 2",
        "Leipzig: J. C. Hinrichs, 1862–1864. Skanning i Internet Archive (Landsbókasafn Íslands)",
        ("https://archive.org/details/Islenzkarthjodso000197672v2JonReyk",),
        (Agent("jon-arnason", "Jón Árnason (1819–1888)"),), (PDM,), 1864,
        "spike 1.3, IS-3 (verdict by Claude, confirmed by the owner 2026-12-25)", unit="s.", lang="is",
    ),
]})


# --- reading -------------------------------------------------------------------------------

def read_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def read_input(path: Path, digests: Path) -> list[dict]:
    """The rows, with those of the sayings the owner has removed (``digests/removed-*.jsonl``:
    ``unique_id``, ``reason``) marked as excluded; ``sayings.jsonl`` itself never changes.
    Raises on a removed saying that is not in the input or has no reason."""
    rows = read_rows(path)
    known = {r.get("unique_id") for r in rows}
    removed = {}
    for file in sorted(digests.glob("removed-*.jsonl")):
        for n, entry in enumerate(read_rows(file), 1):
            uid, reason = entry.get("unique_id"), (entry.get("reason") or "").strip()
            if uid not in known or not reason:
                raise ValueError(f"{file.name}:{n}: {uid!r} is not in the input, or has no reason")
            removed[uid] = reason
    for r in rows:
        if r.get("unique_id") in removed:
            r["excluded"] = f"removed by the owner: {removed[r['unique_id']]}"
    return rows


def read_not_testable(digests: Path, known_uids: set[str]) -> set[str]:
    """The sayings a person or the first pass of story 4.6 found to forecast nothing
    (``digests/not-testable-*.jsonl``: ``unique_id``, ``reason``)."""
    found = set()
    for file in sorted(digests.glob("not-testable-*.jsonl")):
        for n, entry in enumerate(read_rows(file), 1):
            uid = entry.get("unique_id")
            if uid not in known_uids or not (entry.get("reason") or "").strip():
                raise ValueError(f"{file.name}:{n}: {uid!r} is not in the input, or has no reason")
            found.add(uid)
    return found


def read_comments(digests: Path, known_uids: set[str]) -> dict[str, str]:
    """{unique_id: our Swedish comment on the saying} from ``digests/comments-*.jsonl``. Raises
    on a saying that is not in the input, has two comments or has an empty one."""
    out = {}
    for file in sorted(digests.glob("comments-*.jsonl")):
        for n, entry in enumerate(read_rows(file), 1):
            uid, comment = entry.get("unique_id"), (entry.get("comment") or "").strip()
            if uid not in known_uids or uid in out or not comment:
                raise ValueError(f"{file.name}:{n}: {uid!r} is not in the input, is repeated, or has no comment")
            out[uid] = comment
    return out


def read_corrections(digests: Path, known_uids: set[str]) -> dict[str, tuple[str, str]]:
    """{unique_id: (wording as imported, corrected wording)} from ``digests/corrections-*.jsonl``:
    machine-reading errors and cut-off sentences in a typed transcript, repaired. The attestation
    keeps the original. Raises on a saying that is not in the input, has two corrections or lacks
    ``was`` or ``text``."""
    out = {}
    for file in sorted(digests.glob("corrections-*.jsonl")):
        for n, entry in enumerate(read_rows(file), 1):
            uid, was, text = entry.get("unique_id"), entry.get("was"), (entry.get("text") or "").strip()
            if uid not in known_uids or uid in out or not was or not text:
                raise ValueError(f"{file.name}:{n}: {uid!r} is not in the input, is repeated, or lacks was or text")
            out[uid] = (was, text)
    return out


def correct(sayings: list[Saying], corrections: dict[str, tuple[str, str]]) -> None:
    """Put the corrected wordings on ``sayings``; their IDs stay. Raises when a correction has no
    saying, or was made against another wording than the one now imported."""
    by_uid = {s.unique_id: s for s in sayings}
    for uid, (was, text) in corrections.items():
        saying = by_uid.get(uid)
        if saying is None or saying.text != was:
            raise ValueError(f"the correction of {uid} does not match an imported Swedish saying's wording")
        saying.text, saying.corrected = text, True


def taken(row: dict) -> bool:
    """A weather saying in any language: not excluded, strand ``saying``, not figurative."""
    return not row.get("excluded") and row.get("strand") == "saying" and not row.get("figurative")


def wanted(row: dict) -> bool:
    """A Swedish row the story 3.1 import takes."""
    return row.get("lang") == "sv" and taken(row)


def read_translations(digests: Path) -> dict[tuple[str, str], str]:
    """The Swedish translations in ``digests/translations-*.jsonl``, keyed by
    (``unique_id``, the exact main text translated). Raises on an empty translation or on
    two different translations of the same text."""
    out: dict[tuple[str, str], str] = {}
    for path in sorted(digests.glob("translations-*.jsonl")):
        for n, entry in enumerate(read_rows(path), 1):
            key = (entry["unique_id"], entry["text"])
            swedish = (entry.get("swedish") or "").strip()
            if not swedish:
                raise ValueError(f"{path.name}:{n}: empty Swedish translation for {key[0]}")
            if out.get(key, swedish) != swedish:
                raise ValueError(f"{path.name}:{n}: a second, different translation for {key[0]}: {key[1]!r}")
            out[key] = swedish
    return out


_MOTIF_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")
PREDICTION = "prediction"
MOTIF_KINDS = (PREDICTION, "image", "advice")  # graph/schemes/motifs.ttl


@dataclass(frozen=True)
class VariantGroup:
    """Sayings that share a prediction, an image or advice, grouped across languages,
    Swedish included (story 3.2; ``digests/variants-*.jsonl``). Each group is one motif: a
    stable id, a Swedish label and, since story 3.6, an optional kind and the ids of the
    motifs that contradict it."""
    file: str
    motif: str
    anchor: str
    label: str
    unique_ids: tuple[str, ...]
    kind: str | None = None
    contradicts: tuple[str, ...] = ()


def _contradiction_problem(motif: str, target: str, kinds: dict[str, str | None]) -> str | None:
    """Why ``motif`` cannot contradict ``target``, or None (story 3.6)."""
    if target not in kinds:
        return "which is not a motif in the digests"
    if target == motif:
        return "which is itself"
    if not kinds.get(motif) == kinds[target] == PREDICTION:
        return f"but both must have the kind {PREDICTION!r} (they have {kinds.get(motif)!r} and {kinds[target]!r})"
    return None


def read_variant_groups(digests: Path) -> list[VariantGroup]:
    """The variant groups. Raises on a missing or malformed motif id, a motif id used
    twice, a missing label, an unknown kind, or a contradiction that is not between two
    different prediction motifs of the digests."""
    groups, seen, lines = [], {}, []
    for path in sorted(digests.glob("variants-*.jsonl")):
        for n, entry in enumerate(read_rows(path), 1):
            motif, label = entry.get("motif") or "", (entry.get("label") or "").strip()
            if not _MOTIF_ID.fullmatch(motif) or motif.startswith(("spike6-", "fam-")):
                raise ValueError(f"{path.name}:{n}: bad motif id {motif!r}")
            if motif in seen:
                raise ValueError(f"{path.name}:{n}: motif id {motif!r} also used in {seen[motif]}")
            if not label:
                raise ValueError(f"{path.name}:{n}: motif {motif!r} has no Swedish label")
            kind, contradicts = entry.get("kind"), entry.get("contradicts", [])
            if "kind" in entry and kind not in MOTIF_KINDS:
                raise ValueError(f"{path.name}:{n}: motif {motif!r} has unknown kind {kind!r}; known: {', '.join(MOTIF_KINDS)}")
            if not isinstance(contradicts, list):
                raise ValueError(f"{path.name}:{n}: motif {motif!r}: contradicts must be a list of motif ids")
            seen[motif] = path.name
            lines.append(n)
            groups.append(VariantGroup(path.name, motif, entry.get("anchor", ""), label, tuple(entry["unique_ids"]),
                                       kind, tuple(contradicts)))
    kinds = {g.motif: g.kind for g in groups}
    for n, g in zip(lines, groups):
        for target in g.contradicts:
            problem = _contradiction_problem(g.motif, target, kinds)
            if problem:
                raise ValueError(f"{g.file}:{n}: motif {g.motif!r} contradicts {target!r}, {problem}")
    return groups


# The two sayings written by hand (story 2.2), which are not in the input: id and language.
# The grouping names them by :hasID, since they have no unique_id.
HAND_WRITTEN = {"himmelen-ar-rod-matt-16": "sv", "the-sky-is-red-matt-16": "en"}


@dataclass
class Grouping:
    """The sayings in no variant group, grouped by Gemini (story 3.5; ``digests/undated-motifs-*.jsonl``)."""
    motifs: list[VariantGroup] = field(default_factory=list)
    joins: dict[str, set[str]] = field(default_factory=dict)  # variant group motif -> unique ids that join it
    alone: set[str] = field(default_factory=set)
    kinds: dict[str, str] = field(default_factory=dict)  # kinds of variant group motifs that had none
    contradictions: list[tuple[str, str]] = field(default_factory=list)

    @property
    def placed(self) -> set[str]:
        return {u for g in self.motifs for u in g.unique_ids}.union(*self.joins.values())


def read_undated_grouping(digests: Path, groups: list[VariantGroup]) -> Grouping | None:
    """The grouping, or None when there is no digest. One line is a new motif (``motif``,
    ``label``, ``kind``, ``unique_ids``), sayings that join a variant group (``join``,
    ``unique_ids``), a saying in no motif (``alone``), the kind of a variant group
    (``motif_kind``, ``kind``) or a contradiction (``contradicts``: two motif ids).
    Raises, naming the line, on anything that breaks the rules of FR-CNT-04."""
    paths = sorted(digests.glob("undated-motifs-*.jsonl"))
    if not paths:
        return None
    dated = {g.motif: g.kind for g in groups}
    out, pairs, where = Grouping(), [], {}
    for path in paths:
        for n, e in enumerate(read_rows(path), 1):
            at = f"{path.name}:{n}"
            kind, uids = e.get("kind"), tuple(e.get("unique_ids") or ())
            if ("motif" in e or "motif_kind" in e) and kind not in MOTIF_KINDS:
                raise ValueError(f"{at}: motif {e.get('motif') or e.get('motif_kind')!r} has no known kind ({kind!r}); known: {', '.join(MOTIF_KINDS)}")
            if "motif" in e:
                motif, label = e["motif"] or "", (e.get("label") or "").strip()
                if not _MOTIF_ID.fullmatch(motif) or motif.startswith(("spike6-", "fam-")):
                    raise ValueError(f"{at}: bad motif id {motif!r}")
                if motif in dated or motif in where:
                    raise ValueError(f"{at}: motif id {motif!r} is already used")
                if not label:
                    raise ValueError(f"{at}: motif {motif!r} has no Swedish label")
                if len(set(uids)) < 2:
                    raise ValueError(f"{at}: motif {motif!r} has fewer than two different sayings")
                where[motif] = at
                out.motifs.append(VariantGroup(path.name, motif, "", label, uids, kind))
            elif "join" in e:
                if e["join"] not in dated:
                    raise ValueError(f"{at}: join target {e['join']!r} is not a variant group motif")
                out.joins.setdefault(e["join"], set()).update(uids)
            elif "alone" in e:
                out.alone.add(e["alone"])
            elif "motif_kind" in e:
                motif = e["motif_kind"]
                if motif not in dated:
                    raise ValueError(f"{at}: {motif!r} is not a variant group motif")
                if dated[motif] or motif in out.kinds:
                    raise ValueError(f"{at}: motif {motif!r} already has a kind")
                out.kinds[motif] = kind
            elif "contradicts" in e:
                pairs.append((at, e["contradicts"]))
            else:
                raise ValueError(f"{at}: unknown kind of line: {sorted(e)}")
    kinds = {**dated, **out.kinds, **{g.motif: g.kind for g in out.motifs}}
    no_kind = sorted(m for m, k in kinds.items() if not k)
    if no_kind:
        raise ValueError(f"{len(no_kind)} motif(s) have no kind: {', '.join(no_kind[:20])}")
    for at, pair in pairs:
        problem = "a contradiction needs two motif ids" if len(pair) != 2 else (
            _contradiction_problem(pair[1], pair[0], kinds) or _contradiction_problem(pair[0], pair[1], kinds))
        if problem:
            raise ValueError(f"{at}: contradiction {pair}: {problem}")
        out.contradictions.append((min(pair), max(pair)))
    both = sorted(out.alone & out.placed.union(*(g.unique_ids for g in groups)))
    if both:
        raise ValueError(f"saying(s) both alone and in a motif: {', '.join(both)}")
    return out


PARENT_BY = ("gemini", "claude", "susanne")  # agents in graph/agents/agents.ttl
_PARENT_ID = re.compile(r"^fam-[a-z0-9][a-z0-9-]{0,58}$")


@dataclass(frozen=True)
class ParentMotif:
    """A parent motif (story 3.8; ``digests/parent-motifs-*.jsonl``): a broader idea that
    child motifs and sayings in no child share, such as "Regn i solsken: något ovanligt händer"."""
    at: str  # file:line, for messages
    motif: str
    label: str
    kind: str
    by: str
    children: tuple[str, ...]
    unique_ids: tuple[str, ...]


def read_parent_motifs(digests: Path) -> list[ParentMotif]:
    """The parent motifs, or an empty list when there is no digest. Raises, naming the
    line, on a bad or repeated id, an empty label, an unknown kind or author, or fewer than
    two members (child motifs and sayings together). Links to motifs and sayings are checked
    in ``build_motifs``, which knows them."""
    out, seen = [], {}
    for path in sorted(digests.glob("parent-motifs-*.jsonl")):
        for n, e in enumerate(read_rows(path), 1):
            at = f"{path.name}:{n}"
            motif, label = e.get("parent") or "", (e.get("label") or "").strip()
            children, uids = tuple(e.get("motifs") or ()), tuple(e.get("unique_ids") or ())
            if not _PARENT_ID.fullmatch(motif):
                raise ValueError(f"{at}: bad parent motif id {motif!r} (it starts with 'fam-')")
            if motif in seen:
                raise ValueError(f"{at}: parent motif id {motif!r} also used at {seen[motif]}")
            if not label:
                raise ValueError(f"{at}: parent motif {motif!r} has no Swedish label")
            if e.get("kind") not in MOTIF_KINDS:
                raise ValueError(f"{at}: parent motif {motif!r} has no known kind ({e.get('kind')!r}); known: {', '.join(MOTIF_KINDS)}")
            if e.get("by") not in PARENT_BY:
                raise ValueError(f"{at}: parent motif {motif!r}: 'by' must be one of {', '.join(PARENT_BY)}")
            if len(set(children)) + len(set(uids)) < 2:
                raise ValueError(f"{at}: parent motif {motif!r} has fewer than two members")
            seen[motif] = at
            out.append(ParentMotif(at, motif, label, e["kind"], e["by"], children, uids))
    return out


def folke_licences(corpus: Path) -> dict[str, str]:
    """The licence of each Folke record (``""`` when it states none). Raises when the
    record file is missing: the Folke licences would silently be lost."""
    path = corpus / "isof-folke-weather" / "folke-weather.jsonl"
    if not path.is_file():
        raise FileNotFoundError(f"{path} is missing: it holds the licence of each Folke record")
    out = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                record = json.loads(line)
                out[record["id"]] = record.get("licence", "") or ""
    return out


def scan_url(corpus: Path, source: str, page: int | None) -> str | None:
    """The page image of a book row, from the OCR metadata in ``corpus/``, or ``None``."""
    if page is None:
        return None
    path = corpus / source / "pages" / "gemini" / f"{page:04d}.json"
    if not path.is_file():
        return None
    url = json.loads(path.read_text(encoding="utf-8")).get("image_url") or ""
    return url if url.startswith(("https://", "http://")) else None


# --- resolving -----------------------------------------------------------------------------

def _row_key(row: dict) -> tuple:
    return (row["id"],)


def majority(values: list, tie_order):
    """The most common value; ties go to the first by the sort key ``tie_order``."""
    counts = Counter(values)
    best = max(counts.values())
    return sorted((v for v in counts if counts[v] == best), key=tie_order)[0]


def slug(text: str, words: int = 6, length: int = 48) -> str:
    text = text.replace("ſ", "s").replace("æ", "ae").replace("Æ", "Ae").replace("ø", "o").replace("Ø", "O")
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    parts = re.findall(r"[a-z0-9]+", ascii_text)[:words]
    s = "-".join(parts)[:length].strip("-")
    return s or "ordsprak"


# Mojibake: some spike 6 rows (Wander, Swainson) hold UTF-8 that was decoded as cp1252
# ("SchÃ¤fer" for "Schäfer"). Their non-Swedish text is shown repaired; the row stays the
# key (IDs and translation lookups use the text as spike 6 has it).
_MOJIBAKE = re.compile("[\u00c2-\u00f4][\u0080-\u00bf\u0152\u0153\u0160\u0161\u0178\u017d\u017e\u0192"
                       "\u02c6\u02dc\u2013\u2014\u2018-\u201e\u2020-\u2022\u2026\u2030\u2039\u203a"
                       "\u20ac\u2122]{1,3}")


def _unmangle(m: re.Match) -> str:
    for enc in ("cp1252", "latin-1"):
        try:
            return m.group(0).encode(enc).decode("utf-8")
        except UnicodeError:
            pass
    return m.group(0)


def repair_mojibake(text: str) -> str:
    """``"SchÃ¤fer"`` as ``"Schäfer"``; text with no mojibake is returned unchanged. An
    "à" whose second byte (a no-break space) became a plain space is restored too."""
    return _MOJIBAKE.sub(_unmangle, text).replace("\u00c3 ", "\u00e0 ")


def saying_id(text: str, unique_id: str) -> str:
    return f"{slug(text)}-{hashlib.sha1(unique_id.encode('utf-8')).hexdigest()[:6]}"


@dataclass
class Attestation:
    id: str
    row: dict
    source: str
    locator: str
    year: int | None
    licence: str | None
    scan: str | None


@dataclass
class Saying:
    id: str
    unique_id: str
    text: str
    source: str
    licence: str
    topic: str
    observable: bool
    precision: str
    month_day: tuple[int, int] | None
    day_name: str | None
    day_name_from: str | None
    testability: str
    attestations: list[Attestation] = field(default_factory=list)
    feast: str | None = None  # the rows' most common feast string, when it gave no day name
    lang: str = "sv"  # the language of :hasText (the main row's)
    swedish: str | None = None  # the Swedish translation of :hasText (story 3.2)

    @property
    def dated(self) -> bool:
        """Dated to a day, movable feast, month or season (a weekday is not a feast)."""
        return self.precision in DATED and not (self.precision == "movable" and is_weekday(self.day_name))

    @property
    def groupable(self) -> bool:
        """On the variant-grouping work list: dated, or tied to a weekday (story 3.2)."""
        return self.precision in DATED
    comment: str | None = None  # our comment on the saying (digests/comments-*.jsonl)
    corrected: bool = False  # the wording is repaired (digests/corrections-*.jsonl)


def locator(row: dict, info: SourceInfo) -> str:
    """Where in the source the row is, in Swedish."""
    record = row.get("record") or ""
    if info.kind == "korp":
        topic, document, page, sentence = (record.split("|") + ["", "", "", ""])[:4]
        series, _, number = topic.partition("_")
        number = number.replace("_", " ").lstrip("0") or number
        name = f"{series.upper() if series.lower() == 'nm' else series} {number}".strip()
        return f"frågelista {name}, dokument {document}, s. {page}, mening {sentence}"
    if info.kind == "folke":
        return f"uppteckning {record}"
    if info.kind == "ifgh":
        image = row.get("label") or ""
        return f"uppteckning {record}" + (f", bild {image}" if image else "")
    page = row.get("page")
    label = re.sub(r"^(p\.|s\.)\s*", "", (row.get("label") or "").strip())
    if page is None:
        return f"s. {label}" if label else "ställe okänt"
    if label and label.lstrip("0") != str(page):
        return f"s. {label} ({info.unit} {page})"
    return f"{info.unit} {page}"


def classify(precision: str, observable: bool, day_name: str | None = None) -> str:
    """A movable saying whose day is a weekday is undated (review pass 2)."""
    if precision in DATED and not (precision == "movable" and is_weekday(day_name)):
        return TESTABILITY["historical"]
    return TESTABILITY["observation"] if observable else TESTABILITY["none"]


@dataclass
class Result:
    sayings: list[Saying]
    sources: list[SourceInfo]
    rows_read: int
    rows_taken: int
    figurative: int
    skipped_source: list[dict]
    no_year: list[dict]  # rows kept without a year (no year given, none to fall back on)


def resolve(rows: list[dict], corpus: Path = CORPUS_DIR) -> Result:
    """The Swedish sayings (story 3.1)."""
    swedish = [r for r in rows if r.get("lang") == "sv" and not r.get("excluded") and r.get("strand") == "saying"]
    figurative = sum(1 for r in swedish if r.get("figurative"))
    return _resolve(rows, [r for r in rows if wanted(r)], figurative, corpus)


def resolve_other(rows: list[dict], translations: dict[tuple[str, str], str], corpus: Path = CORPUS_DIR) -> Result:
    """The sayings in every language but Swedish (story 3.2), each with its Swedish
    translation. Raises,
    naming every saying, when a saying has no translation of its current main text."""
    other = [r for r in rows if r.get("lang") != "sv" and not r.get("excluded") and r.get("strand") == "saying"]
    figurative = sum(1 for r in other if r.get("figurative"))
    result = _resolve(rows, [r for r in other if taken(r)], figurative, corpus)
    missing = []
    for s in result.sayings:
        s.swedish = translations.get((s.unique_id, s.text))
        if s.swedish is None:
            missing.append(f"{s.id} ({s.lang}, unique_id {s.unique_id}): {s.text}")
    if missing:
        raise ValueError(f"{len(missing)} saying(s) have no Swedish translation of their main text in "
                         "digests/translations-*.jsonl:\n  " + "\n  ".join(missing))
    return result


# A date the owner set where the source's placing does not decide which day is meant.
OWNER_DATES = {
    # Petri stol is kept on 18 January and 22 February; the source files the Latin verse under
    # January (owner, 2026-12-29).
    "u10508": (2, 22),
}


def _resolve(rows: list[dict], taken_rows: list[dict], figurative: int, corpus: Path) -> Result:
    folke = any(SOURCES.get(r["source"]) is not None and SOURCES[r["source"]].kind == "folke" for r in taken_rows)
    licences = folke_licences(corpus) if folke else {}
    skipped_source, no_year = [], []
    groups: dict[str, list[tuple[dict, SourceInfo, int | None]]] = defaultdict(list)
    for row in sorted(taken_rows, key=_row_key):
        info = SOURCES.get(row["source"])
        if info is None or not info.cleared(row.get("lang", "")):
            skipped_source.append(row)
            continue
        if isinstance(row.get("year"), int):
            year = row["year"]
        elif info.text_year and not (info.not_text_note and info.not_text_note in (row.get("note") or "")):
            year = info.text_year
        else:
            year = info.year
        if year is None:  # kept without a year (plan change log, 2026-12-25)
            no_year.append(row)
        groups[row["unique_id"]].append((row, info, year))

    sayings = []
    for unique_id in sorted(groups):
        members = groups[unique_id]
        rows_ = [m[0] for m in members]
        norm = [r.get("text_norm") or r["text"] for r in rows_]
        text = majority(norm, tie_order=lambda t: min(r["id"] for r in rows_ if (r.get("text_norm") or r["text"]) == t))
        main = min((r for r in rows_ if (r.get("text_norm") or r["text"]) == text), key=_row_key)
        main_info = SOURCES[main["source"]]
        precision = majority([r.get("precision") or "none" for r in rows_],
                             tie_order=lambda p: PRECISION_ORDER.index(p) if p in PRECISION_ORDER else 99)
        month_day = None
        name = name_from = feast = None
        if precision == "movable":
            mov = [r for r in rows_ if r.get("precision") == "movable"]
            fixed = [(r["month"], r["day"]) for r in mov if r.get("month") and r.get("day")]
            if 2 * len(fixed) > len(mov):  # the rows give a fixed date by majority: the date wins
                month_day = majority(fixed, tie_order=lambda d: d)
        elif precision == "day":
            dates = [(r["month"], r["day"]) for r in rows_
                     if r.get("precision") == "day" and r.get("month") and r.get("day")]
            if dates:
                month_day = majority(dates, tie_order=lambda d: d)
        month_day = OWNER_DATES.get(unique_id, month_day)
        if month_day is not None:
            name, name_from = day_name(*month_day), "table"
        elif precision == "movable":
            feasts = [(r.get("feast") or "").strip() for r in rows_ if r.get("precision") == "movable"]
            known = [n for n in (movable_feast(f) for f in feasts if f) if n]
            if known:
                name, name_from = majority(known, tie_order=lambda n: n), "movable"
            elif any(feasts):  # unrecognised or several feasts: no day name, listed in the report
                feast, name_from = majority([f for f in feasts if f], tie_order=lambda f: f), "movable-unrecognised"
        observable = majority([bool(r.get("observable")) for r in rows_],
                              tie_order=lambda v: v != bool(main.get("observable")))
        theme = majority([r.get("theme") or "general" for r in rows_],
                         tie_order=lambda t: (t != main.get("theme"), t))
        first = min(rows_, key=_row_key)
        sid = saying_id(first.get("text_norm") or first["text"], unique_id)

        attestations = []
        for row, info, year in members:
            if info.kind == "folke":
                lic = licences.get(row.get("record", ""), "") or None
            elif info.kind == "ifgh":
                lic = None
            else:
                lic = info.licences[0]
            attestations.append(Attestation(
                id=f"{sid}-{row['id']}", row=row, source=info.id, locator=locator(row, info),
                year=year, licence=lic,
                scan=scan_url(corpus, info.id, row.get("page")) if info.kind == "book" and info.unit == "bild" else None,
            ))
        main_att = next(a for a in attestations if a.row is main)
        sayings.append(Saying(
            id=sid, unique_id=unique_id, text=text, source=main_info.id,
            licence=main_att.licence or CNE, topic=TOPICS.get(theme, theme.replace("-", " ")),
            observable=observable, precision=precision, month_day=month_day,
            day_name=name, day_name_from=name_from, testability=classify(precision, observable, name),
            attestations=attestations, feast=feast, lang=main.get("lang") or "sv",
        ))
    ids = Counter(s.id for s in sayings)
    clash = [i for i, n in ids.items() if n > 1]
    if clash:  # pragma: no cover - a 6-hex hash clash on the same slug
        raise ValueError(f"saying IDs clash: {clash}")
    used = sorted({a.source for s in sayings for a in s.attestations})
    return Result(sayings, [SOURCES[s] for s in used], len(rows), len(taken_rows), figurative,
                  skipped_source, no_year)


# --- writing Turtle ------------------------------------------------------------------------

PREFIXES = """@prefix :            <https://example.org/vaderlore/> .
@prefix saying:      <https://example.org/vaderlore/saying/> .
@prefix attestation: <https://example.org/vaderlore/attestation/> .
@prefix source:      <https://example.org/vaderlore/source/> .
@prefix agent:       <https://example.org/vaderlore/agent/> .
@prefix testability: <https://example.org/vaderlore/testability/> .
@prefix dct:         <http://purl.org/dc/terms/> .
@prefix prov:        <http://www.w3.org/ns/prov#> .
@prefix rdfs:        <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:         <http://www.w3.org/2001/XMLSchema#> .
@prefix lang:        <http://id.loc.gov/vocabulary/iso639-1/> .
"""


def lit(value: str, lang: str = "sv") -> str:
    escaped = (value.replace("\\", "\\\\").replace('"', '\\"')
               .replace("\r\n", "\n").replace("\r", "\\r").replace("\n", "\\n").replace("\t", "\\t"))
    return f'"{escaped}"@{lang}'


def iri(value: str) -> str:
    if any(c in value for c in '<>"{}|^`\\ '):
        raise ValueError(f"not an IRI: {value!r}")
    return f"<{value}>"


def statements(subject: str, pairs: list[tuple[str, str | list[str]]]) -> str:
    body = []
    for pred, obj in pairs:
        objs = obj if isinstance(obj, list) else [obj]
        if objs:
            body.append(f"    {pred} " + " ,\n        ".join(objs))
    return subject + "\n" + " ;\n".join(body) + " .\n"


def saying_turtle(s: Saying) -> str:
    sources = sorted({a.source for a in s.attestations})
    kind = "Swedish saying" if s.lang == "sv" else f"Saying ({s.lang})"
    head = (f"{GENERATED if s.lang == 'sv' else GENERATED_32}\n# {kind} from spike 6 ({INPUT_LABEL}, unique_id {s.unique_id}), "
            f"{len(s.attestations)} attestation(s) from {', '.join(sources)}.\n"
            "# Machine-extracted, not yet reviewed by a person (A-08).\n")
    if s.lang != "sv":
        head += ("# Swedish translation of :hasText by Claude (digests/translations-*.jsonl), "
                 "not yet checked by a person (no :translationCheckedBy).\n")
    head += "\n"
    pairs: list[tuple[str, str | list[str]]] = [
        ("a", ":Saying"),
        (":hasID", f'"{s.id}"^^xsd:token'),
        (":hasText", lit(s.text if s.lang == "sv" else repair_mojibake(s.text), s.lang)),
    ]
    if s.lang != "sv":
        if not s.swedish:
            raise ValueError(f"saying {s.id} is not Swedish and has no Swedish translation")
        pairs += [(":swedishText", lit(s.swedish)), (":translatedBy", "agent:claude")]
    if s.comment:
        pairs.append((":hasSayingComment", lit(s.comment)))
    if s.corrected:
        pairs.append((":textCorrectedBy", "agent:claude"))
    pairs += [
        (":hasPrimarySource", f"source:{s.source}"),
        (":hasTopic", lit(s.topic, "en")),
        (":observable", "true" if s.observable else "false"),
    ]
    if s.month_day is not None:
        if not s.day_name:
            raise ValueError(f"saying {s.id} has a calendar day but no day name")
        pairs.append((":calendarDay", f'"--{s.month_day[0]:02d}-{s.month_day[1]:02d}"^^xsd:gMonthDay'))
    if s.day_name:
        pairs.append((":dayName", lit(s.day_name)))
    pairs += [
        (":hasTestabilityClass", f"testability:{s.testability}"),
        (":extractedBy", "agent:claude"),
        ("prov:wasDerivedFrom", [f"attestation:{a.id}" for a in s.attestations]),
        ("dct:license", iri(s.licence)),
    ]
    out = head + PREFIXES + "\n" + statements(f"saying:{s.id}", pairs)
    for a in s.attestations:
        apairs: list[tuple[str, str | list[str]]] = [
            ("a", ":Attestation"),
            (":attests", f"saying:{s.id}"),
            (":hasSource", f"source:{a.source}"),
            ("prov:wasDerivedFrom", f"source:{a.source}"),
            (":locator", lit(a.locator)),
            (":originalText", lit(a.row["text"] if (a.row.get("lang") or "sv") == "sv" else repair_mojibake(a.row["text"]),
                                  a.row.get("lang") or "sv")),
        ]
        if a.year is not None:
            apairs.insert(5, (":attestedDate", f'"{a.year:04d}"^^xsd:gYear'))
        if a.scan:
            apairs.append((":hasScan", iri(a.scan)))
        if a.licence:
            apairs.append(("dct:license", iri(a.licence)))
        out += "\n" + statements(f"attestation:{a.id}", apairs)
    return out


def source_turtle(info: SourceInfo) -> str:
    what = "Swedish sayings" if info.swedish else "sayings in other languages than Swedish"
    head = (f"{GENERATED if info.swedish else GENERATED_32}\n# Source of {what} imported from spike 6, vetted in {info.sweep}"
            " (NFR-LIC-04).\n\n")
    pairs: list[tuple[str, str | list[str]]] = [
        ("a", ":Source"),
        ("rdfs:label", lit(info.label)),
        (":hasTitle", lit(info.title, info.lang)),
        (":hasEdition", lit(info.edition)),
    ]
    if info.year is not None:
        pairs.append((":hasPublicationYear", f'"{info.year}"^^xsd:gYear'))
    pairs += [
        ("dct:language", f"lang:{info.lang}"),
        ("prov:wasAttributedTo", [f"agent:{a.id}" for a in info.agents]),
        ("dct:source", [iri(c) for c in info.copies]),
        (":accessedOn", '"2026-12-24"^^xsd:date'),
        ("dct:license", [iri(x) for x in info.licences]),
    ]
    out = head + PREFIXES + "\n" + statements(f"source:{info.id}", pairs)
    for a in info.agents:
        out += f"\nagent:{a.id}\n    a prov:Agent , prov:{a.kind} ;\n    rdfs:label {lit(a.label)} .\n"
    return out


# --- motifs (story 3.2) -------------------------------------------------------------------

@dataclass
class Motif:
    id: str  # local name of motif:<id>
    label: str  # Swedish
    origin: str  # "group" (digests/variants-*.jsonl), "gemini" (digests/undated-motifs-*.jsonl) or "parent" (digests/parent-motifs-*.jsonl)
    members: list[str]  # saying IDs, sorted; for a parent, only the sayings linked to it directly
    kind: str | None = None  # one of MOTIF_KINDS
    by: str | None = None  # agent a parent is attributed to (PARENT_BY)


@dataclass
class Motifs:
    motifs: list[Motif]
    groups_read: int
    not_imported: int  # group members that are not imported sayings (figurative or from a source not cleared)
    contradictions: list[tuple[str, str]] = field(default_factory=list)  # motif id pairs, each once, sorted
    per_language: dict[str, tuple[int, int]] = field(default_factory=dict)  # sayings in a motif, and in none
    joined: int = 0  # links from the grouping to variant group motifs
    broader: list[tuple[str, str]] = field(default_factory=list)  # (child, parent), sorted

    @property
    def parents(self) -> int:
        return sum(1 for m in self.motifs if m.origin == "parent")

    @property
    def under_parents(self) -> tuple[int, int]:
        """Motifs under a parent, and sayings in a parent family (directly or through a child)."""
        members = {m.id: m.members for m in self.motifs}
        children = {c for c, _ in self.broader}
        sayings = {s for c in children for s in members[c]}
        sayings |= {s for m in self.motifs if m.origin == "parent" for s in m.members}
        return len(children), len(sayings)

    @property
    def links(self) -> int:
        return sum(len(m.members) for m in self.motifs)

    @property
    def largest(self) -> int:
        return max((len(m.members) for m in self.motifs), default=0)


def build_motifs(sayings: list[Saying], groups: list[VariantGroup], known_uids: set[str],
                 grouping: Grouping | None = None, parents: list[ParentMotif] = ()) -> Motifs:
    """One motif per variant group and, with a ``grouping`` (story 3.5), per new motif, each
    with at least two imported sayings, then the ``parents`` (story 3.8). Raises on a member
    unknown to the input, with a grouping on a saying in no variant group that the grouping
    does not mention, and on a parent that breaks a rule (``_add_parents``)."""
    by_uid: dict[str, list[str]] = defaultdict(list)
    lang_of = {s.id: s.lang for s in sayings}
    for s in sayings:
        by_uid[s.unique_id].append(s.id)
    known = set(known_uids)
    if grouping:
        lang_of |= HAND_WRITTEN
        known |= set(HAND_WRITTEN)
        for sid in HAND_WRITTEN:
            by_uid[sid].append(sid)
        in_group = {u for g in groups for u in g.unique_ids}
        left_out = sorted(set(by_uid) - in_group - grouping.placed - grouping.alone)
        if left_out:
            raise ValueError(f"{len(left_out)} saying(s) are in no variant group and not in the grouping: {', '.join(left_out[:20])}")
        unknown = sorted((grouping.placed | grouping.alone) - known)
        if unknown:
            raise ValueError(f"the grouping names unique_id(s) not in the input: {', '.join(unknown[:20])}")
    motifs, not_imported, joined = [], 0, 0
    for origin, some in (("group", groups), ("gemini", grouping.motifs if grouping else [])):
        for g in some:
            unknown = [u for u in g.unique_ids if u not in known]
            if unknown:
                raise ValueError(f"{g.file}: motif {g.motif!r} names unique_id(s) not in the input: {unknown}")
            members = {sid for u in g.unique_ids for sid in by_uid.get(u, [])}
            not_imported += sum(1 for u in set(g.unique_ids) if u not in by_uid)
            if grouping and origin == "group":
                extra = {sid for u in grouping.joins.get(g.motif, ()) for sid in by_uid.get(u, [])} - members
                joined += len(extra)
                members |= extra
            if len(members) > 1:
                kind = g.kind or (grouping.kinds.get(g.motif) if grouping else None)
                motifs.append(Motif(g.motif, g.label, origin, sorted(members), kind))
    broader = _add_parents(motifs, parents, by_uid, known)
    written = {m.id for m in motifs}
    pairs = [(g.motif, t) for g in groups for t in g.contradicts] + (grouping.contradictions if grouping else [])
    contradictions = sorted({(min(p), max(p)) for p in pairs if written.issuperset(p)})
    in_motif = {sid for m in motifs for sid in m.members}
    inside, total = Counter(lang_of[s] for s in in_motif), Counter(lang_of.values())
    return Motifs(sorted(motifs, key=lambda m: m.id), len(groups), not_imported, contradictions,
                  {lang: (inside[lang], total[lang] - inside[lang]) for lang in sorted(total)}, joined, broader)


def _add_parents(motifs: list[Motif], parents: list[ParentMotif], by_uid: dict[str, list[str]],
                 known: set[str]) -> list[tuple[str, str]]:
    """Append the parent motifs (story 3.8) to ``motifs`` and return the (child, parent)
    links. Raises, naming the line, on a child that is not a motif in the graph or is a
    parent itself, a parent id already used by a motif, a saying unknown to the input, or a
    saying listed directly that is already in one of the parent's children, or fewer than two
    members in the graph once the sayings are resolved. Only parents have ids starting with
    ``fam-`` (the readers of the other digests refuse it), so a parent id never clashes."""
    by_id = {m.id: m for m in motifs}
    parent_ids = {p.motif for p in parents}
    broader, added = [], []
    for p in parents:
        for child in p.children:
            if child in parent_ids:
                raise ValueError(f"{p.at}: parent motif {p.motif!r}: child {child!r} is a parent itself; parents have one level")
            if child not in by_id:
                raise ValueError(f"{p.at}: parent motif {p.motif!r}: child {child!r} is not a motif in the graph")
        unknown = [u for u in p.unique_ids if u not in known]
        if unknown:
            raise ValueError(f"{p.at}: parent motif {p.motif!r} names unique_id(s) not in the input: {unknown}")
        direct = {sid for u in p.unique_ids for sid in by_uid.get(u, [])}
        if len(set(p.children)) + len(direct) < 2:
            raise ValueError(f"{p.at}: parent motif {p.motif!r} has fewer than two members in the graph")
        in_child = sorted(direct & {s for c in p.children for s in by_id[c].members})
        if in_child:
            raise ValueError(f"{p.at}: parent motif {p.motif!r}: saying(s) already in one of its child motifs: {', '.join(in_child)}")
        broader += [(c, p.motif) for c in set(p.children)]
        added.append(Motif(p.motif, p.label, "parent", sorted(direct), p.kind, p.by))
    motifs += added
    return sorted(broader)


def motifs_turtle(v: Motifs) -> str:
    groups = sum(1 for m in v.motifs if m.origin == "group")
    head = (f"{GENERATED_32}\n"
            "# Motifs (story 3.2), machine-made. A motif is one prediction, image or piece of advice\n"
            "# that several sayings share, in any language; each member saying has one :hasMotif link\n"
            "# to it, a saying may have several, and its variants are the other sayings of its motif(s).\n"
            "# How they were made: Claude grouped the dated and weekday sayings (day, movable feast or\n"
            "# weekday, month, season) of every language, Swedish included, by what they predict, and\n"
            "# wrote each group's Swedish label (research/content-volume/digests/variants-*.jsonl).\n"
            "# Story 3.6: the Candlemas motifs (kyndelsmass-*) are corrected after the owner's notes and\n"
            "# have a :hasMotifKind; :contradictsMotif is symmetric and written once per pair. The\n"
            "# other motifs are not reviewed by a person.\n"
            "# Story 3.5: Gemini (gemini-3.8-flash) grouped the sayings that were in no group, dated or\n"
            "# not, into the motifs that say prov:wasAttributedTo agent:gemini, wrote their labels and\n"
            f"# kinds, joined some sayings to Claude's motifs ({v.joined} links) and gave those motifs the\n"
            "# kinds they lacked (research/content-volume/digests/undated-motifs-*.jsonl).\n")
    parents = v.parents
    if parents:
        children, sayings = v.under_parents
        head += ("# Story 3.8: parent motifs (ids fam-*) gather motifs and sayings in no such motif that share\n"
                 "# a broader idea; each child motif points to its parent with :broaderMotif, and the sayings\n"
                 "# linked to a parent with :hasMotif are the members in no child. Each family was proposed\n"
                 "# by the agent it is attributed to and approved by the owner\n"
                 f"# (research/content-volume/digests/parent-motifs-*.jsonl): {parents} parents, {children} child\n"
                 f"# motifs, {sayings} sayings in a family.\n")
    gemini = sum(1 for m in v.motifs if m.origin == "gemini")
    of_parents = f", {parents} parents" if parents else ""
    head += f"# {len(v.motifs)} motifs ({groups} from groups, {gemini} by Gemini{of_parents}), {v.links} :hasMotif links.\n\n"
    out = head + PREFIXES + ("@prefix motif:       <https://example.org/vaderlore/motif/> .\n"
                             "@prefix motif-kind:  <https://example.org/vaderlore/motif-kind/> .\n")
    for m in v.motifs:
        kind = f" ;\n    :hasMotifKind motif-kind:{m.kind}" if m.kind else ""
        agent = m.by or ("gemini" if m.origin == "gemini" else None)
        by = f" ;\n    prov:wasAttributedTo agent:{agent}" if agent else ""
        out += f"\nmotif:{m.id}\n    a :Motif ;\n    rdfs:label {lit(m.label)}{kind}{by} .\n"
    if v.contradictions:
        out += "\n" + "".join(f"motif:{a} :contradictsMotif motif:{b} .\n" for a, b in v.contradictions)
    if v.broader:
        out += "\n" + "".join(f"motif:{a} :broaderMotif motif:{b} .\n" for a, b in v.broader)
    links = sorted((sid, m.id) for m in v.motifs for sid in m.members)
    out += "\n" + "".join(f"saying:{sid} :hasMotif motif:{mid} .\n" for sid, mid in links)
    return out


# --- the report ----------------------------------------------------------------------------

def report(result: Result) -> str:
    atts = [a for s in result.sayings for a in s.attestations]
    per_source = Counter(a.source for a in atts)
    sayings_per_source = Counter(s.source for s in result.sayings)
    no_licence = Counter(a.source for a in atts if not a.licence)
    classes = Counter(s.testability for s in result.sayings)
    movable = [s for s in result.sayings if s.precision == "movable"]
    lines = [
        "# Import report: Swedish sayings (story 3.1)",
        "",
        f"{GENERATED[2:]}",
        "",
        f"Input: `{INPUT_LABEL}`, {result.rows_read} rows. Taken: Swedish, not excluded, strand "
        f"saying, not figurative: {result.rows_taken} rows ({result.figurative} figurative Swedish rows left out).",
        "",
        "## Counts",
        "",
        f"- Sayings written: **{len(result.sayings)}** (files in `graph/sayings/sv/`)",
        f"- Attestations written: **{len(atts)}**",
        f"- Sources written: **{len(result.sources)}** (files in `graph/sources/`)",
        f"- Attestations without a licence (their record states none; plan change log 2026-12-25): **{sum(no_licence.values())}**"
        + "".join(f"\n  - {k}: {v}" for k, v in sorted(no_licence.items())),
        f"- Observable: {sum(1 for s in result.sayings if s.observable)}; not observable: "
        f"{sum(1 for s in result.sayings if not s.observable)}",
        "- Testability class: " + ", ".join(f"{k} {v}" for k, v in sorted(classes.items())),
        f"- Sayings with a calendar day: {sum(1 for s in result.sayings if s.month_day)}, each named from "
        "the almanac table in `vaderlore.daynames`",
        f"- Sayings tied to a movable feast: {len(movable)}; fixed date by majority (named from the table) "
        f"{sum(1 for s in movable if s.day_name_from == 'table')}, feast or weekday recognised "
        f"{sum(1 for s in movable if s.day_name_from == 'movable')} (of them weekdays "
        f"{sum(1 for s in movable if is_weekday(s.day_name))}), unrecognised or several feasts (no day name) "
        f"{sum(1 for s in movable if s.day_name_from == 'movable-unrecognised')}, no feast given "
        f"{sum(1 for s in movable if s.day_name_from is None)}",
        "",
        "| source | attestations | sayings (as primary source) | without licence |",
        "|---|---|---|---|",
    ]
    for src in sorted(per_source):
        lines.append(f"| {src} | {per_source[src]} | {sayings_per_source.get(src, 0)} | {no_licence.get(src, 0)} |")
    lines += ["", "## Rows left out", ""]
    lines.append(f"### Source not on the cleared list (NFR-LIC-04): {len(result.skipped_source)}")
    lines.append("")
    lines.append("Cleared = vetted in spike 1.2 or in the Swedish sources sweep.")
    lines.append("")
    for r in result.skipped_source:
        lines.append(f"- {r['id']} ({r['source']}, unique_id {r['unique_id']}): {r['text']}")
    lines.append("")
    lines.append(f"## Attestations kept without a year (no year given, no publication year to fall back on): {len(result.no_year)}")
    lines.append("")
    for r in result.no_year:
        lines.append(f"- {r['id']} ({r['source']}, record {r.get('record', '')}, unique_id {r['unique_id']}): {r['text']}")
    odd = [s for s in movable if s.day_name_from not in ("movable", "table")]
    lines += ["", f"## Movable-feast sayings with no day name (feast unrecognised, several feasts, or none): {len(odd)}", ""]
    for s in odd:
        lines.append(f"- {s.id}: {s.feast or '(no feast given)'}")
    lines += [
        "",
        "## Rules",
        "",
        "- Wording: the most common normalised text of the saying's rows; ties go to the lowest row id "
        "(the main row, which also gives the primary source and the saying's licence).",
        "- Precision, date, observable flag and theme: majority of the rows. Ties: the more specific "
        "precision; the earliest date; the main row's flag and theme.",
        "- Class: dated (day, movable feast, month, season) → historical-data; undated and observable → "
        "observation; otherwise not-testable. A movable saying whose day is a weekday counts as undated.",
        "- Year: the row's year (archive records); otherwise the source's publication year (books); none when neither is known (the attestation is kept).",
        "- Licence: books Public Domain Mark; Korp CC BY 4.0; Folke the record's licence, none when the "
        "record states none; IFGH forms none. A saying whose main row has no licence gets "
        "rightsstatements.org CNE (copyright not evaluated).",
        "- Day name: a fixed day takes the old almanac name in force just before 1901 from `vaderlore.daynames` "
        "(sourced there). A movable saying whose rows give a fixed month and day by majority is a fixed day: the "
        "date wins over the feast. Otherwise a movable saying takes the majority of its rows' feasts mapped to one "
        "name; a parenthesised gloss such as \"Jul (weekday)\" is stripped first; the weekdays Måndag … Söndag "
        "(any spelling, also \"Fredagen\") are recognised as day names. A feast not recognised, or a string naming "
        "several feasts (\";\", \"/\", \",\" or \" och \"), gets no day name and is listed above.",
        "- Page image (`:hasScan`): the page's image URL from `corpus/<source>/pages/gemini/`, when there is "
        "one, for sources whose page numbers count images.",
        "",
    ]
    return "\n".join(lines)


OTHER_REPORT = "import-report-other-languages.md"


def report_other(result: Result, motifs: Motifs | None = None) -> str:
    """The import report for the sayings in other languages than Swedish (story 3.2)."""
    atts = [a for s in result.sayings for a in s.attestations]
    per_source = Counter(a.source for a in atts)
    sayings_per_source = Counter(s.source for s in result.sayings)
    per_lang = Counter(s.lang for s in result.sayings)
    att_langs = Counter(a.row.get("lang") for a in atts)
    classes = Counter(s.testability for s in result.sayings)
    mixed = [s for s in result.sayings if len({a.row.get("lang") for a in s.attestations}) > 1]
    lines = [
        "# Import report: sayings in other languages than Swedish (story 3.2)",
        "",
        f"{GENERATED_32[2:]}",
        "",
        f"Input: `{INPUT_LABEL}`, {result.rows_read} rows. Taken: not Swedish, not excluded, strand saying, "
        f"not figurative: {result.rows_taken} rows ({result.figurative} figurative rows left out).",
        "",
    ]
    lines += [
        "## Counts",
        "",
        f"- Sayings written: **{len(result.sayings)}** (files in `graph/sayings/<language>/`), each with a "
        "Swedish translation of its main text by Claude, not yet checked by a person",
        "- Sayings per language: " + ", ".join(f"{k} {v}" for k, v in sorted(per_lang.items())),
        f"- Attestations written: **{len(atts)}**; per language of the original: "
        + ", ".join(f"{k} {v}" for k, v in sorted(att_langs.items())),
        f"- Sayings whose attestations are in more than one language (spike 6 merged them): {len(mixed)}",
        f"- Sources written or shared with the Swedish import: **{len(result.sources)}**",
        f"- Observable: {sum(1 for s in result.sayings if s.observable)}; not observable: "
        f"{sum(1 for s in result.sayings if not s.observable)}",
        "- Testability class: " + ", ".join(f"{k} {v}" for k, v in sorted(classes.items())),
        f"- Sayings with a calendar day: {sum(1 for s in result.sayings if s.month_day)}",
    ]
    if motifs is not None:
        groups = sum(1 for m in motifs.motifs if m.origin == "group")
        lines += [
            f"- Motifs (`graph/variants/motifs.ttl`, all languages): **{len(motifs.motifs)}** ({groups} of "
            f"{motifs.groups_read} variant groups, {sum(1 for m in motifs.motifs if m.origin == 'gemini')} motifs by Gemini, "
            f"story 3.5); {motifs.links} `:hasMotif` links, {motifs.joined} of them joined to variant groups by Gemini; largest motif {motifs.largest} sayings; "
            f"{motifs.not_imported} group members not imported",
            f"- Motifs with a kind (story 3.6): {sum(1 for m in motifs.motifs if m.kind)}; pairs of contradicting "
            f"motifs: {len(motifs.contradictions)}",
            *([f"- Of the motifs, {motifs.parents} are parent motifs (story 3.8)"] if motifs.parents else []),
            "- Sayings in a motif / in none, per language, Swedish included: "
            + ", ".join(f"{k} {a}/{b}" for k, (a, b) in motifs.per_language.items()),
        ]
        if motifs.parents:
            children, sayings = motifs.under_parents
            lines.append(f"- Parent motifs (story 3.8): {motifs.parents}, with {children} child motifs and "
                         f"{sayings} sayings in a family")
    lines += ["", "| source | attestations | sayings (as primary source) |", "|---|---|---|"]
    for src in sorted(per_source):
        lines.append(f"| {src} | {per_source[src]} | {sayings_per_source.get(src, 0)} |")
    lines += ["", "## Rows left out", ""]
    lines.append(f"### Source not cleared for the row's language (NFR-LIC-04): {len(result.skipped_source)}")
    lines.append("")
    lines.append("Cleared = a source vetted in spike 1.2 or 1.3. A source vetted for Swedish sayings also clears "
                 "the other-language quotations printed in it. A source limited to named languages clears only "
                 "those: Wiedemann 1876 is cleared for its Estonian sayings only (spike 1.3, ET-1), so its German "
                 "paraphrases are left out.")
    lines.append("")
    for r in result.skipped_source:
        lines.append(f"- {r['id']} ({r['source']}, {r.get('lang')}, unique_id {r['unique_id']}): {r['text']}")
    lines.append("")
    lines.append(f"## Attestations kept without a year: {len(result.no_year)}")
    lines.append("")
    for r in result.no_year:
        lines.append(f"- {r['id']} ({r['source']}, unique_id {r['unique_id']}): {r['text']}")
    movable = [s for s in result.sayings if s.precision == "movable"]
    odd = [s for s in movable if s.day_name_from not in ("movable", "table")]
    lines += ["", f"## Movable-feast sayings with no day name (feast unrecognised, several feasts, or none): {len(odd)}", ""]
    for s in odd:
        lines.append(f"- {s.id} ({s.lang}): {s.feast or '(no feast given)'}")
    lines += [
        "",
        "## Rules",
        "",
        "- As for the Swedish sayings (`graph/sayings/sv/import-report.md`): wording, precision, date, "
        "observable flag, theme, class, day name, year and IDs.",
        "- A saying groups the non-Swedish rows of one `unique_id`; its language (`:hasText` tag and folder) is "
        "its main row's. Each attestation keeps its own row's language tag.",
        "- Translation: `:swedishText` @sv with `:translatedBy agent:claude` and no `:translationCheckedBy`, from "
        "`research/content-volume/digests/translations-*.jsonl`, matched on `unique_id` and the exact main text. "
        "No match stops the import. Attestations keep only their verbatim original.",
        "- Licence: the source's (Public Domain Mark for old books; CC0 for Wander volumes 1, 3 and 4 from the Deutsches Textarchiv, whose CC0 header spike 1.3 G-1 confirms; Public Domain Mark for volumes 2 and 5, the same DTA transcription, public domain by date; "
        "rightsstatements.org NoC-NC for Müldener from the MDZ).",
        "- Year: the source's publication year; the Bauern-Praktik facsimile (1896) gives its text's year, 1508, "
        "except for the later or other texts Hellmann quotes in his introduction (spike 6 note \"not the 1508 "
        "print\"), which get the facsimile's year, 1896.",
        "- Variants: one `:Motif` (Swedish label) per variant group of `digests/variants-*.jsonl` and per "
        "motif of `digests/undated-motifs-*.jsonl`; one `:hasMotif` per member saying. No pairwise `:variantOf`. A motif is a "
        "shared prediction, image or piece of advice; a saying may have several.",
        "",
    ]
    return "\n".join(lines)


# --- running -------------------------------------------------------------------------------

def _is_generated(path: Path) -> bool:
    try:
        with path.open(encoding="utf-8") as f:
            return f.readline().rstrip("\n") in GENERATED_HEADERS
    except OSError:
        return False


def write(result: Result, graph_dir: Path, other: Result | None = None,
          motifs: Motifs | None = None) -> dict[str, int]:
    """Write the Swedish sayings, the other-language sayings (when given), their sources,
    the reports and the motifs. Files this importer wrote earlier in the same
    directories and no longer writes are removed."""
    sayings_root = graph_dir / "sayings"
    sources_dir = graph_dir / "sources"
    files: dict[Path, str] = {}
    directories = {sayings_root / "sv", sources_dir}

    def add(path: Path, content: str) -> None:
        if path.exists() and not _is_generated(path):
            raise FileExistsError(f"{path} exists and was not written by vaderlore-import; refusing to replace it")
        files[path] = content

    for res in (result, other):
        if res is None:
            continue
        for s in res.sayings:
            directories.add(sayings_root / s.lang)
            add(sayings_root / s.lang / f"{s.id}.ttl", saying_turtle(s))
    sources = {info.id: info for res in (result, other) if res is not None for info in res.sources}
    for sid in sorted(sources):
        add(sources_dir / f"{sid}.ttl", source_turtle(sources[sid]))
    files[sayings_root / "sv" / "import-report.md"] = report(result) + "\n"
    if other is not None:
        directories.add(sayings_root)
        files[sayings_root / OTHER_REPORT] = report_other(other, motifs) + "\n"
    if motifs is not None:
        directories.add(graph_dir / "variants")
        add(graph_dir / "variants" / "motifs.ttl", motifs_turtle(motifs))
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
    if other is not None:  # language folders written earlier and now empty of sayings
        directories |= {d for d in sayings_root.iterdir() if d.is_dir()}
    removed = 0
    for directory in sorted(directories):
        for path in sorted(directory.iterdir()):
            if path.is_file() and path not in files and _is_generated(path):
                path.unlink()
                removed += 1
    written = 0
    for path, content in files.items():
        data = content.encode("utf-8")
        if not path.exists() or path.read_bytes() != data:
            path.write_bytes(data)
            written += 1
    return {"written": written, "unchanged": len(files) - written, "removed": removed}


def run(input_path: Path = DEFAULT_INPUT, graph_dir: Path = GRAPH_DIR, corpus: Path = CORPUS_DIR,
        digests: Path = DIGESTS_DIR) -> Result:
    rows = read_input(input_path, digests)
    result = resolve(rows, corpus)
    other = resolve_other(rows, read_translations(digests), corpus)
    comments = read_comments(digests, {r.get("unique_id") for r in rows})
    correct(result.sayings, read_corrections(digests, {r.get("unique_id") for r in rows}))
    not_testable = read_not_testable(digests, {r.get("unique_id") for r in rows})
    for s in result.sayings + other.sayings:
        s.comment = comments.pop(s.unique_id, None)
        if s.unique_id in not_testable:  # a date alone does not make a forecast
            s.testability = TESTABILITY["none"]
    if comments:
        raise ValueError(f"comments on saying(s) that are not imported: {', '.join(sorted(comments))}")
    groups = read_variant_groups(digests)
    grouping = read_undated_grouping(digests, groups)
    if groups and grouping is None:
        raise ValueError(f"{digests} has variant groups but no undated-motifs-*.jsonl: the other sayings would lose their motifs")
    motifs = build_motifs(result.sayings + other.sayings, groups,
                          {r["unique_id"] for r in rows if r.get("unique_id")}, grouping, read_parent_motifs(digests))
    stats = write(result, graph_dir, other, motifs)
    for label, res in (("Swedish", result), ("other languages", other)):
        atts = sum(len(s.attestations) for s in res.sayings)
        print(f"{label}: {len(res.sayings)} sayings, {atts} attestations, {len(res.sources)} sources")
        per_source = Counter(a.source for s in res.sayings for a in s.attestations)
        for src, n in sorted(per_source.items()):
            print(f"  {src}: {n}")
        print(f"  skipped: {len(res.skipped_source)} row(s) from sources not cleared, "
              f"{len(res.no_year)} row(s) kept without a year")
    print(f"Motifs: {len(motifs.motifs)}, {motifs.links} :hasMotif links, largest {motifs.largest} sayings")
    if motifs.parents:
        children, sayings = motifs.under_parents
        print(f"Parent motifs: {motifs.parents}, with {children} child motifs and {sayings} sayings in a family")
    print("Sayings in a motif / in none: " + ", ".join(f"{k} {a}/{b}" for k, (a, b) in motifs.per_language.items()))
    print(f"OK: {stats['written']} files written, {stats['unchanged']} unchanged, {stats['removed']} removed. "
          f"Reports: {graph_dir / 'sayings' / 'sv' / 'import-report.md'}, {graph_dir / 'sayings' / OTHER_REPORT}")
    return result


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="vaderlore-import", description=__doc__.splitlines()[0])
    parser.add_argument("--input", default=str(DEFAULT_INPUT), help="spike 6 sayings.jsonl")
    parser.add_argument("--graph", default=str(GRAPH_DIR), help="graph directory (default: graph/)")
    parser.add_argument("--corpus", default=str(CORPUS_DIR), help="corpus directory, for page images")
    parser.add_argument("--digests", default=str(DIGESTS_DIR), help="folder with removed-*.jsonl, translations-*.jsonl, variants-*.jsonl, undated-motifs-*.jsonl and parent-motifs-*.jsonl")
    args = parser.parse_args(argv)
    run(Path(args.input), Path(args.graph), Path(args.corpus), Path(args.digests))
    return 0


if __name__ == "__main__":
    sys.exit(main())
