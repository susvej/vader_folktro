"""The weather data pipeline: ``uv run vaderlore-pipeline`` (story 5.1, FR-DAT-01).

Reads the three raw series files described in ``graph/datasets/`` (spike 1.4, data
sheets A, B and D), checks each against the SHA-256 in its DCAT distribution, parses it
strictly and computes the mean per calendar day for every variable. Then it writes:

* one derived CSV per series under ``data/derived/``, 366 rows, every variable
  (spike 2.1, R1: bulk derived tables are files, not triples);
* ``graph/results/calendar-day-means.ttl``: the run, the script, the procedure, a DCAT
  description of each derived CSV and one ``sosa:Observation`` per series, the result a
  verdict or page uses, with PROV-O provenance to the run, the script and the dataset.

Everything is verified and computed before anything is written, and the new graph is
checked with the build check's shapes. Any failure exits 1 and leaves ``data/derived/``
and ``graph/results/`` untouched; output files are replaced through temporary files.

Raw series stay files; they are never turned into triples (A-05).
"""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import ROUND_HALF_UP, Decimal
from importlib import metadata
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from rdflib import RDF, Graph, Literal, URIRef
from rdflib.namespace import DCAT, DCTERMS

from vaderlore.check import check_graph
from vaderlore.graph import (
    PLACEHOLDER_BASE, REPO_ROOT, SHAPES_SUBDIR, LoadedGraph, _rebase, configured_base, vocab,
)
from vaderlore.series import (
    Series, SeriesError, parse_smhi_precipitation, parse_stockholm_temperature,
    parse_uppsala_temperature,
)

SPDX = "http://spdx.org/rdf/terms#"
SHA256 = URIRef(SPDX + "checksumAlgorithm_sha256")

CF_AIR_TEMPERATURE = "http://vocab.nerc.ac.uk/collection/P07/current/CFSN0023/"
CF_PRECIPITATION = "http://vocab.nerc.ac.uk/collection/P07/current/CFSN0569/"
UNIT_DEG_C = "http://qudt.org/vocab/unit/DEG_C"
UNIT_MM = "http://qudt.org/vocab/unit/MilliM"
CSV_MEDIA_TYPE = "https://www.iana.org/assignments/media-types/text/csv"

RESULTS_FILE = "calendar-day-means.ttl"
RESULTS_SUBDIR = "results"
DERIVED_SUBDIR = Path("data") / "derived"
SCRIPT_DIR = "src/vaderlore"

MONTHS_SV = ("januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti",
             "september", "oktober", "november", "december")
MONTHS_EN = ("January", "February", "March", "April", "May", "June", "July", "August",
             "September", "October", "November", "December")

# Every calendar day, 29 February included (2000 is a leap year).
CALENDAR_DAYS = tuple(
    (d.month, d.day) for d in (date.fromordinal(date(2000, 1, 1).toordinal() + i) for i in range(366))
)

PROCEDURE_COMMENT = (
    "For a calendar day D and one variable of a series, take the daily mean (or, for "
    "precipitation, the daily total) on D in every year that has a value, and average them. "
    "Missing values (-999.0 in the Stockholm series) are left out and not counted. 29 February "
    "is averaged over leap years only. Means are rounded to 2 decimals, half away from zero. "
    "CF cell_methods notation: 'time: mean within days time: mean over years' (temperature), "
    "'time: sum within days time: mean over years' (precipitation)."
)


class PipelineError(Exception):
    """The pipeline cannot run: a description, a checksum or the new graph is wrong."""


@dataclass(frozen=True)
class SeriesSpec:
    """One raw series: how to parse it and which result goes into the graph."""

    slug: str                       # dataset:<slug> in graph/datasets/
    parse: Callable[[Path, str], Series]
    place: str                      # place:<place>
    place_sv: str
    place_en: str
    observed_property: str
    unit: str
    quantity_sv: str
    quantity_en: str
    result_variable: str            # the variable whose mean goes into the graph
    result_variant_sv: str
    result_variant_en: str
    result_stem: str                # result:<stem>-mean-<MMDD>
    result_day: tuple[int, int]

    @property
    def derived_slug(self) -> str:
        return f"{self.slug}-calendar-day-means"

    @property
    def derived_file(self) -> str:
        return f"{self.derived_slug}.csv"

    @property
    def result_id(self) -> str:
        month, day = self.result_day
        return f"{self.result_stem}-mean-{month:02d}{day:02d}"


