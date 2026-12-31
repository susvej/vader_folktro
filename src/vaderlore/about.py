"""The body of "Om sajten" (story 7.10): the dedication, the numbers and graphs computed from
the graph at every build, a few bird sayings with paintings, the handwritten archive pages,
and how the site was made and is tested.

No script and no ``style`` attribute (the Content-Security-Policy refuses both): the charts
are static SVG, styled by classes in ``site.css``. Everything that rests on a node of the
graph is left out when the graph does not hold it, so a small graph still builds."""

from __future__ import annotations

import collections
import math
from datetime import date, timedelta
from html import escape
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import quote

from rdflib import RDFS, Literal, URIRef
from rdflib.namespace import DCTERMS, PROV, SOSA

if TYPE_CHECKING:
    from vaderlore.site import Site

# The pictures, copied to om/ in the built site. The paintings are out of copyright
# (Wikimedia Commons); hand.jpg is a page from ISOF's archive, published by owner decision
# (2026-12-28) with credit and a link to the record.
PICTURES = Path(__file__).with_name("om")

# (picture, alt text, saying, credit, file page on Wikimedia Commons)
BIRDS = (
    ("domherre", "Domherrar med röda bröst bland snötyngda kvistar",
     "domherrar-och-talgoxar-nara-husen-badar-e61a7c",
     "Bruno Liljefors, Vinterlandskap med domherrar, 1891",
     "Bruno Liljefors - Vinterlandskap med domherrar 1891.jpg"),
    ("skata", "En skata på en grind i ett soligt snölandskap", "om-skatan-bygger-hogt-sa-blir-408770",
     "Claude Monet, Skatan, 1868–1869", "Claude Monet - The Magpie - Google Art Project.jpg"),
    ("vinterfaglar", "Orrar som söker mat i djup snö", "da-orren-hors-spela-forstagangen-pa-338c3d",
     "Bruno Liljefors, Vinterlandskap med fåglar, 1929",
     "Bruno Liljefors - Winter landscape with birds 1929.jpg"),
    ("trana", "Tranor vid en myr i skymningen", "if-cranes-appear-early-in-the-23f82b",
     "Bruno Liljefors, Tranor i skymningen, 1921", "Bruno Liljefors - Cranes at dusk 1921.jpg"),
    ("sidensvans", "Akvarell av en sidensvans på en kvist", "sidensvansen-medfor-snart-frost-och-sno-2fb334",
     "Ferdinand von Wright, Sidensvans",
     "Ferdinand von Wright - Bohemian Waxwing - A II 815-2 - Finnish National Gallery.jpg"),
    ("svala", "Akvarell av en ladusvala", "det-blir-regn-nar-svalan-flyger-42cde4",
     "Ferdinand von Wright, Ladusvala",
     "Ferdinand von Wright - Barn Swallow - A II 1721-4 - Finnish National Gallery.jpg"),
)

MONTHS = ("januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti",
          "september", "oktober", "november", "december")
PERIODS = (("1500-tal", 1500, 1599), ("1600-tal", 1600, 1699), ("1800–1849", 1800, 1849),
           ("1850–1899", 1850, 1899), ("1900–1949", 1900, 1949), ("1950–", 1950, 2100))
# Swedish nedteckningar, by the start of the source's name.
SWEDISH_SOURCES = (
    ("Folke: avskrivet av frivilliga", ("isof-folke-weather",)),
    ("Nordiska museets frågelistor", ("korp-",)),
    ("Hildebrandsson 1883 och 1894", ("hildebrandsson-",)),
    ("Bondepraktikan 1662 och 1892", ("bondepraktikan-",)),
    ("Handskrivna blad, nylästa", ("isof-ifgh-forms",)),
    ("Övriga svenska böcker", ("strom-", "wigstrom-", "hylten-", "grip-", "ordspraksboken", "rhodin", "berg-")),
)
VERDICTS = (("Stämmer", "stammer"), ("Stämmer delvis", "stammer-delvis"),
            ("Stämmer inte", "stammer-inte"), ("Kan ej avgöras", "kan-ej-avgoras"))


def link(url: str, inner: str) -> str:
    return f'<a href="{escape(url)}" rel="noreferrer">{inner}</a>'


def num(n: int) -> str:
    return f"{n:,}".replace(",", "\u00a0")


