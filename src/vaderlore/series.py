"""Strict parsers for the raw weather series (stories 5.1 and 4.7, FR-DAT-01, FR-DAT-03).

Each parser reads one raw file as downloaded and returns its daily rows. Any problem
raises :class:`SeriesError` naming the file and, where there is one, the line: a missing
file, an unparseable row, an impossible date, a gap or a duplicate date, a value out of
range or an unknown quality code. Formats are those of the samples in
``research/smhi-series/samples/`` (data sheets A, B and D):

* Uppsala temperature (A): a zip holding one ``.dat`` file, whitespace-separated, CRLF,
  ``year month day observed homogenised source``, decimals such as ``.9``, every day
  from 1722-01-12, Gregorian throughout.
* Stockholm temperature (B): CSV ``date,raw,homo,adjust,site``; ``-999.0`` is missing.
* Stockholm minimum and maximum: a zip of four SMHI open-data CSVs (parameters 19 and 20,
  stations 98210 and 98230). Station 98210 to its last day, 98230 after it.
* DWD daily station values: the zip as downloaded, its ``produkt_klima_tag_*.txt``.
* HadCET daily mean temperature and HadEWP daily precipitation: ``date  value`` lines.
* SMHI precipitation (D): semicolon CSV, UTF-8 with BOM, a metadata header, then
  ``Från Datum Tid (UTC);Till Datum Tid (UTC);Representativt dygn;Nederbördsmängd;Kvalitet``.
"""

from __future__ import annotations

import io
import re
import zipfile
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

MISSING = Decimal("-999.0")

_NUMBER = re.compile(r"^-?(?:\d+(?:\.\d*)?|\.\d+)$")
_ISO_DATE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")

TEMPERATURE_RANGE = (Decimal("-60"), Decimal("45"))
PRECIPITATION_RANGE = (Decimal("0"), Decimal("300"))
SUNSHINE_RANGE = (Decimal("0"), Decimal("18"))

PRECIPITATION_HEADER = (
    "Från Datum Tid (UTC);Till Datum Tid (UTC);Representativt dygn;Nederbördsmängd;Kvalitet"
)
STOCKHOLM_HEADER = "date,raw,homo,adjust,site"


class SeriesError(Exception):
    """A raw series file is missing or malformed."""

    def __init__(self, file: str, line: int | None, reason: str):
        self.file, self.line, self.reason = file, line, reason
        where = f"{file}, line {line}" if line is not None else file
        super().__init__(f"{where}: {reason}")


@dataclass
class Series:
    """Daily rows of one raw series: one value (or ``None`` for missing) per variable."""

    variables: tuple[str, ...]
    rows: list[tuple[date, tuple[Decimal | None, ...]]] = field(default_factory=list)


class _Builder:
    """Collects rows and enforces one row per day, consecutive, no duplicates. With
    ``gaps_ok`` a missing day is allowed: whoever uses the series counts it (FR-TST-07)."""

    def __init__(self, file: str, variables: tuple[str, ...], gaps_ok: bool = False):
        self.gaps_ok = gaps_ok
        self.file = file
        self.series = Series(variables)
        self.last: date | None = None

    def add(self, line: int, day: date, values: tuple[Decimal | None, ...]) -> None:
        if self.last is not None:
            if day == self.last:
                raise SeriesError(self.file, line, f"duplicate date {day}")
            if day < self.last:
                raise SeriesError(self.file, line, f"date {day} comes after {self.last}")
            if day != self.last + timedelta(days=1) and not self.gaps_ok:
                raise SeriesError(
                    self.file, line,
                    f"gap: {day} follows {self.last}; days {self.last + timedelta(days=1)} "
                    f"to {day - timedelta(days=1)} are missing",
                )
        self.last = day
        self.series.rows.append((day, values))

    def done(self) -> Series:
        if not self.series.rows:
            raise SeriesError(self.file, None, "no data rows")
        return self.series


def _date(file: str, line: int, year: str, month: str, day: str) -> date:
    try:
        return date(int(year), int(month), int(day))
    except ValueError:
        raise SeriesError(file, line, f"impossible date {year}-{month}-{day}") from None


def _iso_date(file: str, line: int, text: str) -> date:
    match = _ISO_DATE.fullmatch(text)
    if not match:
        raise SeriesError(file, line, f"unparseable date {text!r}")
    return _date(file, line, *match.groups())


def _number(file: str, line: int, text: str, name: str) -> Decimal:
    if not _NUMBER.fullmatch(text):
        raise SeriesError(file, line, f"unparseable {name} {text!r}")
    return Decimal(text)