SERIES: tuple[SeriesSpec, ...] = (
    SeriesSpec(
        slug="uppsala-temperature", parse=parse_uppsala_temperature,
        place="uppsala", place_sv="Uppsala", place_en="Uppsala",
        observed_property=CF_AIR_TEMPERATURE, unit=UNIT_DEG_C,
        quantity_sv="medeltemperatur", quantity_en="mean temperature",
        result_variable="observed", result_variant_sv="observerad", result_variant_en="observed",
        result_stem="uppsala-temperature-observed", result_day=(2, 2),
    ),
    SeriesSpec(
        slug="stockholm-temperature", parse=parse_stockholm_temperature,
        place="stockholm", place_sv="Stockholm", place_en="Stockholm",
        observed_property=CF_AIR_TEMPERATURE, unit=UNIT_DEG_C,
        quantity_sv="medeltemperatur", quantity_en="mean temperature",
        result_variable="raw", result_variant_sv="ohomogeniserad", result_variant_en="raw",
        result_stem="stockholm-temperature-raw", result_day=(2, 2),
    ),
    SeriesSpec(
        slug="uppsala-precipitation-97520", parse=parse_smhi_precipitation,
        place="uppsala", place_sv="Uppsala (station 97520)", place_en="Uppsala (station 97520)",
        observed_property=CF_PRECIPITATION, unit=UNIT_MM,
        quantity_sv="medelnederbörd per dygn", quantity_en="mean daily precipitation",
        result_variable="precipitation", result_variant_sv="", result_variant_en="",
        result_stem="uppsala-precipitation-97520", result_day=(7, 27),
    ),
)


@dataclass(frozen=True)
class RawInput:
    """A raw series as its DCAT description in the graph gives it."""

    dataset: URIRef
    distribution: URIRef
    local_path: str
    sha256: str
    licences: tuple[URIRef, ...]
    credits: tuple[Literal, ...]
    notes: tuple[Literal, ...]


@dataclass(frozen=True)
class DayMean:
    n: int
    mean: Decimal | None
    first_year: int | None
    last_year: int | None


@dataclass(frozen=True)
class ScriptState:
    commit: str
    dirty: bool
    repository: str | None


@dataclass
class Computed:
    spec: SeriesSpec
    raw: RawInput
    variables: tuple[str, ...]
    means: dict[str, dict[tuple[int, int], DayMean]]
    csv: bytes


# --- Reading the DCAT descriptions ---------------------------------------------------------

def raw_input(graph: Graph, base: str, slug: str) -> RawInput:
    """The distribution of ``dataset:<slug>`` that has a ``:localPath`` and a SHA-256."""
    v = vocab(base)
    dataset = URIRef(f"{base}dataset/{slug}")
    if (dataset, RDF.type, DCAT.Dataset) not in graph:
        raise PipelineError(f"dataset:{slug} is not described as a dcat:Dataset in graph/datasets/")
    found = []
    for dist in graph.objects(dataset, DCAT.distribution):
        path = graph.value(dist, v.localPath)
        if path is None:
            continue
        sums = [
            str(graph.value(c, URIRef(SPDX + "checksumValue")) or "")
            for c in graph.objects(dist, URIRef(SPDX + "checksum"))
            if graph.value(c, URIRef(SPDX + "algorithm")) == SHA256
        ]
        if len(sums) != 1 or len(sums[0]) != 64:
            raise PipelineError(f"dataset:{slug}: distribution {dist} needs exactly one SHA-256 spdx:checksum")
        found.append((dist, str(path), sums[0].lower()))
    if len(found) != 1:
        raise PipelineError(
            f"dataset:{slug} needs exactly one distribution with :localPath, found {len(found)}"
        )
    dist, path, sha = found[0]
    return RawInput(
        dataset=dataset, distribution=URIRef(dist), local_path=path, sha256=sha,
        licences=tuple(sorted(o for o in graph.objects(dataset, DCTERMS.license) if isinstance(o, URIRef))),
        credits=tuple(sorted(graph.objects(dataset, v.creditText), key=_literal_key)),
        notes=tuple(sorted(graph.objects(dataset, v.processingNote), key=_literal_key)),
    )