def _local(node: object) -> str:
    return str(node).rsplit("/", 1)[-1]


class Numbers:
    """What the page counts in the graph."""

    def __init__(self, site: Site):
        g, v = site.g, site.v
        self.sayings = len(site.sayings)
        languages = {s: {t.language.split("-")[0] for t in g.objects(s, v.hasText)
                         if isinstance(t, Literal) and t.language} for s in site.sayings}
        self.languages = collections.Counter("no" if x in ("nb", "nn") else x
                                             for found in languages.values() for x in found)
        attestations = set(g.subjects(v.attests, None))
        self.attestations = len(attestations)
        self.sources = collections.Counter(_local(x) for a in attestations for x in g.objects(a, v.hasSource))
        self.periods: collections.Counter = collections.Counter()
        for a in attestations:
            years = sorted(int(str(y)[:4]) for y in g.objects(a, v.attestedDate))
            for name, first, last in PERIODS:
                if years and first <= years[0] <= last:
                    self.periods[name] += 1
        self.day_all: collections.Counter = collections.Counter()
        self.day_sv: collections.Counter = collections.Counter()
        for s in site.sayings:
            if day := g.value(s, v.calendarDay):
                self.day_all[str(day)] += 1
                if "sv" in languages[s]:
                    self.day_sv[str(day)] += 1
        # A year without 29 February: the ring has one stroke a day.
        self.year = [date(2027, 1, 1) + timedelta(i) for i in range(365)]
        self.keys = [f"--{d:%m-%d}" for d in self.year]
        self.on_day = sum(1 for k in self.keys if self.day_all[k])
        self.near = sum(1 for i in range(365)
                        if any(self.day_all[self.keys[(i + j) % 365]] for j in range(-3, 4)))
        self.topics = collections.Counter(str(t) for s in site.sayings for t in g.objects(s, v.hasTopic))
        self.ours: collections.Counter = collections.Counter()
        self.external = 0
        for verdict in set(g.objects(None, v.hasTruthVerdict)):
            if site.is_ours(verdict):
                self.ours[_local(g.value(verdict, v.hasVerdictValue))] += 1
            else:
                self.external += 1
        self.motifs = len(set(g.objects(None, v.hasMotif)))


# --- charts ------------------------------------------------------------------------------

def bars(rows: list[tuple[str, int]], label_width: int, aria: str) -> str:
    """Horizontal bars of one series, each labelled with its value."""
    if not rows:
        return ""
    top, width, step = max(max(n for _, n in rows), 1), 560, 30
    room = width - label_width - 70
    out = f'<svg class="chart" viewBox="0 0 {width} {len(rows) * step}" role="img" aria-label="{escape(aria)}">'
    for i, (name, n) in enumerate(rows):
        x, y, w = label_width, i * step + 6, max(n / top * room, 4)
        out += (f'<g class="mark"><title>{escape(name)}: {num(n)}</title>'
                f'<rect x="0" y="{y - 6}" width="{width}" height="{step}" fill="transparent"/>'
                f'<text x="{x - 10}" y="{y + 14}" text-anchor="end">{escape(name)}</text>'
                f'<path class="bar" d="M{x} {y}h{w - 4:.1f}q4 0 4 4v10q0 4-4 4h-{w - 4:.1f}z"/>'
                f'<text class="val" x="{x + w + 8:.1f}" y="{y + 14}">{num(n)}</text></g>')
    return out + "</svg>\n"


def columns(rows: list[tuple[str, int]], aria: str) -> str:
    top, step, base = max(max(n for _, n in rows), 1), 93, 220
    out = f'<svg class="chart" viewBox="0 0 {step * len(rows)} 250" role="img" aria-label="{escape(aria)}">'
    for i, (name, n) in enumerate(rows):
        h = max(n / top * 185, 4)
        x, y = i * step + 22, base - h
        out += (f'<g class="mark"><title>{name}: {num(n)} nedteckningar</title>'
                f'<rect x="{i * step}" y="0" width="{step}" height="250" fill="transparent"/>'
                f'<path class="bar" d="M{x} {base}v-{h - 4:.1f}q0-4 4-4h40q4 0 4 4v{h - 4:.1f}z"/>'
                f'<text class="val" x="{x + 24}" y="{y - 8:.1f}" text-anchor="middle">{num(n)}</text>'
                f'<text x="{x + 24}" y="242" text-anchor="middle">{name}</text></g>')
    return out + f'<line class="axis" x1="0" x2="{step * len(rows)}" y1="{base}" y2="{base}"/></svg>\n'


