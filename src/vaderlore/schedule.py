"""The static year schedule: which saying, and which history item, belongs to which day
(FR-CNT-10, FR-WEB-02; story 7.2).

  uv run vaderlore-schedule candidates             about 8 candidates per day, by rule
  uv run vaderlore-schedule rank --month 2         Gemini ranks one month (all months without --month)
  uv run vaderlore-schedule page                   the local review page where the owner approves
  uv run vaderlore-schedule store --month 1        approved decisions to graph/schedule/<year>.ttl

Every command takes ``--year`` (default 2027). Work files (candidates, ranking, saved
Gemini responses, the decision file) are kept in
research/content-volume/imports/schedule-<year>/, so a rerun gives the same proposal
without paying again. Nothing in the schedule is chosen at run time: the lookup
``items_for`` reads the stored slots, and falls back to a saying fixed by the date.

How a day is filled, best step first: a saying of the day itself (a fixed date or a movable
feast), then of a day within 3 days (the nearest first), then of the month, then of the
season, then an observable saying tied to no date. Within a step: Swedish, then Nordic, then
other languages. A variant group (the sayings of one motif) is used at most once in a year,
and no group used in an earlier stored year is used again. No two candidates of the proposal
share a group, so choosing any alternative keeps that rule.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from dataclasses import dataclass, field
from datetime import date, timedelta
from functools import cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from rdflib import RDF, Graph, URIRef
from rdflib.namespace import RDFS

from vaderlore.daynames import DAY_NAMES, day_name, is_weekday, movable_feast, swedish_date
from vaderlore.graph import GRAPH_DIR, REPO_ROOT, LoadedGraph, load, vocab

CONTENT_VOLUME = REPO_ROOT / "_bmad-output" / "initiative-vaderlore-och-historia" / "research" / "content-volume"
YEAR = 2027
PER_DAY = 8  # candidates per day
SHOWN = 5  # the proposal and four alternatives
NEAR_DAYS = 3
STEPS = ("day", "near", "month", "season", "any")
NORDIC = ("da", "no", "nb", "nn", "is", "fo", "fi")
SEASONS = {"winter": (12, 1, 2), "spring": (3, 4, 5), "summer": (6, 7, 8), "autumn": (9, 10, 11)}
# The EDTF season codes (:hasDate of a season event).
EDTF_SEASONS = {"21": "spring", "22": "summer", "23": "autumn", "24": "winter"}
EVENT_ORDER = ("day", "month", "season")
APPROVER = "susanne"


def season_of(month: int) -> str:
    return next(name for name, months in SEASONS.items() if month in months)


def dates_of(year: int) -> list[date]:
    first = date(year, 1, 1)
    return [first + timedelta(n) for n in range((date(year + 1, 1, 1) - first).days)]


# --- movable feasts ------------------------------------------------------------------------


def easter(year: int) -> date:
    """Easter Sunday in the Gregorian calendar (the anonymous Gregorian computus)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7  # noqa: E741
    m = (a + 11 * h + 19 * l) // 433
    month = (h + l - 7 * m + 90) // 25
    return date(year, month, (h + l - 7 * m + 33 * month + 19) % 32)


# Days from Easter Sunday, by the names ``daynames.movable_feast`` returns.
FROM_EASTER = {
    "Fastlagen": -47, "Askonsdagen": -46, "Fastan": -46, "Palmsöndagen": -7, "Dymmelveckan": -6,
    "Dymmelonsdagen": -4, "Skärtorsdagen": -3, "Långfredagen": -2, "Påskafton": -1, "Påskdagen": 0,
    "Annandag påsk": 1, "Vita söndag": 7, "Bönsöndagen": 35, "Kristi himmelsfärdsdag": 39,
    "Pingstafton": 48, "Pingstdagen": 49, "Annandag pingst": 50, "Trefaldighetssöndagen": 56,
    "Kristi lekamens dag": 60,
}


def feast_date(name: str, year: int) -> date | None:
    """The date of a movable feast in ``year``; ``None`` for a weekday or an unknown name."""
    if name in FROM_EASTER:
        return easter(year) + timedelta(FROM_EASTER[name])
    if name == "Advent":  # the first Sunday of Advent: the fourth Sunday before Christmas
        eve = date(year, 12, 24)
        return eve - timedelta((eve.weekday() + 1) % 7 + 21)
    if name == "Juldagen":
        return date(year, 12, 25)
    if name == "Nyårsdagen":
        return date(year, 1, 1)
    return None


# --- the sayings and events --------------------------------------------------------------


@dataclass(frozen=True)
class Saying:
    id: str
    lang: str
    text: str
    swedish: str
    calendar: tuple[int, int] | None  # (month, day)
    feasts: tuple[str, ...]  # movable feasts, not weekdays
    observable: bool
    groups: frozenset[str]  # motifs; a saying without a motif is its own group
    precision: str = "none"  # none, month, season, movable, day
    month: int | None = None
    season: str = ""
    attestations: int = 1

    @property
    def tier(self) -> int:
        return 0 if self.lang == "sv" else 1 if self.lang in NORDIC else 2


@dataclass(frozen=True)
class Event:
    id: str
    label: str
    precision: str  # day, month, season
    year: int
    month: int | None = None
    day: int | None = None
    season: str = ""


def unique_ids(graph_dir: Path) -> dict[str, str]:
    """{saying id: unique_id}, from the header comment of each imported saying file."""
    out = {}
    for path in (graph_dir / "sayings").rglob("*.ttl"):
        with path.open(encoding="utf-8") as f:
            head = f.read(600)
        if found := re.search(r"^#.*unique_id ([^\s,)]+)", head, re.M):
            out[path.stem] = found[1]
    return out


def dating(path: Path) -> dict[str, dict]:
    """{unique_id: row} of unique-sayings.jsonl: month, season and precision, which the graph lacks."""
    out = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                row = json.loads(line)
                out[row["unique_id"]] = row
    return out