def _in_range(file: str, line: int, value: Decimal, bounds: tuple[Decimal, Decimal], name: str) -> Decimal:
    low, high = bounds
    if not low <= value <= high:
        raise SeriesError(file, line, f"{name} {value} is outside {low}..{high}")
    return value


def _read_bytes(path: Path, file: str) -> bytes:
    try:
        return path.read_bytes()
    except FileNotFoundError:
        raise SeriesError(file, None, "file not found") from None


def _decode(data: bytes, file: str, encoding: str) -> str:
    try:
        return data.decode(encoding)
    except UnicodeDecodeError as exc:
        raise SeriesError(file, None, f"not valid {encoding}: {exc}") from None


def parse_uppsala_temperature(path: Path, file: str | None = None) -> Series:
    """Data sheet A: the zip with ``uppsala_tm_*.dat``. Variables observed (col 4) and
    homogenised (col 5); col 6, the source station code, must be 1-6."""
    file = file or str(path)
    data = _read_bytes(path, file)
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise SeriesError(file, None, "not a zip file") from None
    members = [n for n in archive.namelist() if n.lower().endswith(".dat")]
    if len(members) != 1:
        raise SeriesError(file, None, f"expected exactly one .dat file in the zip, found {len(members)}")
    member = members[0]
    where = f"{file}:{member}"
    text = _decode(archive.read(member), where, "ascii")
    builder = _Builder(where, ("observed", "homogenised"))
    for number, raw in enumerate(text.split("\n"), start=1):
        line = raw.rstrip("\r")
        if not line.strip():
            continue
        parts = line.split()
        if len(parts) != 6:
            raise SeriesError(where, number, f"expected 6 columns, found {len(parts)}")
        year, month, day, observed, homogenised, source = parts
        if not (year.isdigit() and month.isdigit() and day.isdigit()):
            raise SeriesError(where, number, f"unparseable date {year} {month} {day}")
        when = _date(where, number, year, month, day)
        values = tuple(
            _in_range(where, number, _number(where, number, v, name), TEMPERATURE_RANGE, name)
            for v, name in ((observed, "observed temperature"), (homogenised, "homogenised temperature"))
        )
        if source not in {"1", "2", "3", "4", "5", "6"}:
            raise SeriesError(where, number, f"unknown data source code {source!r} (expected 1-6)")
        builder.add(number, when, values)
    return builder.done()


def parse_stockholm_temperature(path: Path, file: str | None = None) -> Series:
    """Data sheet B: ``date,raw,homo,adjust,site``. ``-999.0`` is missing (``None``); the
    site code must be 1-3."""
    file = file or str(path)
    text = _decode(_read_bytes(path, file), file, "utf-8")
    lines = text.split("\n")
    if lines[0].rstrip("\r") != STOCKHOLM_HEADER:
        raise SeriesError(file, 1, f"expected the header {STOCKHOLM_HEADER!r}")
    builder = _Builder(file, ("raw", "homo", "adjust"))
    for number, raw in enumerate(lines[1:], start=2):
        line = raw.rstrip("\r")
        if not line:
            continue
        parts = line.split(",")
        if len(parts) != 5:
            raise SeriesError(file, number, f"expected 5 columns, found {len(parts)}")
        when = _iso_date(file, number, parts[0])
        values: list[Decimal | None] = []
        for text_value, name in zip(parts[1:4], builder.series.variables):
            value = _number(file, number, text_value, name)
            if value == MISSING:
                values.append(None)
            else:
                values.append(_in_range(file, number, value, TEMPERATURE_RANGE, name))
        if parts[4] not in {"1", "2", "3"}:
            raise SeriesError(file, number, f"unknown site code {parts[4]!r} (expected 1-3)")
        builder.add(number, when, tuple(values))
    return builder.done()


def parse_smhi_precipitation(path: Path, file: str | None = None, station: str = "97520") -> Series:
    """Data sheet D: SMHI open-data CSV for parameter 5 (daily precipitation, mm). The
    metadata must name ``station``; quality codes must be G or Y."""
    file = file or str(path)
    text = _decode(_read_bytes(path, file), file, "utf-8-sig")
    lines = [line.rstrip("\r") for line in text.split("\n")]
    header = next((i for i, line in enumerate(lines) if line.startswith(PRECIPITATION_HEADER)), None)
    if header is None:
        raise SeriesError(file, None, f"no data header {PRECIPITATION_HEADER!r}")
    if not any(line.split(";")[1:2] == [station] for line in lines[:header]):
        raise SeriesError(file, None, f"the metadata does not name station {station}")
    builder = _Builder(file, ("precipitation",))
    for index in range(header + 1, len(lines)):
        number, line = index + 1, lines[index]
        if not line:
            continue
        parts = line.split(";")
        # 5 columns; the first rows carry 2 more: an empty one and a metadata note.
        if not (len(parts) == 5 or (len(parts) == 7 and parts[5] == "")):
            raise SeriesError(file, number, f"expected 5 columns, found {len(parts)}")
        when = _iso_date(file, number, parts[2])
        value = _in_range(
            file, number, _number(file, number, parts[3], "precipitation"),
            PRECIPITATION_RANGE, "precipitation",
        )
        if parts[4] not in {"G", "Y"}:
            raise SeriesError(file, number, f"unknown quality code {parts[4]!r} (expected G or Y)")
        builder.add(number, when, (value,))
    return builder.done()