def _literal_key(literal) -> tuple[str, str]:
    return (getattr(literal, "language", None) or "", str(literal))


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --- Computing ------------------------------------------------------------------------------

def _round(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calendar_day_means(series: Series) -> dict[str, dict[tuple[int, int], DayMean]]:
    """Mean per calendar day for every variable over every year with a value. ``None``
    values are left out and not counted; 29 February gets the leap years only."""
    sums = {v: {k: Decimal(0) for k in CALENDAR_DAYS} for v in series.variables}
    counts = {v: {k: 0 for k in CALENDAR_DAYS} for v in series.variables}
    first: dict[str, dict[tuple[int, int], int]] = {v: {} for v in series.variables}
    last: dict[str, dict[tuple[int, int], int]] = {v: {} for v in series.variables}
    for day, values in series.rows:
        key = (day.month, day.day)
        for variable, value in zip(series.variables, values):
            if value is None:
                continue
            sums[variable][key] += value
            counts[variable][key] += 1
            first[variable].setdefault(key, day.year)
            last[variable][key] = day.year
    return {
        v: {
            k: DayMean(
                n=counts[v][k],
                mean=_round(sums[v][k] / counts[v][k]) if counts[v][k] else None,
                first_year=first[v].get(k),
                last_year=last[v].get(k),
            )
            for k in CALENDAR_DAYS
        }
        for v in series.variables
    }


def month_day(key: tuple[int, int]) -> str:
    """``(2, 2)`` as the ``xsd:gMonthDay`` form ``--02-02``."""
    return f"--{key[0]:02d}-{key[1]:02d}"


def derived_csv(variables: tuple[str, ...], means: dict[str, dict[tuple[int, int], DayMean]]) -> bytes:
    """``calendar_day,n_<var>,mean_<var>,...``: 366 rows, means to 2 decimals, an empty
    mean where a day has no value."""
    header = ["calendar_day"] + [f"{p}_{v}" for v in variables for p in ("n", "mean")]
    lines = [",".join(header)]
    for key in CALENDAR_DAYS:
        cells = [month_day(key)]
        for v in variables:
            m = means[v][key]
            cells += [str(m.n), "" if m.mean is None else f"{m.mean:.2f}"]
        lines.append(",".join(cells))
    return ("\n".join(lines) + "\n").encode("utf-8")


# --- Script state (INV-2) ------------------------------------------------------------------

def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True,
    ).stdout.strip()


def script_state(repo: Path = REPO_ROOT) -> ScriptState:
    """The git commit of the code, whether ``src/vaderlore/`` has uncommitted changes,
    and the repository URL (from the ``origin`` remote, if any)."""
    try:
        commit = _git(repo, "rev-parse", "HEAD")
        dirty = bool(_git(repo, "status", "--porcelain", "--", SCRIPT_DIR))
    except (OSError, subprocess.CalledProcessError) as exc:
        raise PipelineError(f"cannot read the git commit of the pipeline code in {repo}: {exc}") from None
    try:
        remote = _git(repo, "remote", "get-url", "origin")
    except (OSError, subprocess.CalledProcessError):
        remote = ""
    return ScriptState(commit=commit, dirty=dirty, repository=public_repository_url(remote))


def public_repository_url(remote: str) -> str | None:
    """An https remote URL without any credentials (``user:token@``) and ``.git``, or
    ``None`` for other remotes. It is written into a committed file."""
    parts = urlsplit(remote)
    if parts.scheme != "https" or not parts.hostname:
        return None
    host = parts.hostname + (f":{parts.port}" if parts.port else "")
    return urlunsplit(("https", host, parts.path.removesuffix(".git"), "", ""))


def script_version() -> str:
    try:
        return metadata.version("vaderlore")
    except metadata.PackageNotFoundError:  # pragma: no cover - always installed by uv
        return "0.0.0"


# --- Writing Turtle -------------------------------------------------------------------------