def _local(node, base: str, kind: str) -> str:
    return str(node).removeprefix(f"{base}{kind}/")


def read_sayings(loaded: LoadedGraph, graph_dir: Path = GRAPH_DIR, rows: Path | None = None) -> dict[str, Saying]:
    """The sayings of the graph, dated by ``rows`` (unique-sayings.jsonl) when given."""
    g, v = loaded.data, vocab(loaded.base)
    uids = unique_ids(graph_dir) if rows else {}
    by_uid = dating(rows) if rows else {}
    out = {}
    for node in g.subjects(RDF.type, v.Saying):
        sid = _local(node, loaded.base, "saying")
        text = next(iter(sorted(g.objects(node, v.hasText), key=str)))
        swedish = text if text.language == "sv" else next(
            (t for t in g.objects(node, v.swedishText) if t.language == "sv"), text)
        day = g.value(node, v.calendarDay)
        names = {movable_feast(str(n)) for n in g.objects(node, v.dayName)}
        feasts = tuple(sorted(n for n in names if n and not is_weekday(n) and feast_date(n, YEAR)))
        row = by_uid.get(uids.get(sid), {})
        precision = row.get("precision") or "none"
        if any(is_weekday(n) for n in names) and not day and not feasts:
            precision = "none"  # weekday sayings count as undated
        out[sid] = Saying(
            id=sid, lang=text.language or "und", text=str(text), swedish=str(swedish),
            calendar=(int(str(day)[2:4]), int(str(day)[5:7])) if day else None,
            feasts=feasts if not day else (),
            observable=str(g.value(node, v.observable)) == "true",
            groups=frozenset(_local(m, loaded.base, "motif") for m in g.objects(node, v.hasMotif))
            or frozenset([f"saying:{sid}"]),
            precision=precision, month=row.get("month"), season=row.get("season") or "",
            attestations=row.get("n_attestations") or 1,
        )
    return out


def read_events(loaded: LoadedGraph) -> dict[str, Event]:
    """The events that can be scheduled: dated to a day, a month or a season."""
    g, v = loaded.data, vocab(loaded.base)
    out = {}
    for node in g.subjects(RDF.type, v.WeatherRelatedEvent):
        precision = str(g.value(node, v.hasDatePrecision)).rsplit("/", 1)[-1]
        if precision not in EVENT_ORDER:
            continue
        parts = re.match(r"(-?\d+)(?:-(\d+))?(?:-(\d+))?", str(g.value(node, v.hasDate))).groups()
        eid = _local(node, loaded.base, "event")
        label = next((str(x) for x in g.objects(node, RDFS.label) if x.language == "sv"), eid)
        out[eid] = Event(
            id=eid, label=label, precision=precision, year=int(parts[0]),
            month=int(parts[1]) if precision != "season" else None,
            day=int(parts[2]) if precision == "day" else None,
            season=EDTF_SEASONS[parts[1]] if precision == "season" else "",
        )
    return out


# --- rules ---------------------------------------------------------------------------------


def day_dates(saying: Saying, year: int) -> list[tuple[date, bool]]:
    """The dates ``saying`` is tied to in ``year``: (date, whether it is a movable feast)."""
    if saying.calendar:
        month, day = saying.calendar
        try:
            return [(date(year, month, day), False)]
        except ValueError:  # 29 February outside a leap year
            return []
    return [(d, True) for name in saying.feasts if (d := feast_date(name, year))]


def distance(a: date, b: date) -> int:
    """Days between two dates of one year, also counting across New Year."""
    gap = abs((a - b).days)
    return min(gap, len(dates_of(a.year)) - gap)


def fit_of(saying: Saying, on: date) -> tuple[str, int]:
    """(step, distance) of a saying for a date. A saying that matches no rule is ``any``."""
    tied = day_dates(saying, on.year)
    if tied:
        gap = min(distance(on, d) for d, _ in tied)
        if gap == 0:
            return "day", 0
        if gap <= NEAR_DAYS:
            return "near", gap
    elif saying.precision == "month" and saying.month == on.month:
        return "month", 0
    elif saying.precision == "season" and saying.season == season_of(on.month):
        return "season", 0
    return "any", 0


def short_id(sid: str) -> str:
    """The code the review page shows for a saying: the last part of an imported saying's ID
    (six characters, shared by very few), or the whole ID of a hand-written one."""
    tail = sid.rsplit("-", 1)[-1]
    return tail if re.fullmatch(r"[0-9a-f]{6}", tail) else sid


def quality(saying: Saying) -> tuple:
    """Which of the sayings of one step the script offers first: observable, of a readable
    length, widely attested; then a fixed scramble, so one source does not fill a month."""
    awkward = not 15 <= len(saying.swedish) <= 140
    return (not saying.observable, awkward, -saying.attestations, hashlib.sha1(saying.id.encode()).hexdigest())