def ring(n: Numbers) -> str:
    """The year as a wheel: one stroke a day, its length by the number of sayings."""
    c, inner, outer = 320, 120, 300
    top = max(max(n.day_all.values(), default=0), 1)

    def point(day: float, r: float) -> tuple[str, str]:
        a = day / 365 * 2 * math.pi - math.pi / 2
        return f"{c + r * math.cos(a):.1f}", f"{c + r * math.sin(a):.1f}"

    def length(count: int) -> float:
        return math.sqrt(count / top) * (outer - inner)

    def stroke(day: int, count: int, cls: str) -> str:
        (x1, y1), (x2, y2) = point(day + .5, inner), point(day + .5, inner + length(count) + 2)
        return f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'

    out = ('<svg class="ring" viewBox="-70 0 780 640" role="img" '
           'aria-label="Årshjul: antal ordspråk för varje dag på året">')
    for i, d in enumerate(n.year):
        if d.day == 1:
            (x1, y1), (x2, y2) = point(i, inner - 34), point(i, outer + 8)
            tx, ty = point(i + 15, inner - 24)
            out += (f'<line class="spoke" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
                    f'<text x="{tx}" y="{ty}">{MONTHS[d.month - 1][:3]}</text>')
        k = n.keys[i]
        if n.day_all[k]:
            out += (f'<g class="mark"><title>{d.day} {MONTHS[d.month - 1]}: {n.day_all[k]} ordspråk, '
                    f'varav {n.day_sv[k]} svenska</title>' + stroke(i, n.day_all[k], "all")
                    + (stroke(i, n.day_sv[k], "sv") if n.day_sv[k] else "") + "</g>")
    for i, name in ((32, "Kyndelsmäss"), (358, "Jul"), (174, "Midsommar"), (271, "Mickelsmäss"), (314, "Mårten")):
        count = n.day_all[n.keys[i]]
        if not count:
            continue
        x, y = point(i + .5, min(inner + length(count) + 18, outer + 12))
        cos = math.cos(i / 365 * 2 * math.pi - math.pi / 2)
        anchor = "start" if cos > .3 else "end" if cos < -.3 else "middle"
        out += f'<text class="tag tag-{anchor}" x="{x}" y="{y}">{name}</text>'
    out += (f'<circle class="hub" cx="{c}" cy="{c}" r="{inner}"/>'
            f'<text class="big" x="{c}" y="{c - 6}">{n.near}</text>'
            f'<text x="{c}" y="{c + 24}">av 365 dagar</text>'
            f'<text x="{c}" y="{c + 44}">har ett nära</text>')
    return out + "</svg>\n"


def own_tests(site: Site) -> list[tuple[str, str, float, float, int]]:
    """(test id, title, rate with the sign, rate without it, years) of our own tests."""
    g, v = site.g, site.v
    found = []
    for test, (result, _, _) in sorted(site.tested().items()):
        with_sign, without = g.value(result, v.rateWithSign), g.value(result, v.rateWithoutSign)
        if with_sign is None or without is None:
            continue
        titles = sorted(str(x) for x in g.objects(g.value(result, SOSA.usedProcedure), RDFS.label)
                        if x.language == "sv")
        found.append((test, titles[0] if titles else test, float(with_sign), float(without),
                      int(g.value(result, v.sampleSize))))
    return found


def test_chart(tests: list[tuple[str, str, float, float, int]]) -> str:
    """For each own test: how often the outcome came with and without the sign."""
    width, step = 560, 92
    out = (f'<svg class="chart" viewBox="0 0 {width} {step * len(tests)}" role="img" '
           'aria-label="Våra egna prövningar: hur ofta utfallet kom med och utan tecknet">')
    for i, (_, title, a, b, years) in enumerate(tests):
        y = i * step
        out += f'<text class="val" x="10" y="{y + 18}">{escape(title)}</text>'
        for j, (p, cls, name) in enumerate(((a, "bar", "med tecknet"), (b, "other", "utan tecknet"))):
            top, w = y + 28 + j * 22, max(p / 100 * 390, 4)
            shown = f"{p:.0f} % {name}"
            out += (f'<g class="mark"><title>{escape(title)}: {shown}, {years} år prövade</title>'
                    f'<path class="{cls}" d="M10 {top}h{w - 4:.1f}q4 0 4 4v10q0 4-4 4h-{w - 4:.1f}z"/>'
                    f'<text x="{w + 18:.1f}" y="{top + 14}">{shown}</text></g>')
    return out + "</svg>\n"