def _iri(term: str, base: str) -> str:
    """An IRI written under the placeholder base, as every Turtle file is (OQ-09)."""
    text = str(term)
    if text.startswith(base):
        text = PLACEHOLDER_BASE + text[len(base):]
    return f"<{text}>"


def _lang(text: str, lang: str) -> str:
    return Literal(text, lang=lang).n3()


def _typed(lexical: str, datatype: str) -> str:
    return f'"{lexical}"^^xsd:{datatype}'


def _checksum(sha: str) -> str:
    return (
        "[\n        a spdx:Checksum ;\n        spdx:algorithm spdx:checksumAlgorithm_sha256 ;\n"
        f"        spdx:checksumValue {_typed(sha, 'hexBinary')}\n    ]"
    )


def _join(items: list[str]) -> str:
    return " ,\n        ".join(items)


def results_turtle(
    computed: list[Computed], base: str, state: ScriptState, started: datetime, ended: datetime,
) -> str:
    stamp = ended.strftime("%Y%m%dT%H%M%SZ")
    run = f"run:calendar-day-means-{stamp}"
    started_lex = started.strftime("%Y-%m-%dT%H:%M:%SZ")
    ended_lex = ended.strftime("%Y-%m-%dT%H:%M:%SZ")
    issued = ended.date().isoformat()
    out: list[str] = [
        "# Generated by `uv run vaderlore-pipeline` (story 5.1). Do not edit by hand: rerun the",
        "# pipeline. Derived results the site or a verdict uses, one per series, with their",
        "# provenance; the full 366-day tables are the CSV files in data/derived/ (spike 2.1, R1).",
        "",
        f"@prefix :          <{PLACEHOLDER_BASE}> .",
        f"@prefix dataset:   <{PLACEHOLDER_BASE}dataset/> .",
        f"@prefix script:    <{PLACEHOLDER_BASE}script/> .",
        f"@prefix procedure: <{PLACEHOLDER_BASE}procedure/> .",
        f"@prefix run:       <{PLACEHOLDER_BASE}run/> .",
        f"@prefix result:    <{PLACEHOLDER_BASE}result/> .",
        f"@prefix place:     <{PLACEHOLDER_BASE}place/> .",
        f"@prefix agent:     <{PLACEHOLDER_BASE}agent/> .",
        "@prefix sosa:   <http://www.w3.org/ns/sosa/> .",
        "@prefix prov:   <http://www.w3.org/ns/prov#> .",
        "@prefix dcat:   <http://www.w3.org/ns/dcat#> .",
        "@prefix dct:    <http://purl.org/dc/terms/> .",
        "@prefix spdx:   <http://spdx.org/rdf/terms#> .",
        "@prefix time:   <http://www.w3.org/2006/time#> .",
        "@prefix qudt:   <http://qudt.org/schema/qudt/> .",
        "@prefix schema: <https://schema.org/> .",
        "@prefix rdfs:   <http://www.w3.org/2000/01/rdf-schema#> .",
        "@prefix xsd:    <http://www.w3.org/2001/XMLSchema#> .",
        "",
        "# --- The procedure, the script and the run (FR-DAT-01, INV-2) ---------------------------",
        "",
        "procedure:calendar-day-mean",
        "    a sosa:Procedure , prov:Plan ;",
        f"    rdfs:label {_lang('Medelvärde per kalenderdag', 'sv')} , {_lang('Calendar-day mean', 'en')} ;",
        f"    rdfs:comment {_lang(PROCEDURE_COMMENT, 'en')} ;",
        "    prov:wasAttributedTo script:vaderlore-pipeline .",
        "",
        "script:vaderlore-pipeline",
        "    a schema:SoftwareSourceCode , prov:Entity ;",
        f"    rdfs:label {_lang('vaderlore-pipeline (src/vaderlore/pipeline.py)', 'en')} ;",
    ]
    if state.repository:
        out.append(f"    schema:codeRepository <{state.repository}> ;")
    out += [
        f"    schema:version {_typed(script_version(), 'token')} ;",
        f"    :gitCommit {_typed(state.commit, 'token')} .",
        "",
        run,
        "    a prov:Activity ;",
        f"    rdfs:label {_lang(f'Körning av vaderlore-pipeline {ended_lex}', 'sv')} , "
        f"{_lang(f'Run of vaderlore-pipeline {ended_lex}', 'en')} ;",
        "    prov:used " + _join([_iri(c.raw.distribution, base) for c in computed] + ["script:vaderlore-pipeline"]) + " ;",
        "    prov:wasAssociatedWith agent:vaderlore ;",
        "    prov:qualifiedAssociation [",
        "        a prov:Association ;",
        "        prov:agent agent:vaderlore ;",
        "        prov:hadPlan procedure:calendar-day-mean",
        "    ] ;",
        f"    prov:startedAtTime {_typed(started_lex, 'dateTime')} ;",
        f"    prov:endedAtTime {_typed(ended_lex, 'dateTime')} ;",
        f"    :uncommittedChanges {_typed('true' if state.dirty else 'false', 'boolean')} .",
        "",
        "# --- Derived tables: files in data/derived/, described with DCAT (R1) --------------------",
    ]
    for c in computed:
        spec, slug = c.spec, c.spec.derived_slug
        out += [
            "",
            f"dataset:{slug}",
            "    a dcat:Dataset ;",
            "    dct:title " + _join([
                _lang(f"{spec.place_sv}: {spec.quantity_sv} per kalenderdag", "sv"),
                _lang(f"{spec.place_en}: {spec.quantity_en} per calendar day", "en"),
            ]) + " ;",
            "    dct:description " + _join([
                _lang(f"Medelvärde och antal år per kalenderdag (366 rader) för varje variabel: "
                      f"{', '.join(c.variables)}.", "sv"),
                _lang(f"Mean and number of years per calendar day (366 rows) for every variable: "
                      f"{', '.join(c.variables)}.", "en"),
            ]) + " ;",
            "    dct:publisher agent:vaderlore ;",
            "    dct:license " + _join([_iri(lic, base) for lic in c.raw.licences]) + " ;",
            f"    dcat:landingPage dataset:{slug} ;",
            "    :creditText " + _join([_lang(str(x), x.language) for x in c.raw.credits]) + " ;",
            "    :processingNote " + _join([_lang(str(x), x.language) for x in c.raw.notes]) + " ;",
            f"    prov:wasDerivedFrom {_iri(c.raw.dataset, base)} ;",
            f"    prov:wasGeneratedBy {run} ;",
            f"    dcat:distribution dataset:{slug}-csv .",
            "",
            f"dataset:{slug}-csv",
            "    a dcat:Distribution ;",
            f"    dct:title {_lang(spec.derived_file, 'en')} ;",
            f"    dcat:accessURL <{PLACEHOLDER_BASE}{DERIVED_SUBDIR.as_posix()}/{spec.derived_file}> ;",
            f"    dcat:mediaType <{CSV_MEDIA_TYPE}> ;",
            f"    dct:issued {_typed(issued, 'date')} ;",
            f"    :localPath {_typed(f'{DERIVED_SUBDIR.as_posix()}/{spec.derived_file}', 'anyURI')} ;",
            f"    spdx:checksum {_checksum(hashlib.sha256(c.csv).hexdigest())} .",
        ]
    out += ["", "# --- Derived results in the graph: one per series (FR-KG-11) --------------------------"]
    for c in computed:
        spec = c.spec
        key = spec.result_day
        m = c.means[spec.result_variable][key]
        month, day = key
        variant_sv = f" ({spec.result_variant_sv})" if spec.result_variant_sv else ""
        variant_en = f" ({spec.result_variant_en})" if spec.result_variant_en else ""
        years = f"{m.first_year}–{m.last_year}"
        out += [
            "",
            f"result:{spec.result_id}",
            "    a sosa:Observation , prov:Entity ;",
            "    rdfs:label " + _join([
                _lang(f"{spec.place_sv}: {spec.quantity_sv} {day} {MONTHS_SV[month - 1]}, {years}{variant_sv}", "sv"),
                _lang(f"{spec.place_en}: {spec.quantity_en}, {day} {MONTHS_EN[month - 1]}, {years}{variant_en}", "en"),
            ]) + " ;",
            f"    sosa:hasFeatureOfInterest place:{spec.place} ;",
            f"    sosa:observedProperty <{spec.observed_property}> ;",
            "    sosa:usedProcedure procedure:calendar-day-mean ;",
            "    sosa:phenomenonTime [",
            "        a time:Interval ;",
            f"        time:hasBeginning [ a time:Instant ; time:inXSDDate {_typed(date(m.first_year, month, day).isoformat(), 'date')} ] ;",
            f"        time:hasEnd [ a time:Instant ; time:inXSDDate {_typed(date(m.last_year, month, day).isoformat(), 'date')} ]",
            "    ] ;",
            f"    :calendarDay {_typed(month_day(key), 'gMonthDay')} ;",
            f"    :sampleSize {_typed(str(m.n), 'integer')} ;",
            "    sosa:hasResult [",
            "        a qudt:QuantityValue ;",
            f"        qudt:numericValue {_typed(f'{m.mean:.2f}', 'decimal')} ;",
            f"        qudt:unit <{spec.unit}>",
            "    ] ;",
            f"    sosa:resultTime {_typed(ended_lex, 'dateTime')} ;",
            f"    prov:wasGeneratedBy {run} ;",
            f"    prov:wasDerivedFrom {_iri(c.raw.dataset, base)} .",
        ]
    return "\n".join(out) + "\n"


