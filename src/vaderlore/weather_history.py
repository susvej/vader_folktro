"""The start page's history for every date (story 7.6, FR-WEB-05): ``vader/MM-DD.json``.

For Stockholm and Uppsala, the towns compared with history, each file holds the daily mean
temperature of that date in every year (with the mean and the coldest and warmest), and
summaries of precipitation and snow depth on the date. Temperature is the observed series,
not the urban-corrected one (research/smhi-api/summary.md). A year counts only when the
series covers it to 31 December, so the files do not depend on today's date (NFR-DUR-01).
"""

from __future__ import annotations

import hashlib
import json
from datetime import date
from functools import lru_cache
from pathlib import Path

from rdflib import RDF, Graph, URIRef
from rdflib.namespace import DCAT

from vaderlore.graph import REPO_ROOT
from vaderlore.pipeline import CALENDAR_DAYS, PipelineError, raw_input
from vaderlore.series import (
    SeriesError, parse_smhi_archive, parse_stockholm_temperature, parse_uppsala_temperature,
)

# town -> variable -> (the station as shown, the datasets in the order they follow on each other)
SERIES = {
    "stockholm": {
        "temp": ("Stockholms temperaturserie", ("stockholm-temperature",)),
        "nederbord": ("Stockholm, Observatoriekullen", ("stockholm-precipitation-98210", "stockholm-precipitation-98230")),
        "sno": ("Stockholm, Observatoriekullen", ("stockholm-snow-depth-98210", "stockholm-snow-depth-98230")),
    },
    "uppsala": {
        "temp": ("Uppsalas temperaturserie", ("uppsala-temperature",)),
        "nederbord": ("Uppsala, station 97520", ("uppsala-precipitation-97520",)),
        "sno": ("Uppsala, station 97520", ("uppsala-snow-depth-97520",)),
    },
}


class HistoryError(Exception):
    """A series the history needs is described wrongly, changed or unreadable."""


@lru_cache(maxsize=None)
def _read(path: Path, sha256: str, slug: str) -> dict[date, float]:
    """The values of one raw file by date; missing days are left out."""
    if not path.is_file():
        raise HistoryError(f"{path}: the file of dataset:{slug} is not there")
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        raise HistoryError(f"{path}: not the file that dataset:{slug} describes (SHA-256 differs)")
    if slug == "uppsala-temperature":
        return {day: float(values[0]) for day, values in parse_uppsala_temperature(path).rows}
    if slug == "stockholm-temperature":
        return {day: float(values[0]) for day, values in parse_stockholm_temperature(path).rows
                if values[0] is not None}
    station = slug.rsplit("-", 1)[1]
    scale = 100 if "snow" in slug else 1  # snow depth: metres to centimetres
    return {day: float(value * scale) for day, value in parse_smhi_archive(path, station).items()}


def _joined(graph: Graph, base: str, slugs: tuple[str, ...]) -> dict[date, float]:
    """The series of ``slugs``, each taking over after the last date of the one before."""
    values: dict[date, float] = {}
    for slug in slugs:
        raw = raw_input(graph, base, slug)
        part = _read(REPO_ROOT / raw.local_path, raw.sha256.lower(), slug)
        after = max(values, default=date.min)
        values.update((day, value) for day, value in part.items() if day > after)
    last = max(values)
    end = last.year if (last.month, last.day) == (12, 31) else last.year - 1
    return {day: value for day, value in values.items() if day.year <= end}


def _by_day(values: dict[date, float]) -> dict[tuple[int, int], dict[int, float]]:
    days: dict[tuple[int, int], dict[int, float]] = {}
    for day, value in sorted(values.items()):
        days.setdefault((day.month, day.day), {})[day.year] = value
    return days


def _mean(years: dict[int, float]) -> float:
    return round(sum(years.values()) / len(years), 1)


def _highest(years: dict[int, float]) -> list:
    year = max(years, key=lambda y: (years[y], y))
    return [round(years[year], 1), year]


def _lowest(years: dict[int, float]) -> list:
    year = min(years, key=lambda y: (years[y], -y))
    return [round(years[year], 1), year]


def _summary(variable: str, station: str, years: dict[int, float]) -> dict:
    out = {"station": station, "fran": min(years), "till": max(years), "medel": _mean(years)}
    if variable == "temp":
        out["kallast"], out["varmast"] = _lowest(years), _highest(years)
        # One value per year from "fran"; null where the year has none.
        out["varden"] = [None if y not in years else round(years[y], 1)
                         for y in range(out["fran"], out["till"] + 1)]
    elif variable == "sno":
        # Counts, not a share: the Stockholm series often has no value on a bare date, so
        # the page says how many years had a reading.
        out = {"station": station, "fran": out["fran"], "till": out["till"],
               "ar": len(years), "snoar": sum(v > 0 for v in years.values())}
    else:
        # The share of the years with any precipitation on the date.
        out["andel"] = round(100 * sum(v > 0 for v in years.values()) / len(years))
        out["mest"] = _highest(years)
    return out


def available(graph: Graph, base: str) -> bool:
    """Whether the graph describes every dataset the history reads."""
    return all((URIRef(f"{base}dataset/{slug}"), RDF.type, DCAT.Dataset) in graph
               for town in SERIES.values() for _, slugs in town.values() for slug in slugs)


def history_files(graph: Graph, base: str) -> dict[str, bytes]:
    """``vader/MM-DD.json`` for all 366 dates; nothing without the datasets in the graph."""
    if not available(graph, base):
        return {}
    try:
        series = {town: {variable: (station, _by_day(_joined(graph, base, slugs)))
                         for variable, (station, slugs) in variables.items()}
                  for town, variables in SERIES.items()}
    except (PipelineError, SeriesError) as exc:
        raise HistoryError(str(exc)) from exc
    files = {}
    for month, day in CALENDAR_DAYS:
        towns = {town: {variable: _summary(variable, station, days[(month, day)])
                        for variable, (station, days) in variables.items() if (month, day) in days}
                 for town, variables in series.items()}
        name = f"{month:02d}-{day:02d}"
        files[f"vader/{name}.json"] = json.dumps(
            {"datum": name, "orter": towns}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return files