def pools(sayings: dict[str, Saying], year: int) -> dict[date, dict[str, list[tuple[int, str]]]]:
    """For each date and step, the sayings that fit, best first, as (distance, id)."""
    dates = dates_of(year)
    by_month = {m: [] for m in range(1, 13)}
    by_season = {s: [] for s in SEASONS}
    undated: list[Saying] = []
    tied: dict[date, list[tuple[int, int, bool, Saying]]] = {d: [] for d in dates}
    for saying in sayings.values():
        days = day_dates(saying, year)
        if days:
            gaps: dict[date, tuple[int, bool]] = {}
            for on, movable in days:
                for offset in range(-NEAR_DAYS, NEAR_DAYS + 1):
                    near = on + timedelta(offset)
                    if near.year != year:
                        near = near.replace(year=year)
                    if near not in gaps or abs(offset) < gaps[near][0]:
                        gaps[near] = (abs(offset), movable)
            for on, (gap, movable) in gaps.items():
                tied[on].append((gap, saying.tier, not movable, saying))
        elif saying.calendar or saying.feasts:
            continue
        elif saying.precision == "month" and saying.month:
            by_month[saying.month].append(saying)
        elif saying.precision == "season" and saying.season in by_season:
            by_season[saying.season].append(saying)
        elif saying.precision == "none" and saying.observable:
            undated.append(saying)
    order = lambda items: [(0, s.id) for s in sorted(items, key=lambda s: (s.tier, quality(s)))]  # noqa: E731
    by_month = {m: order(v) for m, v in by_month.items()}
    by_season = {s: order(v) for s, v in by_season.items()}
    undated_ids = order(undated)
    out = {}
    for d in dates:
        ranked = sorted(tied[d], key=lambda t: (t[0], t[1], t[2], quality(t[3])))
        out[d] = {
            "day": [(0, s.id) for gap, _, _, s in ranked if gap == 0],
            "near": [(gap, s.id) for gap, _, _, s in ranked if gap],
            "month": by_month[d.month],
            "season": by_season[season_of(d.month)],
            "any": undated_ids,
        }
    return out


def events_for(events: dict[str, Event], on: date) -> list[tuple[str, str]]:
    """The events that can be the history item of a date, as (precision, id): a day event on
    its own day; a month or season event on the 1st of the month or of each month of the season."""
    out = []
    for e in events.values():
        if e.precision == "day":
            match = (e.month, e.day) == (on.month, on.day)
        elif on.day != 1:
            match = False
        elif e.precision == "month":
            match = e.month == on.month
        else:
            match = on.month in SEASONS[e.season]
        if match:
            out.append((e.precision, e.id))
    return sorted(out, key=lambda x: (EVENT_ORDER.index(x[0]), events[x[1]].year, x[1]))


def build_candidates(sayings: dict[str, Saying], events: dict[str, Event], year: int,
                     used: set[str] = frozenset(), per_day: int = PER_DAY) -> dict[str, dict]:
    """Up to ``per_day`` candidates for every date, no two of which share a variant group.

    Filled in rounds: every day gets its first candidate before any day gets its second.
    Within a round the steps are taken in order, so every day of a saying gets it before a
    nearby day can, and days with the fewest sayings at a step choose first."""
    all_pools = pools(sayings, year)
    chosen: dict[date, list[dict]] = {d: [] for d in all_pools}
    used = set(used)
    start: dict[tuple, int] = {}  # where to go on looking in a pool: what is before is used up
    for round_ in range(per_day):
        for step in STEPS:
            waiting = sorted((d for d in chosen if len(chosen[d]) == round_),
                             key=lambda d: (len(all_pools[d][step]), d))
            for d in waiting:
                pool = all_pools[d][step]
                key = (step, d.month if step == "month" else season_of(d.month) if step == "season"
                       else None if step == "any" else d)
                for i in range(start.get(key, 0), len(pool)):
                    gap, sid = pool[i]
                    if sayings[sid].groups & used:
                        continue
                    used |= sayings[sid].groups
                    chosen[d].append({"id": sid, "fit": step, "distance": gap})
                    start[key] = i + 1
                    break
                else:
                    start[key] = len(pool)
    return {
        d.isoformat(): {
            "sayings": sorted(chosen[d], key=lambda c: (STEPS.index(c["fit"]), c["distance"], sayings[c["id"]].tier)),
            "events": [eid for _, eid in events_for(events, d)],
        }
        for d in sorted(chosen)
    }


def ordered(candidates: list[dict], sayings: dict[str, Saying], ranking: dict | None) -> list[dict]:
    """A day's candidates, the proposal first: those Gemini found unfit last; then by step,
    distance and language; Gemini's order decides among equals."""
    ranking = ranking or {}
    position = {sid: n for n, sid in enumerate(ranking.get("order", []))}
    unfit = set(ranking.get("unfit", []))
    return sorted(candidates, key=lambda c: (
        c["id"] in unfit, STEPS.index(c["fit"]), c["distance"], sayings[c["id"]].tier,
        position.get(c["id"], len(position))))


def used_groups(loaded: LoadedGraph, sayings: dict[str, Saying], before: int) -> set[str]:
    """The variant groups of the stored schedules of the years before ``before``."""
    g, v = loaded.data, vocab(loaded.base)
    used: set[str] = set()
    for slot in g.subjects(RDF.type, v.ScheduleSlot):
        if date.fromisoformat(str(g.value(slot, v.scheduledOn))).year < before:
            sid = _local(g.value(slot, v.scheduledSaying), loaded.base, "saying")
            used |= sayings[sid].groups if sid in sayings else set()
    return used


# --- the lookup --------------------------------------------------------------------------


@dataclass(frozen=True)
class DayItems:
    saying: URIRef | None
    event: URIRef | None
    scheduled: bool  # False: a fallback saying, no slot is stored for the date


# A fallback saying can turn up on any day, so its wording must not name a month, season,
# feast or day, nor point back to something said before it. Strict on purpose: the pool has
# many more sayings than it needs.
_TIED = re.compile(
    r"\b(januari|februari|mars|april|maj|juni|juli|augusti|september|oktober|november|december"
    r"|jan|febr?|sept?|okt|nov|dec|jul\w*|påsk\w*|pingst\w*|advent\w*|midsom\w*|nyår\w*|fast(an|lag\w*)"
    r"|vår\w*|\w*sommar\w*|\w*somr\w*|\w*höst\w*|\w*vinter\w*|\w*veck(a|an|or|orna)|äfven|även|också|nämligen|\w*mäss\w*|\w*mässan?|\w+dag(en|ar|arna|s)?"
    r"|lucia|mårten|mickel\w*|mikael\w*|olof\w*|denna|dessa|detta|sådan\w*|samma dag|dagen)\b",
    re.IGNORECASE)