# --- Running -------------------------------------------------------------------------------

def _graph_without(graph_dir: Path, shapes_dir: Path, skip: list[Path], extra: str | None, base: str) -> Graph:
    """Every Turtle file under ``graph_dir`` except the shapes and the pipeline's own
    outputs (so a broken old results file is regenerated, not fatal), plus ``extra``."""
    data = Graph()
    skip = [p.resolve() for p in skip]
    for path in sorted(graph_dir.rglob("*.ttl")):
        resolved = path.resolve()
        if shapes_dir in resolved.parents or any(s == resolved or s in resolved.parents for s in skip):
            continue
        data.parse(path, format="turtle")
    if extra is not None:
        data.parse(data=extra, format="turtle")
    return _rebase(data, base)


def _shapes(shapes_dir: Path, base: str) -> Graph:
    shapes = Graph()
    if shapes_dir.is_dir():
        for path in sorted(shapes_dir.rglob("*.ttl")):
            shapes.parse(path, format="turtle")
    return _rebase(shapes, base)


def _unsupported(graph_dir: Path) -> list[Path]:
    """Files under graph/ that the loader never reads, as ``load()`` lists them."""
    return sorted(
        p for p in graph_dir.rglob("*") if p.is_file() and p.suffix.lower() not in (".ttl", ".md")
    )


