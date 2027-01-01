"""Tests for the weather data pipeline (story 5.1): one per I/O matrix row, the
acceptance criteria on the real data, and the parsers. Fixture runs use the small raw
files and dataset descriptions in tests/fixtures/pipeline/, the real places, agents and
shapes, and write into a temporary copy, never into the repository."""

from __future__ import annotations

import hashlib
import io
import shutil
import zipfile
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from rdflib import Graph, URIRef
from rdflib.namespace import DCTERMS

from vaderlore import pipeline
from vaderlore.check import check_graph, main as check_main
from vaderlore.graph import GRAPH_DIR, REPO_ROOT, load
from vaderlore.pipeline import (
    SERIES, PipelineError, ScriptState, calendar_day_means, run_pipeline,
)
from vaderlore.series import (
    SeriesError, parse_smhi_precipitation, parse_stockholm_temperature, parse_uppsala_temperature,
)

FIXTURE = Path(__file__).parent / "fixtures" / "pipeline"
SHAPES = GRAPH_DIR / "shapes"
CLEAN = ScriptState(commit="0" * 40, dirty=False, repository=None)
DIRTY = ScriptState(commit="1" * 40, dirty=True, repository=None)
FIXED_NOW = lambda: datetime(2026, 12, 24, 12, 0, 0, tzinfo=UTC)  # noqa: E731

RAW = {
    "uppsala": "data/raw/uppsala_tm_1722_2025.zip",
    "stockholm": "data/raw/stockholm_daily_mean_temperature.csv",
    "precipitation": "data/raw/smhi-p5-97520-corrected-archive.csv",
}
TTL = {
    "uppsala": "graph/datasets/uppsala-temperature.ttl",
    "stockholm": "graph/datasets/stockholm-temperature.ttl",
    "precipitation": "graph/datasets/uppsala-precipitation-97520.ttl",
}

OBSERVATIONS_WITH_PROVENANCE = """
PREFIX sosa: <http://www.w3.org/ns/sosa/>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX dcat: <http://www.w3.org/ns/dcat#>
PREFIX dct:  <http://purl.org/dc/terms/>
PREFIX qudt: <http://qudt.org/schema/qudt/>
PREFIX schema: <https://schema.org/>
PREFIX spdx: <http://spdx.org/rdf/terms#>
PREFIX v: <%(base)s>
SELECT DISTINCT ?obs ?value ?n ?dataset ?dversion ?downloaded ?sversion ?commit ?ended WHERE {
    ?obs a sosa:Observation ;
         sosa:hasResult [ qudt:numericValue ?value ; qudt:unit ?unit ] ;
         v:sampleSize ?n ;
         prov:wasDerivedFrom ?dataset ;
         prov:wasGeneratedBy ?run .
    ?dataset a dcat:Dataset ; dct:license ?licence ; dcat:distribution ?dist .
    ?run a prov:Activity ; prov:used ?dist , ?script ; prov:endedAtTime ?ended .
    ?dist dcat:version ?dversion ; v:downloadedOn ?downloaded ; spdx:checksum ?sum .
    ?script a schema:SoftwareSourceCode ; schema:version ?sversion ; v:gitCommit ?commit .
}
"""

DATASETS_WITHOUT_LICENCE = """
PREFIX dcat: <http://www.w3.org/ns/dcat#>
PREFIX dct:  <http://purl.org/dc/terms/>
SELECT ?d WHERE { ?d a dcat:Dataset . FILTER NOT EXISTS { ?d dct:license ?l } }
"""


# --- Helpers -------------------------------------------------------------------------------