# --- sections ----------------------------------------------------------------------------

def painting_credit(credit: str, commons: str) -> str:
    """The painting's maker and title, linked to its file page on Wikimedia Commons."""
    return "Bild: " + link("https://commons.wikimedia.org/wiki/File:" + quote(commons.replace(" ", "_")), escape(credit))


def saying_picture(site: Site, saying: URIRef) -> str:
    """The painting a saying has on "Om sajten", for its own page too."""
    for picture, alt, slug, credit, commons in BIRDS:
        if str(saying) == f"{site.base}saying/{slug}":
            return (f'<figure class="saying-picture"><img src="/om/{picture}.jpg" alt="{escape(alt)}">\n'
                    f'<figcaption class="meta">{painting_credit(credit, commons)}</figcaption></figure>\n')
    return ""


def bird_cards(site: Site) -> str:
    """Bird sayings with paintings. Each shows its wording from the graph, with its source
    and licence (INV-2), and our verdict when there is one."""
    g, v = site.g, site.v
    out = ""
    for picture, alt, slug, credit, commons in BIRDS:
        saying = URIRef(f"{site.base}saying/{slug}")
        if saying not in site.saying_set:
            continue
        wording = sorted((t for t in g.objects(saying, v.hasText) if isinstance(t, Literal)), key=str)
        swedish = sorted((t for t in g.objects(saying, v.swedishText) if t.language == "sv"), key=str)
        shown = escape(str((swedish or wording)[0]))
        notes = ""
        if swedish:
            original = wording[0]
            notes += (f'<p>Original: <span lang="{escape(original.language or "")}">{escape(str(original))}</span></p>\n'
                      f'<p class="meta">{site.translation_note(saying).capitalize()}.</p>\n')
        for verdict in sorted(g.objects(saying, v.hasTruthVerdict), key=str):
            if site.is_ours(verdict):
                value = site.label(g.value(verdict, v.hasVerdictValue))
                notes += f"<p>Vår bedömning: <strong>{value}</strong> ({site.review_status(verdict)}).</p>\n"
        sources = {s for a in g.subjects(v.attests, saying) for s in g.objects(a, v.hasSource)}
        for source in site.sorted_sources(sources):
            copies = sorted(g.objects(source, DCTERMS.source), key=str)
            name = site.label(source)
            notes += (f'<p class="meta">Källa: {link(str(copies[0]), name) if copies else name}. '
                      f"Licens: {site.licences(source)}.</p>\n")
        out += (f'<figure class="bird"><img src="/om/{picture}.jpg" alt="{escape(alt)}" loading="lazy">\n'
                f'<figcaption><q>{shown}</q>\n{notes}<p><a href="/{escape(site.page_path(saying))}">'
                f'Mer om ordspråket</a></p>\n<p class="meta">{painting_credit(credit, commons)}</p>'
                "</figcaption></figure>\n")
    return out