SMHI_VALUE_HEADER = "Från Datum Tid (UTC);Till Datum Tid (UTC);Representativt dygn;"
HAD_MISSING = (Decimal("-99.9"), Decimal("-99.99"))


def _zip(path: Path, file: str) -> zipfile.ZipFile:
    try:
        return zipfile.ZipFile(io.BytesIO(_read_bytes(path, file)))
    except zipfile.BadZipFile:
        raise SeriesError(file, None, "not a zip file") from None


def _smhi_values(text: str, file: str, station: str) -> dict[date, Decimal]:
    lines = [line.rstrip("\r") for line in text.split("\n")]
    header = next((i for i, line in enumerate(lines) if line.startswith(SMHI_VALUE_HEADER)), None)
    if header is None:
        raise SeriesError(file, None, f"no data header {SMHI_VALUE_HEADER!r}")
    if not any(line.split(";")[1:2] == [station] for line in lines[:header]):
        raise SeriesError(file, None, f"the metadata does not name station {station}")
    out: dict[date, Decimal] = {}
    for index in range(header + 1, len(lines)):
        number, parts = index + 1, lines[index].split(";")
        if parts == [""]:
            continue
        if len(parts) < 5:
            raise SeriesError(file, number, f"expected 5 columns, found {len(parts)}")
        when = _iso_date(file, number, parts[2])
        if when in out:
            raise SeriesError(file, number, f"duplicate date {when}")
        if parts[4] not in {"G", "Y"}:
            raise SeriesError(file, number, f"unknown quality code {parts[4]!r} (expected G or Y)")
        out[when] = _in_range(file, number, _number(file, number, parts[3], "temperature"),
                              TEMPERATURE_RANGE, "temperature")
    return out


def parse_stockholm_minmax(path: Path, file: str | None = None) -> Series:
    """Daily minimum and maximum (parameters 19 and 20). Station 98210 is used to its last
    day and station 98230 after it, for each parameter on its own."""
    file = file or str(path)
    archive = _zip(path, file)
    joined = []
    for parameter in ("19", "20"):
        parts = []
        for station in ("98210", "98230"):
            name = f"smhi-p{parameter}-{station}-corrected-archive.csv"
            if name not in archive.namelist():
                raise SeriesError(file, None, f"{name} is not in the zip")
            where = f"{file}:{name}"
            parts.append(_smhi_values(_decode(archive.read(name), where, "utf-8-sig"), where, station))
        old, new = parts
        last = max(old, default=date.min)
        joined.append(old | {d: v for d, v in new.items() if d > last})
    builder = _Builder(file, ("min", "max"), gaps_ok=True)
    low, high = joined
    for number, day in enumerate(sorted(low.keys() | high.keys()), start=1):
        builder.add(number, day, (low.get(day), high.get(day)))
    return builder.done()


def parse_dwd_daily(path: Path, file: str | None = None) -> Series:
    """DWD CDC daily station values (``kl``). ``-999`` is missing (``None``)."""
    file = file or str(path)
    archive = _zip(path, file)
    members = [n for n in archive.namelist() if n.startswith("produkt_klima_tag_")]
    if len(members) != 1:
        raise SeriesError(file, None, f"expected exactly one produkt_klima_tag file, found {len(members)}")
    where = f"{file}:{members[0]}"
    lines = [line.rstrip("\r") for line in _decode(archive.read(members[0]), where, "latin-1").split("\n")]
    heads = [c.strip() for c in lines[0].split(";")]
    wanted = (("tmean", "TMK", TEMPERATURE_RANGE), ("tmin", "TNK", TEMPERATURE_RANGE),
              ("tmax", "TXK", TEMPERATURE_RANGE), ("precipitation", "RSK", PRECIPITATION_RANGE),
              ("sunshine", "SDK", SUNSHINE_RANGE))
    missing = [c for _, c, _ in wanted if c not in heads] + ([] if "MESS_DATUM" in heads else ["MESS_DATUM"])
    if missing:
        raise SeriesError(where, 1, f"no column {', '.join(missing)}")
    builder = _Builder(where, tuple(name for name, _, _ in wanted), gaps_ok=True)
    for number, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue
        parts = [c.strip() for c in line.split(";")]
        if len(parts) != len(heads):
            raise SeriesError(where, number, f"expected {len(heads)} columns, found {len(parts)}")
        stamp = parts[heads.index("MESS_DATUM")]
        if len(stamp) != 8 or not stamp.isdigit():
            raise SeriesError(where, number, f"unparseable date {stamp!r}")
        values: list[Decimal | None] = []
        for name, column, bounds in wanted:
            value = _number(where, number, parts[heads.index(column)], name)
            values.append(None if value == Decimal("-999") else _in_range(where, number, value, bounds, name))
        builder.add(number, _date(where, number, stamp[:4], stamp[4:6], stamp[6:]), tuple(values))
    return builder.done()