@pytest.fixture
def root(tmp_path: Path) -> Path:
    """A repository-like tree: the fixture raw files and dataset descriptions, plus the
    real places and agents."""
    shutil.copytree(FIXTURE / "data", tmp_path / "data")
    shutil.copytree(FIXTURE / "graph", tmp_path / "graph")
    shutil.copy(GRAPH_DIR / "datasets" / "places.ttl", tmp_path / "graph" / "datasets" / "places.ttl")
    (tmp_path / "graph" / "agents").mkdir()
    shutil.copy(GRAPH_DIR / "agents" / "agents.ttl", tmp_path / "graph" / "agents" / "agents.ttl")
    return tmp_path


def run(root: Path, state: ScriptState = CLEAN, now=FIXED_NOW):
    return run_pipeline(root, shapes_dir=SHAPES, state=state, now=now)


def outputs(root: Path) -> dict[str, bytes]:
    """Every file under data/derived/ and graph/results/, by path."""
    found = {}
    for sub in ("data/derived", "graph/results"):
        for path in sorted((root / sub).rglob("*")) if (root / sub).exists() else []:
            if path.is_file():
                found[path.relative_to(root).as_posix()] = path.read_bytes()
    return found


def results_graph(root: Path) -> Graph:
    return load(root / "graph", SHAPES).data