def handwritten(site: Site, n: Numbers) -> str:
    source = URIRef(f"{site.base}source/isof-ifgh-forms")
    if source not in site.sources:
        return ""
    folke = "https://sok.folke.isof.se/"
    return f"""<div class="two top">
<figure class="hand">{link(folke + "records/1716", '<img src="/om/hand.jpg" alt="Handskriven blankett från Beateberg 1926 med väderleksmärken, understrukna med blå krita" loading="lazy">')}
<figcaption class="meta">Beateberg, Västergötland, 1926. Berättat av Albertina Andersson, född 1859, och upptecknat av Margit Sjöberg.
{link("https://www.isof.se/", "Institutet för språk och folkminnen (Isof)")}, IFGH 736, s. 106. Licens: {site.licences(source)}.</figcaption></figure>
<div>
<p>På 1920- och 30-talen gick folkminnesupptecknare runt i socknarna och skrev ner vad de äldre mindes,
för hand, på förtryckta blad. Många av bladen hade aldrig skrivits av. Nu har <strong>138 handskrivna blad</strong>
lästs direkt från bilderna, och de gav <strong>{num(n.sources["isof-ifgh-forms"])} väderordspråk</strong> till sajten.</p>
<blockquote><p>”När röken slår ned blir det regn. Likaså när svalorna flyger lågt. Svalorna ligger på sjöbottnen om vintern, sa de gamla.”</p></blockquote>
<p>Om svalorna och regnet fick Albertina Andersson delvis rätt, enligt vår bedömning. Om sjöbottnen hade de gamla fel.</p>
<p>Ytterligare <strong>{num(n.sources["isof-folke-weather"])} nedteckningar</strong> kommer från handskrifter som frivilliga har skrivit av i Isofs arkiv {link(folke, "Folke")}.</p>
<p class="meta">Bladen är lästa av en AI och ännu inte kontrollerade av en människa.</p>
</div>
</div>
"""


def made(site: Site, n: Numbers) -> str:
    """How the site was made, what it draws on, and how sayings and the site are tested."""
    smhi = "https://www.smhi.se/"
    tests = own_tests(site)
    databases = (
        (f"{link(smhi, 'SMHI')} och {link('https://www.uu.se/', 'Uppsala universitet')}",
         link(smhi + "data/temperatur-och-vind/temperatur/uppsalas-temperaturserie", "Uppsalas temperaturserie")
         + ", dag för dag sedan 1722"),
        (f"{link('https://bolin.su.se/', 'Bolincentret')}, {link('https://www.su.se/', 'Stockholms universitet')}",
         link("https://bolin.su.se/data/stockholm-historical-temps-daily", "Stockholms temperaturserie")
         + " sedan 1756"),
        (link(smhi + "data/hitta-data-for-en-plats/ladda-ner-vaderobservationer/", "SMHI öppna data"),
         "nederbörd och snödjup i Stockholm och Uppsala, och dagens väder"),
        (f"{link('https://www.isof.se/', 'Isof')}, arkivtjänsten {link('https://sok.folke.isof.se/', 'Folke')}",
         "folkminnesuppteckningar, avskrivna och handskrivna"),
        (link("https://spraakbanken.gu.se/", "Språkbanken Text") + " (Korp)",
         f"svaren på {link('https://www.nordiskamuseet.se/', 'Nordiska museets')} "
         f"{link('https://spraakbanken.gu.se/en/resources/fragelistor', 'frågelistor')}"),
        (f"{link('https://litteraturbanken.se/', 'Litteraturbanken')}, {link('https://runeberg.org/', 'Project Runeberg')}, "
         f"{link('https://archive.org/', 'Internet Archive')} med flera", "gamla tryckta böcker"),
    )
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>\n" for a, b in databases)
    ours = sum(n.ours.values())
    verdicts = bars([(name, n.ours[key]) for name, key in VERDICTS], 140, "Våra bedömningar") if ours else ""
    proved = ""
    if tests:
        links = ", ".join(f'<a href="/test/{escape(t[0])}">{escape(t[1])}</a>' for t in tests)
        proved = f"""<p>{len(tests)} ordspråk har vi prövat själva mot mätningar. Reglerna skrivs ner och sparas
<em>innan</em> något resultat räknas fram, så att man inte kan flytta målet i efterhand. Sedan jämförs hur
ofta utfallet kom de år då tecknet fanns med de år då det inte fanns.</p>
{test_chart(tests)}<p>Staplar som är nästan lika långa betyder att tecknet inte säger så mycket. Är stapeln med
tecknet kortare har det oftare gått tvärtom. Metod, data och år för år: {links}.</p>
"""
    return f"""<h2>Så har sajten gjorts</h2>
<p>Susanne har byggt sajten tillsammans med {link("https://claude.com/", "<strong>Claude</strong>")} (AI). Susanne har bestämt vad sajten ska vara och vad som får stå på den.
Claude har skrivit programmen, letat källor och gjort det mesta av läsandet.</p>
<div class="table-scroll"><table>
<thead><tr><th scope="col">Arbete</th><th scope="col">Vem</th></tr></thead>
<tbody>
<tr><td>Hitta väderordspråken i källorna</td><td>Claude</td></tr>
<tr><td>Översätta till svenska</td><td>Claude</td></tr>
<tr><td>Skriva om på dagens svenska och förklara</td><td>mest {link("https://deepmind.google/technologies/gemini/", "Gemini")} (AI)</td></tr>
<tr><td>Räkna, kontrollera och bygga sidorna</td><td>vanliga program, utan AI</td></tr>
<tr><td>Bestämma, rensa och stickprovsgranska</td><td>Susanne</td></tr>
</tbody></table></div>
<p>Det mesta är alltså <strong>inte granskat av en människa</strong>. Varje sida säger vad som gäller för just den.</p>
<p>Innehållet ligger inte i en vanlig databas utan i en kunskapsgraf av öppna textfiler (RDF) i ett
{link("https://github.com/susvej/vader_folktro", "publikt git-arkiv, github.com/susvej/vader_folktro")}.
Sajten byggs om från filerna.</p>

<h3>Databaser och arkiv som sajten hämtar från</h3>
<div class="table-scroll"><table>
<thead><tr><th scope="col">Källa</th><th scope="col">Vad vi använder</th></tr></thead>
<tbody>
{rows}</tbody></table></div>
<p>Varje källa står med sin licens på sidan <a href="/kallor">Källor</a>.</p>

<h3>Hur ett ordspråk prövas</h3>
<p>Ordspråk prövas inte ord för ord. Vi skiljer på vad det säger <strong>ordagrant</strong> och vilket
<strong>testbart</strong> påstående som går att undersöka. Först ser vi vad andra redan har prövat.
{num(n.external)} sådana bedömningar är citerade, med källa och hur trovärdig den är. Våra egna
{ours} bedömningar bygger oftast på dem, och de flesta är utkast som ännu väntar på granskning.</p>
{verdicts}{proved}
<h3>Hur själva sajten testas</h3>
<p>Varje ändring går igenom samma kontroller innan den publiceras:</p>
<ul>
<li><strong>Över 500 automatiska tester</strong> av programmen.</li>
<li><strong>En kontroll av hela innehållet:</strong> varje ordspråk måste ha källa, licens, ämne och uppgift om vem som tagit fram det. Saknas något byggs sajten inte.</li>
<li><strong>Byggprov:</strong> samma innehåll ska ge exakt samma sidor, byte för byte.</li>
<li><strong>Stickprov:</strong> det en AI har läst eller sorterat jämförs med facit innan man litar på det.</li>
</ul>
"""