def _write_all(outputs: dict[Path, bytes]) -> None:
    """Write every output through a temporary file in its own directory, then replace."""
    temps: list[tuple[Path, Path]] = []
    try:
        for target, content in outputs.items():
            target.parent.mkdir(parents=True, exist_ok=True)
            temp = target.with_name(target.name + ".tmp")
            temp.write_bytes(content)
            temps.append((temp, target))
    except BaseException:
        for temp, _ in temps:
            temp.unlink(missing_ok=True)
        raise
    for index, (temp, target) in enumerate(temps):
        try:
            os.replace(temp, target)
        except BaseException:
            for remaining, _ in temps[index:]:
                remaining.unlink(missing_ok=True)
            raise


@dataclass
class RunReport:
    outputs: list[Path]
    computed: list[Computed]
    state: ScriptState


def run_pipeline(
    root: Path = REPO_ROOT,
    graph_dir: Path | None = None,
    shapes_dir: Path | None = None,
    derived_dir: Path | None = None,
    results_dir: Path | None = None,
    series: tuple[SeriesSpec, ...] = SERIES,
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
    state: ScriptState | None = None,
) -> RunReport:
    """Verify, compute and write. Raises :class:`SeriesError` or :class:`PipelineError`
    before anything is written."""
    started = now().replace(microsecond=0)
    root = Path(root).resolve()
    graph_dir = Path(graph_dir or root / "graph").resolve()
    shapes_dir = Path(shapes_dir or graph_dir / SHAPES_SUBDIR).resolve()
    derived_dir = Path(derived_dir or root / DERIVED_SUBDIR).resolve()
    results_dir = Path(results_dir or graph_dir / RESULTS_SUBDIR).resolve()
    base = configured_base()

    if not graph_dir.is_dir():
        raise PipelineError(f"graph directory not found: {graph_dir}")
    own_outputs = [graph_dir / RESULTS_SUBDIR / RESULTS_FILE, results_dir / RESULTS_FILE]
    descriptions = _graph_without(graph_dir, shapes_dir, own_outputs, None, base)
    shapes = _shapes(shapes_dir, base)
    computed: list[Computed] = []
    for spec in series:
        raw = raw_input(descriptions, base, spec.slug)
        path = root / raw.local_path
        if not path.is_file():
            raise SeriesError(raw.local_path, None, "file not found")
        actual = sha256_of(path)
        if actual != raw.sha256:
            raise SeriesError(
                raw.local_path, None,
                f"SHA-256 {actual} does not match {raw.sha256} in the distribution of dataset:{spec.slug}",
            )
        parsed = spec.parse(path, raw.local_path)
        means = calendar_day_means(parsed)
        if spec.result_variable not in parsed.variables:
            raise PipelineError(f"dataset:{spec.slug} has no variable {spec.result_variable!r}")
        if means[spec.result_variable][spec.result_day].n == 0:
            raise SeriesError(raw.local_path, None, f"no {spec.result_variable} value on {month_day(spec.result_day)}")
        computed.append(Computed(spec, raw, parsed.variables, means, derived_csv(parsed.variables, means)))

    state = state or script_state()
    ended = now().replace(microsecond=0)
    turtle = results_turtle(computed, base, state, started, ended)
    results_file = results_dir / RESULTS_FILE

    try:
        new_graph = _graph_without(graph_dir, shapes_dir, own_outputs, turtle, base)
    except Exception as exc:  # pragma: no cover - the generated Turtle is ours
        raise PipelineError(f"the generated results do not parse: {exc}") from None
    problems = check_graph(LoadedGraph(
        data=new_graph, shapes=shapes, base=base, unsupported=_unsupported(graph_dir),
    ))
    if problems:
        raise PipelineError("the graph after this run would fail the check:\n" + "\n".join(map(str, problems)))

    outputs = {derived_dir / c.spec.derived_file: c.csv for c in computed}
    outputs[results_file] = turtle.encode("utf-8")
    _write_all(outputs)
    return RunReport(outputs=list(outputs), computed=computed, state=state)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="vaderlore-pipeline", description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(REPO_ROOT), help=":localPath values are relative to this (default: the repository)")
    parser.add_argument("--graph", default=None, help="graph directory (default: ROOT/graph)")
    parser.add_argument("--shapes", default=None, help="shapes directory (default: GRAPH/shapes)")
    parser.add_argument("--derived", default=None, help="derived CSV directory (default: ROOT/data/derived)")
    parser.add_argument("--results", default=None, help="results directory (default: GRAPH/results)")
    args = parser.parse_args(argv)
    try:
        report = run_pipeline(
            Path(args.root),
            graph_dir=Path(args.graph) if args.graph else None,
            shapes_dir=Path(args.shapes) if args.shapes else None,
            derived_dir=Path(args.derived) if args.derived else None,
            results_dir=Path(args.results) if args.results else None,
        )
    except (SeriesError, PipelineError) as exc:
        print(f"FAIL {exc}")
        print("Nothing was written.")
        return 1
    except Exception as exc:  # unreadable Turtle and the like: a failed run, not a crash
        print(f"FAIL {type(exc).__name__}: {exc}")
        print("Nothing was written.")
        return 1
    if report.state.dirty:
        print(f"WARNING {SCRIPT_DIR}/ has uncommitted changes: the run records :uncommittedChanges true. "
              "Commit the code and rerun for a reproducible result.")
    for c in report.computed:
        m = c.means[c.spec.result_variable][c.spec.result_day]
        print(f"result:{c.spec.result_id} = {m.mean:.2f} (n = {m.n}, {m.first_year}–{m.last_year})")
    for path in report.outputs:
        try:
            shown = path.relative_to(Path(args.root).resolve()).as_posix()
        except ValueError:
            shown = str(path)
        print(f"wrote {shown}")
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