_LEADS_ON = ("Men ", "Och ", "Eller ", "Då ", "Också ", "Även ", "Likaså ", "Dock ", "Annars ", "Så ", "Ty ", "Å ", "Det var ", "Detsamma ", "Emot ")
# Someone named only by a pronoun, or a contrast with something unsaid, needs what came before.
_SOMEONE = re.compile(r"\b(han|hon|honom|henne|hans|hennes|de|di|dem|deras|jag|mig|vi|oss|däremot)\b", re.IGNORECASE)
_NOT_PLAIN = re.compile(r'[\d()\[\]"”“:;=_*]')
# It must also read as a sign, "when this, then that", which keeps out remarks, advice about
# farm work and comments on the lore itself.
_SIGN = re.compile(r"(När|Om|Ju|Blir|Är|Går|Regnar|Faller|Syns|Höres|Bygger|Flyger|Följer|Surrar|Skriker|Står"
                   r"|Gal|Sjunger|Spärrar|Röd\w*|Stor\w*|Många)\b")
FALLBACK_SIZE = 90
FALLBACK_LENGTH = (25, 150)  # characters
ROWS = CONTENT_VOLUME / "unique-sayings.jsonl"


def plain_and_undated(wording: str) -> bool:
    """Whether ``wording`` is a short whole sentence that stands on its own on any day."""
    return (FALLBACK_LENGTH[0] <= len(wording) <= FALLBACK_LENGTH[1]
            and bool(_SIGN.match(wording)) and wording[-1] in ".!"
            and not wording.startswith(_LEADS_ON)
            and not _NOT_PLAIN.search(wording) and not _TIED.search(wording) and not _SOMEONE.search(wording))


@cache
def _dated_ids(graph_dir: Path, rows: Path) -> frozenset[str]:
    """The sayings that ``rows`` ties to a month, season, movable feast or day."""
    by_uid = dating(rows)
    return frozenset(sid for sid, uid in unique_ids(graph_dir).items()
                     if (by_uid.get(uid, {}).get("precision") or "none") != "none")


def fallback_sayings(graph: Graph, base: str | None = None, graph_dir: Path = GRAPH_DIR,
                     rows: Path = ROWS) -> list[URIRef]:
    """At most ``FALLBACK_SIZE`` observable Swedish sayings tied to no day, month, season or
    feast, in a fixed order that does not follow the alphabet (story 7.3)."""
    v = vocab(base)
    dated = _dated_ids(graph_dir, rows)
    out = []
    for node in graph.subjects(RDF.type, v.Saying):
        if str(graph.value(node, v.observable)) != "true" or graph.value(node, v.calendarDay):
            continue
        if str(node).rsplit("/", 1)[-1] in dated:
            continue
        if not any(t.language == "sv" and plain_and_undated(str(t)) for t in graph.objects(node, v.hasText)):
            continue
        if all(is_weekday(movable_feast(str(n))) for n in graph.objects(node, v.dayName)):
            out.append(node)
    return sorted(out, key=lambda n: hashlib.sha1(str(n).encode()).hexdigest())[:FALLBACK_SIZE]


def fallback_number(on: date, size: int) -> int:
    """Which of ``size`` fallback sayings ``on`` gets: days since 1970-01-01, so that
    ``today.js`` picks the same one."""
    return (on - date(1970, 1, 1)).days % size


def items_for(graph: Graph, on: date, base: str | None = None, pool: list[URIRef] | None = None) -> DayItems:
    """The saying and history item of one date, from its stored slot; otherwise a fallback
    saying, the same one every time for that date (FR-CNT-10, NFR-UX-02)."""
    v = vocab(base)
    for slot in sorted(graph.subjects(v.scheduledOn, None)):
        if str(graph.value(slot, v.scheduledOn)) == on.isoformat():
            return DayItems(graph.value(slot, v.scheduledSaying), graph.value(slot, v.scheduledEvent), True)
    if pool is None:
        pool = fallback_sayings(graph, base)
    if not pool:
        return DayItems(None, None, False)
    return DayItems(pool[fallback_number(on, len(pool))], None, False)


# --- work files ----------------------------------------------------------------------------