def body(site: Site) -> str:
    from vaderlore.site import LOGO_SIZE, SITE_NAME, TOPIC_LABELS, language_name

    n = Numbers(site)
    email = escape(site.config.email)
    ranked = sorted(n.languages.items(), key=lambda x: (-x[1], x[0]))
    chips = "".join(f"<li>{escape(language_name(c))} <b>{num(k)}</b></li>" for c, k in ranked[10:])
    topics = sorted(((TOPIC_LABELS[t], k) for t, k in n.topics.items() if t in TOPIC_LABELS and k >= 10),
                    key=lambda x: (-x[1], x[0]))
    swedish = [(name, sum(k for s, k in n.sources.items() if s.startswith(prefixes)))
               for name, prefixes in SWEDISH_SOURCES]
    swedish = sorted((x for x in swedish if x[1]), key=lambda x: -x[1])
    facts = ((n.sayings, "väderordspråk"), (n.attestations, "nedteckningar av dem"), (len(n.languages), "språk"),
             (len(n.sources), "källor och band, 1508 till 1900-talet"), (n.on_day, "dagar på året har ett eget ordspråk"))
    numbers = "".join(f"<li><b>{num(k)}</b>{e}</li>\n" for k, e in facts)
    birds = bird_cards(site)
    animals = f"""<h2>Fåglarna vet något. Eller?</h2>
<p>Djuren är det vanligaste ämnet av alla. Här är några av fåglarna, i det väder de förebådar.</p>
<div class="birds">
{birds}</div>
""" if birds else ""
    hand = handwritten(site, n)
    more = (f'<p>Engelska, tyska och svenska är störst, men i böckernas hörn finns också de här:</p>\n'
            f'<ul class="chips">{chips}</ul>\n') if chips else ""
    return f"""<div class="about">
<div class="band red"><div class="wrap">
<div class="two">
<div>
<img class="logo" src="/logo.png" alt="Sajtens logotyp: sol, moln och vind över ett landskap, under en väderflöjel" width="{LOGO_SIZE[0]}" height="{LOGO_SIZE[1]}">
<h1>Om sajten</h1>
<p class="lede">Den här sajten är gjord till <strong>Kerstin V</strong>, pensionerad meteorolog, av hennes dotter <strong>Susanne V</strong>.</p>
<p>Folk har alltid försökt läsa vädret: i svalornas flykt, i röken ur skorstenen, i hur det var på sjusovaredagen.
Här samlas de iakttagelserna, från Sverige och från resten av världen, så att en som har ägnat sitt yrkesliv
åt väder kan se vad andra trodde att de visste om det. Och så prövar vi om det stämmer.</p>
<p>{escape(SITE_NAME)} samlar väderspråk på svenska och andra språk, prövar dem mot tidigare arbete, mätdata och
observationer, och berättar om väder som påverkat historien. Varje påstående har en källa, och varje källa
visas med sin licens.</p>
</div>
<figure class="wheel">{ring(n)}<figcaption>Varje streck är en dag på året. Ju längre streck, desto fler ordspråk. I mitten: dagar med ett ordspråk inom tre dagar.
<span class="key all"></span> alla språk <span class="key sv"></span> svenska</figcaption></figure>
</div>
<ul class="nums">
{numbers}</ul>
</div></div>

<div class="band"><div class="wrap">
{animals}<h3>Vad ordspråken handlar om</h3>
<p>Ett ordspråk kan höra till flera ämnen.</p>
{bars(topics, 190, "Antal ordspråk per ämne")}</div></div>

<div class="band alt"><div class="wrap">
<h2>{"Handskrivet, och knappt läst av någon" if hand else "Nedteckningarna"}</h2>
{hand}<div class="two top">
<div><h3>Var de svenska ordspråken kommer från</h3>
<p>Nedteckningar per källa. Arkiven, med vanligt folks egna svar, ger fler nedteckningar än böckerna.</p>
{bars(swedish, 240, "Svenska nedteckningar per källa")}</div>
<div><h3>När de skrevs ner</h3>
<p>Alla språk. Den stora insamlingsvågen var 1800-talets senare hälft.</p>
{columns([(name, n.periods[name]) for name, _, _ in PERIODS], "Nedteckningar per period")}</div>
</div>
</div></div>

<div class="band"><div class="wrap">
<h2>{len(n.languages)} språk</h2>
<div class="two top">
<div>{bars([(language_name(c), k) for c, k in ranked[:10]], 130, "Ordspråk per språk")}</div>
<div>{more}<p>Ordspråken på andra språk har en svensk översättning. {num(n.motifs)} motiv knyter ihop dem som säger
samma sak, så att man kan se att bönder i Polen, Island och Småland har tittat efter samma tecken.</p></div>
</div></div></div>

<div class="band alt"><div class="wrap">
{made(site, n)}</div></div>

<div class="band"><div class="wrap">
<h2>Bra att veta</h2>
<p>Sajten är en vanlig webbplats utan inloggning, kakor eller spårning. Startsidan har två små egna skript:
ett läser dagens datum i din webbläsare för att visa dagens ordspråk, det andra hämtar dagens väder från en
fil på den här webbplatsen (din webbläsare kontaktar inte SMHI). Sidan Alla ordspråk har ett skript som
filtrerar listan, och sidan Väderhistoria ett som filtrerar händelserna. Inget av dem sparar något eller skickar uppgifter om dig, och din gissning och dina val
stannar på sidan. Den ligger på
{link("https://pages.github.com/", "GitHub Pages")}: GitHub (USA) för vanliga serverloggar med besökarnas
IP-adresser, som vi själva inte ser.</p>
<p>Rättelser och synpunkter tas tacksamt emot på <a href="mailto:{email}">{email}</a>.</p>
<p class="meta">Målningarna är fria från upphovsrätt och hämtade från
{link("https://commons.wikimedia.org/", "Wikimedia Commons")}; de är beskurna här. Gammal stavning är bevarad i citaten.</p>
{site.precedent()}</div></div>
</div>
"""