def rewrite(root: Path, series: str, transform) -> None:
    """Change a raw fixture file and update its checksum in its dataset description, so
    the parser (not the checksum) sees the change."""
    path = root / RAW[series]
    old = hashlib.sha256(path.read_bytes()).hexdigest()
    path.write_bytes(transform(path.read_bytes()))
    new = hashlib.sha256(path.read_bytes()).hexdigest()
    ttl = root / TTL[series]
    ttl.write_text(ttl.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")


def replace_line(old: bytes, new: bytes):
    def transform(data: bytes) -> bytes:
        assert old in data, old
        return data.replace(old, new, 1)
    return transform


def in_zip(transform):
    """Apply ``transform`` to the .dat file inside the Uppsala zip."""
    def outer(data: bytes) -> bytes:
        source = zipfile.ZipFile(io.BytesIO(data))
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as target:
            for name in source.namelist():
                content = source.read(name)
                target.writestr(name, transform(content) if name.endswith(".dat") else content)
        return buf.getvalue()
    return outer


def result(graph: Graph, base: str, local: str):
    obs = URIRef(f"{base}result/{local}")
    value = graph.value(graph.value(obs, URIRef("http://www.w3.org/ns/sosa/hasResult")),
                        URIRef("http://qudt.org/schema/qudt/numericValue"))
    n = graph.value(obs, URIRef(base + "sampleSize"))
    return Decimal(str(value)), int(n)


# --- FR-DAT-01: happy path -----------------------------------------------------------------

def test_happy_path_writes_csvs_and_results_with_provenance(root):
    report = run(root)
    files = outputs(root)
    assert set(files) == {
        "data/derived/uppsala-temperature-calendar-day-means.csv",
        "data/derived/stockholm-temperature-calendar-day-means.csv",
        "data/derived/uppsala-precipitation-97520-calendar-day-means.csv",
        "graph/results/calendar-day-means.ttl",
    }
    for name, content in files.items():
        if name.endswith(".csv"):
            assert len(content.decode().splitlines()) == 367  # header + 366 days
    loaded = load(root / "graph", SHAPES)
    assert check_graph(loaded) == []
    rows = list(loaded.data.query(OBSERVATIONS_WITH_PROVENANCE % {"base": loaded.base}))
    assert len(rows) == 3
    for row in rows:
        assert str(row.commit) == CLEAN.commit
        assert row.ended.toPython() == FIXED_NOW()
    assert result(loaded.data, loaded.base, "uppsala-temperature-observed-mean-0202") == (Decimal("0.25"), 2)
    assert result(loaded.data, loaded.base, "stockholm-temperature-raw-mean-0202") == (Decimal("0.40"), 1)
    assert result(loaded.data, loaded.base, "uppsala-precipitation-97520-mean-0727") == (Decimal("1.05"), 2)
    assert len(report.computed) == 3


def test_check_counts_datasets_and_derived_results(root, capsys):
    run(root)
    assert check_main([str(root / "graph"), "--shapes", str(SHAPES)]) == 0
    assert "6 datasets, 3 derived results" in capsys.readouterr().out


def test_derived_csv_columns_and_values(root):
    run(root)
    lines = (root / "data/derived/stockholm-temperature-calendar-day-means.csv").read_text().splitlines()
    assert lines[0] == "calendar_day,n_raw,mean_raw,n_homo,mean_homo,n_adjust,mean_adjust"
    assert lines[1].startswith("--01-01,")
    feb2 = next(line for line in lines if line.startswith("--02-02,"))
    assert feb2 == "--02-02,1,0.40,2,-0.35,2,-0.35"


def test_day_without_values_has_n_0_and_an_empty_mean():
    from datetime import date
    from vaderlore.series import Series
    from vaderlore.pipeline import derived_csv
    series = Series(("t",), [(date(2001, 1, 1), (Decimal("1.0"),))])
    lines = derived_csv(series.variables, calendar_day_means(series)).decode().splitlines()
    assert lines[:3] == ["calendar_day,n_t,mean_t", "--01-01,1,1.00", "--01-02,0,"]
    assert len(lines) == 367


# --- FR-DAT-01: missing file ---------------------------------------------------------------

def test_missing_file_exits_1_naming_it_and_leaves_outputs(root, capsys, monkeypatch):
    run(root)
    before = outputs(root)
    (root / RAW["stockholm"]).unlink()
    monkeypatch.setattr(pipeline, "script_state", lambda: CLEAN)
    assert pipeline.main(["--root", str(root), "--shapes", str(SHAPES)]) == 1
    out = capsys.readouterr().out
    assert "data/raw/stockholm_daily_mean_temperature.csv" in out and "file not found" in out
    assert outputs(root) == before


# --- FR-DAT-01: corrupted file -------------------------------------------------------------

def test_checksum_mismatch_exits_1_naming_the_file(root, capsys, monkeypatch):
    run(root)
    before = outputs(root)
    path = root / RAW["precipitation"]
    path.write_bytes(path.read_bytes().replace(b";0.7;G", b";0.8;G", 1))
    monkeypatch.setattr(pipeline, "script_state", lambda: CLEAN)
    assert pipeline.main(["--root", str(root), "--shapes", str(SHAPES)]) == 1
    out = capsys.readouterr().out
    assert "smhi-p5-97520-corrected-archive.csv" in out and "SHA-256" in out
    assert outputs(root) == before


@pytest.mark.parametrize(
    "series, transform, reason",
    [
        ("stockholm", replace_line(b"2003-03-01,", b"2003-03-0x,"), "unparseable date"),
        ("stockholm", replace_line(b"2003-03-01,", b"2003-02-29,"), "impossible date"),
        ("stockholm", replace_line(b"2003-03-02,", b"2003-03-01,"), "duplicate date"),
        ("stockholm", replace_line(b"\n2003-03-02,-0.5,-1.0,-1.0,3", b"\n2003-03-02,-0.5,-1.0,3"), "expected 5 columns"),
        ("stockholm", replace_line(b"2003-05-01,1.8,1.3,1.3,3\n", b""), "gap"),
        ("stockholm", replace_line(b"2003-05-01,1.8", b"2003-05-01,91.8"), "outside"),
        ("stockholm", replace_line(b",3\n", b",7\n"), "unknown site code"),
        ("precipitation", replace_line(b";0.7;G", b";0.7;X"), "unknown quality code"),
        ("precipitation", replace_line(b";0.7;G", b";-0.7;G"), "outside"),
        ("precipitation", replace_line(b";0.7;G", b";0,7;G"), "unparseable precipitation"),
        ("uppsala", in_zip(replace_line(b"2000  2  2", b"2000  2 30")), "impossible date"),
        ("uppsala", in_zip(replace_line(b"2000  2  2", b"2000  2  1")), "duplicate date"),
        ("uppsala", in_zip(replace_line(b"2000  2  2    .4    .1 1", b"2000  2  2    .4    .1 9")), "unknown data source code"),
    ],
    ids=[
        "unparseable-date", "impossible-date", "duplicate-date", "bad-row", "gap",
        "out-of-range", "unknown-site", "unknown-quality", "negative-precipitation",
        "decimal-comma", "uppsala-impossible-date", "uppsala-duplicate", "uppsala-unknown-source",
    ],
)
def test_bad_row_exits_1_naming_file_and_line(root, capsys, monkeypatch, series, transform, reason):
    run(root)
    before = outputs(root)
    rewrite(root, series, transform)
    monkeypatch.setattr(pipeline, "script_state", lambda: CLEAN)
    assert pipeline.main(["--root", str(root), "--shapes", str(SHAPES)]) == 1
    out = capsys.readouterr().out
    assert Path(RAW[series]).name in out
    assert ", line " in out and reason in out
    assert outputs(root) == before


def test_precipitation_file_without_data_header_exits_1_naming_it(root, capsys, monkeypatch):
    run(root)
    before = outputs(root)
    rewrite(root, "precipitation", replace_line("Från Datum Tid (UTC);".encode(), b"From;"))
    monkeypatch.setattr(pipeline, "script_state", lambda: CLEAN)
    assert pipeline.main(["--root", str(root), "--shapes", str(SHAPES)]) == 1
    out = capsys.readouterr().out
    assert "smhi-p5-97520-corrected-archive.csv" in out and "no data header" in out
    assert outputs(root) == before


def test_broken_old_results_file_is_regenerated(root):
    results = root / "graph" / "results" / "calendar-day-means.ttl"
    results.parent.mkdir(parents=True)
    results.write_text("<<<<<<< not turtle", encoding="utf-8")
    run(root)
    assert check_graph(load(root / "graph", SHAPES)) == []


def test_non_turtle_file_under_graph_fails_before_writing(root):
    (root / "graph" / "datasets" / "notes.txt").write_text("stray", encoding="utf-8")
    with pytest.raises(PipelineError) as error:
        run(root)
    assert "notes.txt" in str(error.value)
    assert outputs(root) == {}


def test_failed_replace_leaves_no_temp_files(root, monkeypatch):
    real_replace = pipeline.os.replace
    calls = []

    def flaky(src, dst):
        calls.append(dst)
        if len(calls) == 2:
            raise PermissionError("locked")
        real_replace(src, dst)

    monkeypatch.setattr(pipeline.os, "replace", flaky)
    with pytest.raises(PermissionError):
        run(root)
    assert not list(root.rglob("*.tmp"))


@pytest.mark.parametrize(
    "remote, expected",
    [
        ("https://github.com/o/r.git", "https://github.com/o/r"),
        ("https://user:token@github.com/o/r.git", "https://github.com/o/r"),
        ("https://token@example.com:8443/o/r", "https://example.com:8443/o/r"),
        ("git@github.com:o/r.git", None),
        ("", None),
    ],
)
def test_repository_url_never_carries_credentials(remote, expected):
    assert pipeline.public_repository_url(remote) == expected


def test_gap_between_days():
    text = "date,raw,homo,adjust,site\n2003-01-01,1.0,1.0,1.0,1\n2003-01-04,1.0,1.0,1.0,1\n"
    with pytest.raises(SeriesError) as error:
        _parse_text(parse_stockholm_temperature, text)
    assert error.value.line == 3
    assert "gap" in error.value.reason and "2003-01-02 to 2003-01-03" in error.value.reason


def test_failed_run_creates_no_output_dirs(root):
    (root / RAW["uppsala"]).unlink()
    with pytest.raises(SeriesError):
        run(root)
    assert outputs(root) == {}
    assert not (root / "data" / "derived").exists()


# --- FR-DAT-03: missing values and 29 February ---------------------------------------------

def test_missing_value_is_left_out_of_that_variables_mean(root):
    run(root)
    graph = results_graph(root)
    base = load(root / "graph", SHAPES).base
    # 2004-02-02 raw is -999.0: raw counts only 2003 (n 1); homo counts both years.
    assert result(graph, base, "stockholm-temperature-raw-mean-0202") == (Decimal("0.40"), 1)


def test_leap_day_mean_is_over_leap_years_only(root):
    run(root)
    lines = (root / "data/derived/uppsala-temperature-calendar-day-means.csv").read_text().splitlines()
    feb29 = next(line for line in lines if line.startswith("--02-29,"))
    feb28 = next(line for line in lines if line.startswith("--02-28,"))
    assert feb29 == "--02-29,1,-1.00,1,-1.30"   # 2000 only; 2001 has no 29 February
    assert feb28.split(",")[1] == "2"


def test_calendar_day_means_rounds_half_away_from_zero():
    from vaderlore.series import Series
    from datetime import date
    series = Series(("t",), [(date(2001, 1, 1), (Decimal("-0.1"),)), (date(2002, 1, 1), (Decimal("-0.4"),))])
    m = calendar_day_means(series)["t"][(1, 1)]
    assert (m.n, m.mean, m.first_year, m.last_year) == (2, Decimal("-0.25"), 2001, 2002)
    series = Series(("t",), [(date(2001, 1, 1), (Decimal("0.1"),)), (date(2002, 1, 1), (Decimal("0.0"),)),
                             (date(2003, 1, 1), (Decimal("0.0"),))])
    assert calendar_day_means(series)["t"][(1, 1)].mean == Decimal("0.03")


# --- FR-KG-11: the graph after a run --------------------------------------------------------

def test_every_dataset_has_a_licence_and_the_check_names_a_missing_one(root):
    run(root)
    loaded = load(root / "graph", SHAPES)
    assert list(loaded.data.query(DATASETS_WITHOUT_LICENCE)) == []
    dataset = URIRef(loaded.base + "dataset/stockholm-temperature")
    loaded.data.remove((dataset, DCTERMS.license, None))
    problems = check_graph(loaded)
    assert {p.node for p in problems} == {"dataset:stockholm-temperature"}
    assert any("dct:license" in p.message for p in problems)


@pytest.mark.parametrize(
    "predicate",
    [
        "http://www.w3.org/ns/dcat#landingPage",
        "{base}creditText",
        "{base}processingNote",
        "http://purl.org/dc/terms/publisher",
    ],
)
def test_check_names_a_dataset_missing_a_field(root, predicate):
    loaded = load(root / "graph", SHAPES)
    dataset = URIRef(loaded.base + "dataset/uppsala-temperature")
    loaded.data.remove((dataset, URIRef(predicate.format(base=loaded.base)), None))
    assert {p.node for p in check_graph(loaded)} == {"dataset:uppsala-temperature"}


def test_check_names_a_distribution_without_its_download_date(root):
    loaded = load(root / "graph", SHAPES)
    dist = URIRef(loaded.base + "dataset/uppsala-temperature-2026-01-09")
    loaded.data.remove((dist, URIRef(loaded.base + "downloadedOn"), None))
    assert {p.node for p in check_graph(loaded)} == {"dataset:uppsala-temperature"}


def test_check_names_an_observation_without_its_run(root):
    run(root)
    loaded = load(root / "graph", SHAPES)
    obs = URIRef(loaded.base + "result/uppsala-temperature-observed-mean-0202")
    loaded.data.remove((obs, URIRef("http://www.w3.org/ns/prov#wasGeneratedBy"), None))
    assert {p.node for p in check_graph(loaded)} == {"result:uppsala-temperature-observed-mean-0202"}


def test_check_names_an_observation_whose_run_has_no_git_commit(root):
    run(root)
    loaded = load(root / "graph", SHAPES)
    loaded.data.remove((None, URIRef(loaded.base + "gitCommit"), None))
    nodes = {p.node for p in check_graph(loaded)}
    assert "result:uppsala-temperature-observed-mean-0202" in nodes


# --- INV-2: uncommitted changes -------------------------------------------------------------

def test_uncommitted_changes_are_recorded_and_warned(root, capsys, monkeypatch):
    monkeypatch.setattr(pipeline, "script_state", lambda: DIRTY)
    assert pipeline.main(["--root", str(root), "--shapes", str(SHAPES)]) == 0
    out = capsys.readouterr().out
    assert "WARNING" in out and "uncommitted" in out
    text = (root / "graph/results/calendar-day-means.ttl").read_text(encoding="utf-8")
    assert ':uncommittedChanges "true"^^xsd:boolean' in text
    assert f':gitCommit "{DIRTY.commit}"^^xsd:token' in text


def test_script_state_reads_the_real_repository():
    state = pipeline.script_state()
    assert len(state.commit) == 40


# --- FR-KG-11: reruns ------------------------------------------------------------------------

def test_rerun_gives_byte_identical_csvs(root):
    run(root, now=lambda: datetime(2026, 12, 24, 12, 0, tzinfo=UTC))
    first = {k: v for k, v in outputs(root).items() if k.endswith(".csv")}
    run(root, now=lambda: datetime(2026, 12, 25, 9, 30, tzinfo=UTC))
    second = {k: v for k, v in outputs(root).items() if k.endswith(".csv")}
    assert first == second
    # The results keep their IRIs; the run is new.
    text = (root / "graph/results/calendar-day-means.ttl").read_text(encoding="utf-8")
    assert "run:calendar-day-means-20261225T093000Z" in text
    assert "result:uppsala-temperature-observed-mean-0202" in text


def test_invalid_graph_after_run_writes_nothing(root):
    (root / "graph" / "agents" / "agents.ttl").unlink()  # agent:vaderlore, the publisher, is gone
    with pytest.raises(PipelineError) as error:
        run(root)
    assert "dct:publisher" in str(error.value)
    assert outputs(root) == {}


# --- The real data (acceptance criteria) -----------------------------------------------------

def test_real_raw_files_match_their_descriptions(real_graph):
    loaded = real_graph
    for spec in SERIES:
        raw = pipeline.raw_input(loaded.data, loaded.base, spec.slug)
        assert pipeline.sha256_of(REPO_ROOT / raw.local_path) == raw.sha256


def test_real_data_uppsala_2_february(tmp_path, small_graph):
    # The small graph holds every dataset and raw-input description of the real graph; the
    # raw and derived files are the committed ones under REPO_ROOT.
    report = run_pipeline(
        REPO_ROOT, graph_dir=small_graph, derived_dir=tmp_path / "derived", results_dir=tmp_path / "results",
        state=CLEAN, now=FIXED_NOW,
    )
    by_id = {c.spec.result_id: c.means[c.spec.result_variable][c.spec.result_day] for c in report.computed}
    upp = by_id["uppsala-temperature-observed-mean-0202"]
    assert (upp.mean, upp.n, upp.first_year, upp.last_year) == (Decimal("-4.02"), 304, 1722, 2025)
    assert by_id["stockholm-temperature-raw-mean-0202"].n == 271
    assert by_id["uppsala-precipitation-97520-mean-0727"].n == 191
    uppsala = next(c for c in report.computed if c.spec.slug == "uppsala-temperature")
    assert uppsala.means["observed"][(2, 29)].n == 74  # leap years 1724-2024, not 1800 or 1900
    stockholm = next(c for c in report.computed if c.spec.slug == "stockholm-temperature")
    # 1756-04-09 raw is -999.0: one year fewer for raw than for homo.
    assert stockholm.means["raw"][(4, 9)].n == stockholm.means["homo"][(4, 9)].n - 1
    # The committed derived CSVs are what the pipeline produces from the committed raw files.
    for c in report.computed:
        committed = REPO_ROOT / "data" / "derived" / c.spec.derived_file
        assert committed.read_bytes() == (tmp_path / "derived" / c.spec.derived_file).read_bytes()


def test_real_graph_has_full_provenance_on_every_observation(real_graph, small_graph):
    loaded = real_graph
    # The SHACL check of the full real graph is test_check.test_real_graph_passes; the small
    # graph holds every dataset, raw input and result file, so check those here.
    assert check_graph(load(small_graph, small_graph / "shapes")) == []
    assert list(loaded.data.query(DATASETS_WITHOUT_LICENCE)) == []
    rows = list(loaded.data.query(OBSERVATIONS_WITH_PROVENANCE % {"base": loaded.base}))
    observations = {str(r.obs) for r in rows}
    # Our own tests: the 4 of story 4.4 (main result, variants and two periods), and the 18
    # January sayings of story 4.7 (today, historically, variants, periods where both are long).
    own_tests = {o for o in observations if o.startswith(loaded.base + "result/own-test-")}
    january = {o for o in own_tests if o.startswith(loaded.base + "result/own-test-jan-")}
    february = {o for o in own_tests if o.startswith(loaded.base + "result/own-test-feb-")}  # story 4.8
    assert (len(own_tests - january - february), len(january), len(february)) == (21, 84, 58)
    assert observations - own_tests == {
        loaded.base + "result/uppsala-temperature-observed-mean-0202",
        loaded.base + "result/stockholm-temperature-raw-mean-0202",
        loaded.base + "result/uppsala-precipitation-97520-mean-0727",
    }
    upp = [r for r in rows if str(r.obs).endswith("uppsala-temperature-observed-mean-0202")][0]
    assert (Decimal(str(upp.value)), int(upp.n)) == (Decimal("-4.02"), 304)


# --- Parsers ---------------------------------------------------------------------------------

def _parse_text(parser, text: str, tmp: Path | None = None):
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "series.csv"
        path.write_bytes(text.encode("utf-8"))
        return parser(path, "series.csv")


def test_stockholm_parser_reads_missing_as_none():
    series = _parse_text(parse_stockholm_temperature, "date,raw,homo,adjust,site\n1756-04-09,-999.0,-0.2,-0.2,2\n")
    assert series.rows[0][1] == (None, Decimal("-0.2"), Decimal("-0.2"))


def test_stockholm_parser_rejects_a_wrong_header():
    with pytest.raises(SeriesError) as error:
        _parse_text(parse_stockholm_temperature, "date,raw,homo\n")
    assert error.value.line == 1


def test_precipitation_parser_requires_the_station(tmp_path):
    text = (FIXTURE / RAW["precipitation"]).read_text(encoding="utf-8-sig").replace(";97520;", ";98210;")
    with pytest.raises(SeriesError) as error:
        _parse_text(parse_smhi_precipitation, text)
    assert "97520" in error.value.reason


def test_uppsala_parser_reads_decimals_without_leading_zero(tmp_path):
    path = tmp_path / "u.zip"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("u.dat", b"1753  2 18   -.4   .9 1\r\n1753  2 19  -1.0  -1.1 5\r\n")
    series = parse_uppsala_temperature(path)
    assert series.rows[0][1] == (Decimal("-0.4"), Decimal("0.9"))
    assert len(series.rows) == 2


def test_uppsala_parser_rejects_a_zip_without_a_dat_file(tmp_path):
    path = tmp_path / "u.zip"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("readme.txt", b"no data")
    with pytest.raises(SeriesError) as error:
        parse_uppsala_temperature(path)
    assert ".dat" in error.value.reason