def read_json(path: Path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(temporary, path)


@dataclass
class Project:
    """Where one year's schedule is read from and written to."""

    year: int = YEAR
    graph_dir: Path = GRAPH_DIR
    rows: Path = CONTENT_VOLUME / "unique-sayings.jsonl"
    work: Path | None = None
    _data: tuple | None = field(default=None, repr=False)

    def __post_init__(self):
        self.work = self.work or CONTENT_VOLUME / "imports" / f"schedule-{self.year}"

    def data(self) -> tuple[LoadedGraph, dict[str, Saying], dict[str, Event]]:
        if self._data is None:
            loaded = load(self.graph_dir)
            self._data = (loaded, read_sayings(loaded, self.graph_dir, self.rows), read_events(loaded))
        return self._data

    def candidates(self) -> dict:
        found = read_json(self.work / "candidates.json")
        if found is None:
            raise SystemExit("no candidates yet: run `vaderlore-schedule candidates` first")
        sayings = self.data()[1]
        for day in found.values():  # a saying may have been removed since
            day["sayings"] = [c for c in day["sayings"] if c["id"] in sayings]
        return found

    def make_candidates(self) -> dict:
        loaded, sayings, events = self.data()
        found = build_candidates(sayings, events, self.year, used_groups(loaded, sayings, self.year))
        write_json(self.work / "candidates.json", found)
        return found


# --- Gemini --------------------------------------------------------------------------------

MODEL = "gemini-3.8-flash"
THINKING = "low"
API = "https://generativelanguage.googleapis.com/v1beta/models"
# USD per million tokens, output including thinking (aistudio.google.com/docs/pricing, read 2026-12-26)
PRICES = {"until 2026-12-31": (0.75, 3.75), "from 2027-01-01": (1.50, 7.50)}
DAYS_PER_CALL = 8

RULES = """Du väljer dagens ordspråk till en svensk webbplats om gamla väderordspråk. För varje dag får du numrerade kandidater. Ordna dagens kandidater från bäst till sämst.

Bäst är ett ordspråk som en läsare förstår direkt, som handlar om vädret eller ett tecken i naturen, som har en tydlig förutsägelse eller ett tydligt råd och som passar datumet. Ett kort, välformat ordspråk går före en lång anteckning.

Sätt i "unfit" de kandidater som inte bör visas alls: inte ett väderordspråk (livsvisdom, bildspråk om människor, ett modernt påstående), ett avbrutet eller obegripligt brottstycke, en lång utskrift ur ett frågesvar, eller ett ordspråk som uttryckligen gäller en annan årstid än dagens. Var sparsam: tveksamma fall hör inte dit.

Vissa kandidater är lånade från en närliggande dag. Då står det "hör till" och den dagen. Sätt en sådan i "unfit" om ordalydelsen inte fungerar på den dag som fylls, till exempel "före Sigfrid" eller "i kväll" efter den egna dagen, eller "i dag" och "denna dag" om en annan dag.

"order" ska innehålla alla dagens nummer, även de i "unfit"."""

SCHEMA = {"type": "object", "required": ["days"], "properties": {"days": {"type": "array", "items": {
    "type": "object", "required": ["date", "order", "unfit"], "properties": {
        "date": {"type": "string"},
        "order": {"type": "array", "items": {"type": "integer"}},
        "unfit": {"type": "array", "items": {"type": "integer"}}}}}}}


def api_key() -> str:
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                return winreg.QueryValueEx(h, "GEMINI_API_KEY")[0]
        except OSError:
            pass
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY is not set")
    return key


def call_gemini(body: dict) -> dict:
    """One request to Gemini, retried on busy and server errors. The key goes only into the header."""
    for wait in (5, 20, 60, 0):
        request = urllib.request.Request(
            f"{API}/{MODEL}:generateContent", data=json.dumps(body).encode(),
            headers={"x-goog-api-key": api_key(), "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=600) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            problem = f"HTTP {error.code}: {error.read()[:400]!r}"
            if error.code not in (429, 500, 502, 503, 504):
                raise SystemExit(problem) from None
        except (urllib.error.URLError, TimeoutError) as error:
            problem = type(error).__name__
        if not wait:
            raise SystemExit(f"gave up after {problem}")
        print(f"  {problem[:100]}; waiting {wait}s", flush=True)
        time.sleep(wait)
    raise AssertionError("unreachable")


def own_day(saying: Saying, on: date) -> str:
    """The nearest day ``saying`` belongs to, as "15 februari" with its old or feast name."""
    tied = day_dates(saying, on.year)
    if not tied:
        return ""
    own, movable = min(tied, key=lambda t: distance(on, t[0]))
    names = [n for n in saying.feasts if feast_date(n, on.year) == own] if movable else []
    if not movable and (name := DAY_NAMES.get((own.month, own.day))):
        names = [name]
    return swedish_date(own.month, own.day) + (f", {names[0]}" if names else "")


def day_prompt(on: str, candidates: list[dict], sayings: dict[str, Saying]) -> str:
    d = date.fromisoformat(on)
    names = [n for n, offset in FROM_EASTER.items() if easter(d.year) + timedelta(offset) == d]
    try:
        names.insert(0, day_name(d.month, d.day))
    except KeyError:
        pass
    lines = [f"Dag {on} ({swedish_date(d.month, d.day)}{', ' + ', '.join(names) if names else ''})"]
    for n, c in enumerate(candidates, 1):
        s = sayings[c["id"]]
        line = f"{n}. {s.swedish}" if s.lang == "sv" else f"{n}. [{s.lang}] {s.text} || {s.swedish}"
        lines.append(line + (f" (hör till {own_day(s, d)})" if c["fit"] == "near" else ""))
    return "\n".join(lines)


def answer_of(response: dict) -> dict | None:
    try:
        parts = response["candidates"][0]["content"]["parts"]
        return json.loads("".join(p.get("text", "") for p in parts if not p.get("thought")))
    except (KeyError, IndexError, ValueError):
        return None


def rank(project: Project, month: int | None = None, ask=call_gemini) -> dict:
    """Let Gemini order each day's candidates and mark the unfit ones. Every response is saved
    under a hash of its request. Returns the token counts of the responses used."""
    _, sayings, _ = project.data()
    candidates = project.candidates()
    days = [d for d in sorted(candidates)
            if candidates[d]["sayings"] and (month is None or date.fromisoformat(d).month == month)]
    ranking = read_json(project.work / "ranking.json", {})
    tokens = {"input": 0, "output": 0, "days": len(days), "unranked": []}
    for start in range(0, len(days), DAYS_PER_CALL):
        batch = days[start:start + DAYS_PER_CALL]
        body = {
            "systemInstruction": {"parts": [{"text": RULES}]},
            "contents": [{"role": "user", "parts": [{"text": "\n\n".join(
                day_prompt(d, candidates[d]["sayings"], sayings) for d in batch)}]}],
            "generationConfig": {"responseMimeType": "application/json", "responseJsonSchema": SCHEMA,
                                 "thinkingConfig": {"thinkingLevel": THINKING}},
        }
        digest = hashlib.sha1(json.dumps([MODEL, body], sort_keys=True).encode()).hexdigest()[:16]
        path = project.work / "responses" / f"rank-{digest}.json"
        saved = read_json(path)
        if saved is None:
            response = ask(body)
            saved = {"model": MODEL, "days": batch, "request": body, "response": response}
            if answer_of(response) is not None:
                write_json(path, saved)
        usage = saved["response"].get("usageMetadata", {})
        tokens["input"] += usage.get("promptTokenCount", 0)
        tokens["output"] += usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0)
        answered = {a.get("date", "")[:10]: a for a in (answer_of(saved["response"]) or {}).get("days", [])}
        for d in batch:
            ids = [c["id"] for c in candidates[d]["sayings"]]
            a = answered.get(d)
            if a is None:
                tokens["unranked"].append(d)
                continue
            pick = lambda numbers: list(dict.fromkeys(ids[n - 1] for n in numbers if 0 < n <= len(ids)))  # noqa: E731
            ranking[d] = {"order": pick(a["order"]), "unfit": pick(a["unfit"])}
        write_json(project.work / "ranking.json", ranking)
        print(f"  ranked {min(start + DAYS_PER_CALL, len(days))} of {len(days)} days", flush=True)
    return tokens


def cost(tokens: dict, prices: tuple[float, float]) -> float:
    return (tokens["input"] * prices[0] + tokens["output"] * prices[1]) / 1_000_000


# --- decisions and storing -----------------------------------------------------------------


class Review:
    """The proposal and the owner's decisions, as the review page shows and changes them."""

    def __init__(self, project: Project, approver: str = APPROVER):
        _, self.sayings, self.events = project.data()
        self.project, self.approver = project, approver
        self.candidates = project.candidates()
        self.ranking = read_json(project.work / "ranking.json", {})
        self.path = project.work / "decisions.json"
        # A day whose saying or event has been removed since is undecided again.
        self.decisions: dict[str, dict] = {
            on: d for on, d in read_json(self.path, {}).items()
            if d["saying"] in self.sayings and (not d.get("event") or d["event"] in self.events)}

    def options(self, on: str) -> list[dict]:
        return ordered(self.candidates[on]["sayings"], self.sayings, self.ranking.get(on))

    def current(self, on: str) -> tuple[str | None, str | None]:
        """The day's saying and event: the owner's decision, otherwise the proposal."""
        if on in self.decisions:
            return self.decisions[on]["saying"], self.decisions[on].get("event")
        options, events = self.options(on), self.candidates[on]["events"]
        return (options[0]["id"] if options else None), (events[0] if events else None)

    def holders(self) -> dict[str, list[str]]:
        """{variant group: the dates whose current saying is in it}."""
        out: dict[str, list[str]] = {}
        for on in sorted(self.candidates):
            saying = self.current(on)[0]
            for group in self.sayings[saying].groups if saying else ():
                out.setdefault(group, []).append(on)
        return out

    def clashes(self, on: str, saying: str, holders: dict | None = None) -> list[str]:
        """The other dates whose saying shares a variant group with ``saying``."""
        holders = self.holders() if holders is None else holders
        return sorted({d for group in self.sayings[saying].groups for d in holders.get(group, ()) if d != on})

    def decide(self, on: str, saying: str, event: str | None) -> list[str]:
        if on not in self.candidates or saying not in self.sayings or (event and event not in self.events):
            raise ValueError(f"unknown date, saying or event: {on} {saying} {event}")
        self.decisions[on] = {"saying": saying, "event": event or None, "approved_by": self.approver}
        write_json(self.path, self.decisions)
        return self.clashes(on, saying)

    def undo(self, on: str) -> None:
        self.decisions.pop(on, None)
        write_json(self.path, self.decisions)

    def approve_month(self, month: int) -> int:
        """Approve the proposal for every day of a month not yet decided, except days whose
        saying shares a group with another day."""
        holders, count = self.holders(), 0
        for on in sorted(self.candidates):
            saying, event = self.current(on)
            if date.fromisoformat(on).month != month or on in self.decisions or not saying:
                continue
            if self.clashes(on, saying, holders):
                continue
            self.decisions[on] = {"saying": saying, "event": event, "approved_by": self.approver}
            count += 1
        write_json(self.path, self.decisions)
        return count

    def describe(self, saying: str, on: str) -> dict:
        s = self.sayings[saying]
        step, gap = fit_of(s, date.fromisoformat(on))
        return {"id": saying, "code": short_id(saying), "lang": s.lang, "text": s.text, "swedish": s.swedish if s.lang != "sv" else "",
                "fit": step, "distance": gap}

    def month(self, month: int) -> dict:
        holders, days = self.holders(), []
        for on in sorted(self.candidates):
            d = date.fromisoformat(on)
            if d.month != month:
                continue
            saying, event = self.current(on)
            shown = [c["id"] for c in self.options(on)[:SHOWN]]
            if saying and saying not in shown:
                shown.insert(0, saying)
            events = list(self.candidates[on]["events"])
            if event and event not in events:
                events.append(event)
            names = [n for n, offset in FROM_EASTER.items() if easter(d.year) + timedelta(offset) == d]
            try:
                names.insert(0, day_name(d.month, d.day))
            except KeyError:
                pass
            days.append({
                "date": on, "label": swedish_date(d.month, d.day), "names": names,
                "saying": saying, "event": event, "approved": on in self.decisions,
                "ranked": on in self.ranking,
                "options": [self.describe(sid, on) for sid in shown],
                "events": [{"id": e, "label": self.events[e].label} for e in events],
                "clashes": self.clashes(on, saying, holders) if saying else [],
            })
        return {"year": self.project.year, "month": month, "days": days,
                "approved": len(self.decisions), "total": len(self.candidates)}

    def search(self, query: str, on: str, limit: int = 40) -> list[dict]:
        """The sayings with the ID or code ``query``; otherwise those holding all its words."""
        words = query.casefold().split()
        if not words:
            return []
        code = query.strip().lstrip("#").casefold()
        found = [s for s in self.sayings.values() if code in (s.id.casefold(), short_id(s.id).casefold())] or [
            s for s in self.sayings.values() if all(w in f"{s.text} {s.swedish}".casefold() for w in words)]
        holders = self.holders()
        found.sort(key=lambda s: (STEPS.index(fit_of(s, date.fromisoformat(on))[0]), s.tier, quality(s)))
        return [{**self.describe(s.id, on), "clashes": self.clashes(on, s.id, holders)} for s in found[:limit]]


class StoreError(Exception):
    pass


def stored_months(project: Project) -> set[int]:
    path = project.graph_dir / "schedule" / f"{project.year}.ttl"
    if not path.exists():
        return set()
    return {int(m) for m in re.findall(r':scheduledOn "\d{4}-(\d\d)-\d\d"', path.read_text(encoding="utf-8"))}


def turtle_for(project: Project, month: int | None = None) -> str:
    """The Turtle of the approved year, or with ``month`` of that month and the months stored
    before. Refuses unless every such date has the owner's decision and no variant group
    appears twice."""
    review = Review(project)
    months = stored_months(project) | {month} if month else set(range(1, 13))
    wanted = [d.isoformat() for d in dates_of(project.year) if d.month in months]
    missing = [d for d in wanted if d not in review.decisions or not review.decisions[d].get("approved_by")]
    if missing:
        raise StoreError(f"{len(missing)} undecided day(s), nothing stored: {', '.join(missing)}")
    by_group: dict[str, list[str]] = {}
    for on in wanted:
        for group in review.sayings[review.decisions[on]["saying"]].groups:
            by_group.setdefault(group, []).append(on)
    problems = [f"variant group {g} on {' and '.join(days)}" for g, days in sorted(by_group.items()) if len(days) > 1]
    if problems:
        raise StoreError("nothing stored: " + "; ".join(problems))
    lines = [
        f"# The year schedule of {project.year} (FR-CNT-10, story 7.2). Written by vaderlore-schedule store",
        "# from the owner's decision file. Do not edit by hand: change the decisions and store again.",
        "",
        "@prefix :       <https://example.org/vaderlore/> .",
        "@prefix slot:   <https://example.org/vaderlore/schedule/> .",
        "@prefix saying: <https://example.org/vaderlore/saying/> .",
        "@prefix event:  <https://example.org/vaderlore/event/> .",
        "@prefix agent:  <https://example.org/vaderlore/agent/> .",
        "@prefix xsd:    <http://www.w3.org/2001/XMLSchema#> .",
    ]
    for on in wanted:
        decision = review.decisions[on]
        fit = fit_of(review.sayings[decision["saying"]], date.fromisoformat(on))[0]
        lines += ["", f"slot:{on}", "    a :ScheduleSlot ;", f'    :scheduledOn "{on}"^^xsd:date ;',
                  f"    :scheduledSaying saying:{decision['saying']} ;"]
        if decision.get("event"):
            lines.append(f"    :scheduledEvent event:{decision['event']} ;")
        lines += [f'    :slotFit "{fit}"^^xsd:token ;', f"    :approvedBy agent:{decision['approved_by']} ."]
    return "\n".join(lines) + "\n"


def store(project: Project, month: int | None = None) -> Path:
    text = turtle_for(project, month)
    path = project.graph_dir / "schedule" / f"{project.year}.ttl"
    path.parent.mkdir(exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


# --- the review page -----------------------------------------------------------------------

PAGE = """<!doctype html><html lang="sv"><meta charset="utf-8"><title>Årsschemat</title>
<style>
body{font:16px/1.4 system-ui,sans-serif;max-width:52rem;margin:1rem auto;padding:0 1rem}
header{position:sticky;top:0;background:#fff;padding:.5rem 0;border-bottom:1px solid #ccc}
section{border:1px solid #ccc;border-radius:6px;padding:.6rem .9rem;margin:.8rem 0}
section.approved{background:#eef6ea;border-color:#7a6}
h2{font-size:1rem;margin:0 0 .4rem}
label{display:block;margin:.25rem 0}
small{color:#666}
.warn{color:#a30;font-weight:600}
button{font:inherit;margin:.3rem .3rem 0 0}
</style>
<header><select id="month"></select> <button id="all">Godkänn månadens övriga förslag</button> <span id="count"></span></header>
<main id="days"></main>
<script>
const MONTHS=["januari","februari","mars","april","maj","juni","juli","augusti","september","oktober","november","december"];
const FIT={day:"dagens",near:"närliggande dag",month:"månadens",season:"årstidens",any:"utan datum"};
const $=id=>document.getElementById(id);
function el(tag,attrs={},...kids){const e=document.createElement(tag);Object.assign(e,attrs);e.append(...kids);return e}
async function api(url,body){const r=await fetch(url,body?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}:{});
  if(!r.ok){alert(await r.text());throw new Error(r.status)}return r.json()}
function option(day,o){
  const input=el("input",{type:"radio",name:"s"+day.date,value:o.id,checked:o.id===day.saying});
  const meta=`#${o.code} · ${o.lang} · ${FIT[o.fit]}${o.distance?" ("+o.distance+" d)":""}`;
  const row=el("label",{},input," ",o.text," ",el("small",{},meta));
  if(o.swedish)row.append(el("br"),el("small",{},"Översättning: "+o.swedish));
  if(o.clashes&&o.clashes.length)row.append(el("br"),el("span",{className:"warn"},"Samma variantgrupp som "+o.clashes.join(", ")));
  return row}
function card(day){
  const box=el("section",{className:day.approved?"approved":""});
  box.append(el("h2",{},day.label+(day.names.length?" · "+day.names.join(", "):""),el("small",{},day.ranked?"":" (inte rangordnad)")));
  const list=el("div",{},...day.options.map(o=>option(day,o)));box.append(list);
  let event=null;
  if(day.events.length){event=el("select",{},el("option",{value:""},"Ingen historiehändelse"),
      ...day.events.map(e=>el("option",{value:e.id},e.label)));event.value=day.event||"";box.append(el("label",{},"Historia: ",event))}
  if(day.clashes.length)box.append(el("div",{className:"warn"},"Variantgruppen används också "+day.clashes.join(", ")));
  const found=el("div");const q=el("input",{type:"search",placeholder:"Sök ord eller #kod i samlingen (Enter)",size:40});
  q.onkeydown=async e=>{if(e.key!=="Enter")return;const hits=await api(`/search?date=${day.date}&q=${encodeURIComponent(q.value)}`);
    found.replaceChildren(...(hits.length?hits.map(o=>option(day,o)):["Inga träffar"]));
    const code=q.value.trim().replace(/^#/,"");
    if(hits.length===1&&(hits[0].code===code||hits[0].id===code))found.querySelector("input").checked=true};
  const ok=el("button",{textContent:day.approved?"Spara ändring":"Godkänn"});
  ok.onclick=async()=>{const pick=box.querySelector("input[type=radio]:checked");if(!pick)return alert("Välj ett ordspråk");
    if(q.value.trim()&&!found.contains(pick)&&!confirm(`Texten i sökrutan sparas inte: den söker bara bland samlingens ordspråk. Tryck Enter och markera en träff för att välja den.\n\nSpara i stället det markerade: "${pick.parentElement.textContent}"?`))return;
    const r=await api("/decide",{date:day.date,saying:pick.value,event:event?event.value:day.event});
    if(r.clashes.length)alert("Samma variantgrupp används redan "+r.clashes.join(", "));show()};
  box.append(q,found,ok);
  if(day.approved){const undo=el("button",{textContent:"Ångra"});undo.onclick=async()=>{await api("/undo",{date:day.date});show()};box.append(undo)}
  return box}
async function show(){const m=+$("month").value;const y=scrollY;const data=await api("/data?month="+m);
  $("days").replaceChildren(...data.days.map(card));$("count").textContent=`${data.approved} av ${data.total} dagar godkända (${data.year})`;scrollTo(0,y)}
$("month").append(...MONTHS.map((n,i)=>el("option",{value:i+1},n)));
$("month").value=localStorage.month||1;
$("month").onchange=()=>{localStorage.month=$("month").value;scrollTo(0,0);show()};
$("all").onclick=async()=>{if(confirm("Godkänna alla förslag i månaden som inte redan är godkända?")){await api("/approve-month",{month:+$("month").value});show()}};
show();
</script></html>
"""


def handler_for(review: Review):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def local(self) -> bool:
            """Refuse requests that another website could make the browser send."""
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            return host in ("127.0.0.1", "localhost")

        def send(self, body: bytes, kind: str, status: int = 200):
            self.send_response(status)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def json(self, value):
            self.send(json.dumps(value, ensure_ascii=False).encode(), "application/json")

        def do_GET(self):
            if not self.local():
                return self.send(b"forbidden", "text/plain", 403)
            url = urlparse(self.path)
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                if url.path == "/":
                    self.send(PAGE.encode(), "text/html")
                elif url.path == "/data":
                    self.json(review.month(int(query["month"])))
                elif url.path == "/search":
                    self.json(review.search(query.get("q", ""), query["date"]))
                else:
                    self.send(b"not found", "text/plain", 404)
            except (KeyError, ValueError) as error:
                self.send(str(error).encode(), "text/plain", 400)

        def do_POST(self):
            if not self.local() or self.headers.get("Content-Type") != "application/json":
                return self.send(b"forbidden", "text/plain", 403)
            try:
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path == "/decide":
                    self.json({"clashes": review.decide(body["date"], body["saying"], body.get("event"))})
                elif self.path == "/undo":
                    review.undo(body["date"])
                    self.json({})
                elif self.path == "/approve-month":
                    self.json({"approved": review.approve_month(int(body["month"]))})
                else:
                    self.send(b"not found", "text/plain", 404)
            except (KeyError, TypeError, ValueError) as error:
                self.send(str(error).encode(), "text/plain", 400)

    return Handler


# --- the command ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="vaderlore-schedule", description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("candidates", "rank", "page", "store"))
    parser.add_argument("--year", type=int, default=YEAR)
    parser.add_argument("--month", type=int, choices=range(1, 13), help="rank, store: only this month (store keeps the months stored before)")
    parser.add_argument("--port", type=int, default=8765, help="page: the local port")
    args = parser.parse_args(argv)
    project = Project(args.year)

    if args.command == "candidates":
        found = project.make_candidates()
        fits = [day["sayings"][0]["fit"] if day["sayings"] else "none" for day in found.values()]
        print(f"{len(found)} days of {args.year}; first candidate by fit: "
              + ", ".join(f"{step} {fits.count(step)}" for step in (*STEPS, "none") if step in fits))
        print(f"{sum(bool(d['events']) for d in found.values())} days have a history item")
    elif args.command == "rank":
        tokens = rank(project, args.month)
        print(f"{tokens['days']} days, {tokens['input']} input and {tokens['output']} output tokens")
        for period, prices in PRICES.items():
            spent = cost(tokens, prices)
            whole = spent * len(project.candidates()) / max(tokens["days"], 1)
            print(f"  cost {period}: {spent:.3f} USD; a whole year at this rate: {whole:.2f} USD")
        if tokens["unranked"]:
            print(f"  not ranked (no usable answer): {', '.join(tokens['unranked'])}")
            return 1
    elif args.command == "page":
        review = Review(project)
        server = ThreadingHTTPServer(("127.0.0.1", args.port), handler_for(review))
        address = f"http://127.0.0.1:{args.port}/"
        print(f"the review page is at {address} (Ctrl+C to stop); decisions are saved in {review.path}", flush=True)
        webbrowser.open(address)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    else:
        try:
            path = store(project, args.month)
        except StoreError as error:
            print(f"FAIL {error}")
            return 1
        print(f"stored {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
