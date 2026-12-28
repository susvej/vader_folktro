"""Weather notes from Märta Helena Reenstierna's (Årstafrun's) diary, a few for each
calendar date (story 7.9). They are read from the Climate history database for Sweden
1500-1870 as downloaded (``graph/datasets/klimathistorisk-databas.ttl``). No model and
no random numbers: the same file gives the same notes."""

from __future__ import annotations

import csv
import hashlib
import io
import re
import zipfile
from dataclasses import dataclass
from datetime import date
from pathlib import Path

DATASET_SLUG = "klimathistorisk-databas"
MEMBER_SUFFIX = "klimathistorisk-databas-for-sverige-1500-1870.csv"
ENCODING = "iso-8859-15"
SOURCE_MARKS = ("rstadagb", "Reenstierna")  # in the database's "Källa" column
# One note from each third of the diary, so that they come from well separated years.
PERIODS = ((1793, 1808), (1809, 1824), (1825, 1839))
PREFERRED_LENGTH = range(20, 201)
# "Årstafrun ..." in a note is the database's retelling in the third person, not her words.
# The database also says in several wordings that there is no note, and some notes only
# point back ("the weather as written before"); neither tells a reader anything.
_NOT_HERS = re.compile(
    r"Årstafru|väd\w*not|väderanteck|\binga (noteringar|anteckningar)\b|"
    r"(förr|förrut|före|ovan) ?(skriv\w+|är|står)\b|föreskriv|ovanskriv", re.I)
# The weather column also holds notes about visits and chores only.
_WEATHER = re.compile(
    r"väd[er]|regn|dugg|snö|slask|frost|frös|fryst|köld|kall|kyl|varm|hetta|\bhett?\b|blås|storm|"
    r"\bvind|klart?\b|\bklara\b|\bmul|moln|solsken|\bsol(en)?\b|\btö(ar|ade)?\b|\bis(en)?\b|dimm|dimb|"
    r"hagel|åsk|blixt|uppehåll|\bmild|\bmilt\b|\btorr|torka|\bväta\b|\bvått\b|yrväder|yrade", re.I)


@dataclass(frozen=True, order=True)
class Note:
    year: int
    text: str


def read_notes(path: Path) -> dict[str, list[Note]]:
    """Every usable diary note in the zip, by ``MM-DD``."""
    with zipfile.ZipFile(path) as archive:
        member = next(n for n in archive.namelist() if n.endswith(MEMBER_SUFFIX))
        content = archive.read(member).decode(ENCODING)
    rows = csv.reader(io.StringIO(content, newline=""), delimiter=";")
    next(rows)  # År, Månad, Dag, Annan tidsangivelse, Område, Väder, Källa, Ytterligare
    found: dict[str, list[Note]] = {}
    for row in rows:
        year, month, day, _, _, weather, source = row[:7]
        if not any(mark in source for mark in SOURCE_MARKS):
            continue
        weather = weather.strip()
        if not _WEATHER.search(weather) or _NOT_HERS.search(weather):
            continue
        try:
            on = date(int(year), int(month), int(day))
        except ValueError:
            continue  # no day, or no such date
        found.setdefault(f"{on:%m-%d}", []).append(Note(on.year, weather))
    return found


def choose(month_day: str, notes: list[Note]) -> list[Note]:
    """Up to three notes from different years, oldest first: one from each period, a
    period without any being filled from another year. A hash of the date and the note
    decides, preferring notes of a readable length without a "?"."""
    def rank(note: Note) -> tuple:
        digest = hashlib.sha256(f"{month_day}|{note.year}|{note.text}".encode("utf-8")).hexdigest()
        # A "?" mostly marks text the database has lost, such as a fraction.
        return ("?" in note.text, len(note.text) not in PREFERRED_LENGTH, digest)

    ranked = sorted(notes, key=rank)
    chosen: list[Note] = []
    for first, last in PERIODS:
        chosen += [n for n in ranked if first <= n.year <= last][:1]
    for note in ranked:
        if len(chosen) == len(PERIODS):
            break
        if note.year not in {n.year for n in chosen}:
            chosen.append(note)
    return sorted(chosen)


def calendar_dates() -> list[str]:
    """All 366 ``MM-DD``."""
    return [f"{date.fromordinal(n):%m-%d}" for n in range(date(2000, 1, 1).toordinal(), date(2001, 1, 1).toordinal())]


def notes_by_date(path: Path) -> dict[str, list[Note]]:
    """The chosen notes of every calendar date; an empty list where there are none."""
    found = read_notes(path)
    return {month_day: choose(month_day, found.get(month_day, [])) for month_day in calendar_dates()}