def _parse_hadley(path: Path, file: str | None, variable: str, bounds: tuple[Decimal, Decimal]) -> Series:
    file = file or str(path)
    lines = _decode(_read_bytes(path, file), file, "ascii").split("\n")
    header = next((i for i, line in enumerate(lines) if line.split() == ["Date", "Value"]), None)
    if header is None:
        raise SeriesError(file, None, "no header 'Date Value'")
    builder = _Builder(file, (variable,))
    for index in range(header + 1, len(lines)):
        number, parts = index + 1, lines[index].split()
        if not parts:
            continue
        if len(parts) != 2:
            raise SeriesError(file, number, f"expected 2 columns, found {len(parts)}")
        value = _number(file, number, parts[1], variable)
        builder.add(number, _iso_date(file, number, parts[0]),
                    (None if value in HAD_MISSING else _in_range(file, number, value, bounds, variable),))
    return builder.done()


def parse_hadcet(path: Path, file: str | None = None) -> Series:
    return _parse_hadley(path, file, "tmean", TEMPERATURE_RANGE)


def parse_hadewp(path: Path, file: str | None = None) -> Series:
    return _parse_hadley(path, file, "precipitation", PRECIPITATION_RANGE)


SNOW_HEADER = "Datum;Tid (UTC);Snödjup;Kvalitet"
# Metres. The Stockholm archive holds a few readings just below zero; they count as none.
SNOW_RANGE = (Decimal("-0.05"), Decimal("5"))


def parse_smhi_archive(path: Path, station: str, file: str | None = None) -> dict[date, Decimal]:
    """An SMHI open-data CSV of daily precipitation (mm) or snow depth (metres), by date.

    Unlike :func:`parse_smhi_precipitation`, days may be missing (the Stockholm and snow
    archives have holes); a duplicate or out-of-order date, an unknown quality code or a
    value out of range is still an error."""
    file = file or str(path)
    text = _decode(_read_bytes(path, file), file, "utf-8-sig")
    lines = [line.rstrip("\r") for line in text.split("\n")]
    for header, line in enumerate(lines):
        if line.startswith(PRECIPITATION_HEADER):
            date_at, value_at, bounds, name = 2, 3, PRECIPITATION_RANGE, "precipitation"
            break
        if line.startswith(SNOW_HEADER):
            date_at, value_at, bounds, name = 0, 2, SNOW_RANGE, "snow depth"
            break
    else:
        raise SeriesError(file, None, "no data header")
    if not any(line.split(";")[1:2] == [station] for line in lines[:header]):
        raise SeriesError(file, None, f"the metadata does not name station {station}")
    values: dict[date, Decimal] = {}
    last: date | None = None
    for number, line in enumerate(lines[header + 1:], start=header + 2):
        if not line:
            continue
        parts = line.split(";")
        if len(parts) < value_at + 2:
            raise SeriesError(file, number, f"expected at least {value_at + 2} columns, found {len(parts)}")
        when = _iso_date(file, number, parts[date_at])
        if last is not None and when <= last:
            raise SeriesError(file, number, f"date {when} does not come after {last}")
        last = when
        if parts[value_at + 1] not in {"G", "Y"}:
            raise SeriesError(file, number, f"unknown quality code {parts[value_at + 1]!r} (expected G or Y)")
        value = _in_range(file, number, _number(file, number, parts[value_at], name), bounds, name)
        values[when] = max(value, Decimal("0"))
    if not values:
        raise SeriesError(file, None, "no data rows")
    return values


def parse_hadcet_min(path: Path, file: str | None = None) -> Series:
    return _parse_hadley(path, file, "tmin", TEMPERATURE_RANGE)
