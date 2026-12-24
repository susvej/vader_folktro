---
title: 'SMHI series become derived results in the graph, with DCAT and provenance'
type: feature
ticket: 1
created: '2026-12-24'
status: built
baseline_revision: '9d8e00e79c24358311cb7d7104839553ffec2548'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/research/weather-data-modelling/summary.md
  - _bmad-output/initiative-vaderlore-och-historia/research/weather-data-modelling/examples/a-sosa-prov-dcat.ttl
  - _bmad-output/initiative-vaderlore-och-historia/research/smhi-series/smhi-series.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-DAT-01, FR-DAT-03, FR-KG-09, FR-KG-11, NFR-LIC-03, INV-1, INV-2, INV-6

**Problem:** The graph has no weather data yet. Verdicts and pages need derived numbers (such as the Uppsala mean for 2 February) that carry their dataset, script and run, as spike 2.1 decided.

**Approach:** Add one command, `uv run vaderlore-pipeline`. It reads three raw series files: Uppsala temperature (data sheet A), Stockholm temperature (B) and Uppsala precipitation, station 97520 (D). It checks each file against its DCAT description in `graph/datasets/` and computes calendar-day means. The full 366-day tables are written as derived CSV files (R1). Only the selected per-date results become `sosa:Observation`s in `graph/results/`, with PROV-O provenance to the run, the script and the dataset.

## Boundaries & Constraints

**Always:** INV-1, INV-2, INV-6. Every dataset (raw or derived) carries publisher, licence, landing page, an SMHI credit line (for Stockholm: Bolin Centre/ODC-By, plus SMHI 98230 from 2013) and a statement that the data has been processed, using the credit wording in data sheets A, B and D. Raw series stay files; they are never turned into triples (A-05). Vocabularies are SOSA 2017 core, PROV-O, DCAT 3 (`spdx:checksum` for SHA-256), CF names as P07 IRIs (`air_temperature` = CFSN0023, `lwe_thickness_of_precipitation_amount` = CFSN0569) and QUDT units, following `a-sosa-prov-dcat.ttl`. Before writing anything, the pipeline verifies and computes every input; any failure leaves `data/derived/` and `graph/results/` untouched.

**Decisions (builder, 2026-12-24):** (1) The three raw files are committed under `data/raw/` as downloaded, and the pipeline verifies each against the SHA-256 in its DCAT distribution. (2) The graph gets one result per series: `result:uppsala-temperature-observed-mean-0202`, `result:stockholm-temperature-raw-mean-0202` and `result:uppsala-precipitation-97520-mean-0727`. Everything else stays in the derived CSVs (R1).

**Never:** No statistical tests or verdict links (4.4). No temperature-trend story (5.2). No current-weather API (5.3). No pressure series and no Stockholm precipitation (98210). No RDF Data Cube and no SOSA 2023 terms. Do not edit the main working tree; work only in the `feat/5.1-smhi-pipeline` worktree.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-DAT-01 | Happy path | 3 raw files match their checksums | Derived CSVs plus `graph/results/*.ttl`; each observation has a run with dataset distribution + version, script version + git commit, and end time; `vaderlore-check` OK | No error expected |
| FR-DAT-01 | Missing file | A raw file is absent | Exit 1 naming the file | Outputs byte-identical to before |
| FR-DAT-01 | Corrupted file | Checksum mismatch, or a bad row (unparseable, impossible date, gap or duplicate date, value out of range, unknown quality code) | Exit 1 naming the file and the line or reason | Outputs byte-identical to before |
| FR-DAT-03 | Missing values | Stockholm raw −999.0 | Left out of that variable's mean; `:sampleSize` counts only real values | No error |
| FR-DAT-03 | 29 February | Leap day | Mean over leap years only, with its own n | No error |
| FR-KG-11 | Graph after run | Each dataset | DCAT description with licence, publisher, landing page, distribution (access URL, download date, checksum) | Check fails naming the node if anything is missing |
| INV-2 | Script files modified but not committed | Dirty `src/vaderlore/` | Run records `:uncommittedChanges true` and prints a warning | Continues |

</frozen-after-approval>

## Code Map

- `src/vaderlore/graph.py` -- `load()`, `vocab()`, `REPO_ROOT`, `PLACEHOLDER_BASE`; reuse to read the DCAT distributions. Not changed.
- `src/vaderlore/check.py` -- `NON_TEXT_DATATYPES` (add `hexBinary`); `counts()`/`main()` add datasets and derived results. Keep edits additive: 2.4 may still touch this file on the parent branch.
- `graph/ontology/vaderlore.ttl:236-271` -- R2 local terms already declared (`:downloadedOn`, `:calendarDay`, `:sampleSize`, `:supportedBy`). Append `:localPath`, `:gitCommit`, `:uncommittedChanges`, `:creditText`, `:processingNote`.
- `graph/shapes/shapes.ttl` -- append dataset, distribution, observation and run shapes. Existing shapes stay unchanged.
- `tests/test_check.py` -- style to follow: one test per matrix row, fixtures validated with the real shapes.
- `research/smhi-series/samples/` -- real header/row formats. Uppsala `.dat` inside the zip: whitespace-separated, CRLF, `.9` decimals, Gregorian throughout (1753-02-18..28 present). Precipitation CSV: UTF-8 BOM, ~10 metadata lines, data after the `Från Datum Tid (UTC);…` header, a trailing metadata column, quality G/Y.

## Tasks & Acceptance

**Execution:**
- [x] `data/raw/` + `data/README.md` -- the three raw files as downloaded 2026-12-24 (SHA-256 recorded below); the README gives credits and how to refresh a file -- decision 1.
- [x] `graph/datasets/{uppsala-temperature,stockholm-temperature,uppsala-precipitation-97520,places}.ttl` -- hand-written DCAT dataset + distribution, publisher agents (SMHI, Bolin Centre), feature-of-interest places -- FR-KG-09, FR-KG-11, NFR-LIC-03.
- [x] `src/vaderlore/series.py` -- strict parsers for the 3 formats -> daily rows; raise `SeriesError(file, line, reason)` -- FR-DAT-01 missing input.
- [x] `src/vaderlore/pipeline.py` -- series registry; verify checksum against graph; calendar-day means; write derived CSV + `graph/results/calendar-day-means.ttl` via temp files then `os.replace`; CLI `main()` -- FR-DAT-01, FR-KG-11.
- [x] `pyproject.toml` -- `vaderlore-pipeline` script entry.
- [x] ontology, shapes, `check.py` -- as in the Code Map.
- [x] `tests/test_pipeline.py` + `tests/fixtures/pipeline/` -- small raw fixtures with their own dataset TTL; one test per matrix row plus the real-data verify case.
- [x] `README.md` -- "Weather data pipeline" section: layout, run, refresh, credits.
- [x] Run the pipeline on the real data and commit the outputs.

**Acceptance Criteria:**
- FR-DAT-01: WHEN the pipeline runs from a fresh clone, the graph shall contain `result:uppsala-temperature-observed-mean-0202` with value −4.02 °C, n = 304, a run with dataset version, script version and run date.
- FR-KG-11: WHEN `vaderlore-check` runs after the pipeline, it shall print OK, and a SPARQL query in the tests shall find a licence on every `dcat:Dataset` and full provenance on every `sosa:Observation`.
- FR-KG-11: WHEN the pipeline runs twice on the same inputs, the derived CSVs shall be byte-identical.

## Design Notes

- Dataset version = the distribution `prov:used` by the run: `dcat:version` (publisher version, else the download date, `xsd:token`), `:downloadedOn`, `spdx:checksum`. The result points to the dataset with `prov:wasDerivedFrom`.
- Stable result IRIs (`result:<series>-<variable>-mean-<MMDD>`), so a later `:supportedBy` survives reruns. One run node per execution: `run:calendar-day-means-<UTC timestamp>`.
- Temperature results use observed values (column 4 for Uppsala, `raw` for Stockholm), as in the 2.1 example procedure. The derived CSVs carry every variant (Uppsala: observed and homogenised; Stockholm: raw, homo and adjust).
- Derived CSV columns: `calendar_day,n_<var>,mean_<var>…`, means to 2 decimals, 366 rows.
- The raw files are already in `data/raw/` (downloaded 2026-12-24; do not re-download). SHA-256: `uppsala_tm_1722_2025.zip` `42471851385d447f78d1709898b0c12787a0267ffd43ecca61d66d12f23fdc07`; `stockholm_daily_mean_temperature.csv` `d253198b1d05e8333f3e0f5fedef5b0bc7080ba057c33eb7c3879f2475fc9dbf`; `smhi-p5-97520-corrected-archive.csv` `8b84785b2f1fde9cc672eef98e1ace42a26ace74cf3c934f0a1fa0c793c2f606`. Download URLs are in data sheets A, B and D of `research/smhi-series/smhi-series.md`.

## Verification

**Commands:**
- `uv run pytest -q` -- expected: all pass.
- `uv run vaderlore-pipeline && uv run vaderlore-check` -- expected: OK, with datasets and derived results counted.
- `uv run vaderlore-pipeline && git status --porcelain data/derived` -- expected: no change on rerun.

## Implementation Notes

- Built by the implementation subagent in commits `acf5cb3` (code, dataset descriptions, raw files), `0389e07` (first pipeline run) and `3558cc3` (tests independent of the IRI base). It committed before review, against the build's instructions; review fixes are committed on top.
- `.gitattributes` keeps `data/raw/`, `data/derived/` and the pipeline fixtures byte for byte. The repo uses `core.autocrlf=true`, which would otherwise break the SHA-256 checks on a fresh clone.
- Choices where the plan was silent: Uppsala `dcat:version` is the file date 2026-01-09, Stockholm's is "2" and precipitation's is the download date. The CSV `calendar_day` column uses `--MM-DD`. `schema:codeRepository` comes from the `origin` remote and is left out when there is none.
- Derived CSV distributions carry `dct:issued` (the run date) instead of `:downloadedOn`, because they are generated, not downloaded.
- Results: Uppsala 2 Feb −4.02 °C (n 304), Stockholm 2 Feb raw −3.07 °C (n 271), Uppsala 27 Jul 2.27 mm (n 191).

- Review fixes in `9ff2c3c`; pipeline rerun on that commit in `55cff00` (149 tests pass, check OK, derived CSVs unchanged).

## Plan Change Log

## Review Triage Log

Pass 1 (quick lens): 8 findings. Verdicts: high 0, medium 2, low 4, false 1, maybe-false 0; plus one low rejected.

| # | Finding | Verdict | Route | Evidence / action |
|---|---|---|---|---|
| 1 | Derived datasets' `dcat:landingPage` is their own IRI; CSV `dcat:accessURL` under the base is not served | low | reject + note to 5.2 | Every IRI is under the placeholder base until OQ-09. Serving `data/derived/` and dataset pages is site work for the story that shows the data (5.2); recorded as a ticket note. |
| 2 | Stockholm `dct:license` lacks CC BY 4.0 for the SMHI 98230 values from 2013 | medium | patch | Data sheet B and the file's own comment say both licences apply; the derived table inherits the gap (INV-2, NFR-LIC-03). |
| 3 | `schema:codeRepository` copies the remote URL unsanitised | medium | patch | `script_state()` would write an `https://user:token@…` remote into a committed, published file. Fix: strip userinfo. |
| 4 | Pipeline's check passes an empty `unsupported`; `os.replace` failure leaves `.tmp` files | low | patch | Both are direct corrections: pass `loaded.unsupported`; delete the remaining temp files on failure. |
| 5 | An unparseable existing results file blocks the rerun | low | patch | `load()` parses `graph/results/` before `_graph_without()` skips it. Every run rewrites that file, so merge conflicts on it are plausible. Fix: read without the results directory. |
| 6 | Derived distributions have no `:downloadedOn` (matrix row FR-KG-11) | false | reject | They are generated, not downloaded; `dct:issued` records the date and the shape requires it. Recorded in Implementation Notes. |
| 7 | `shape:ResultRun` doesn't tie the used distribution to the result's dataset | low | reject | The committed data is correct, and `test_real_graph_has_full_provenance_on_every_observation` joins `?dataset dcat:distribution ?dist` with `?run prov:used ?dist`, so a pipeline regression fails the tests. A new check rule would add complexity for a case met rarely. |
| 8 | The "bad-row" test duplicates unparseable-date; column-count and missing-header paths untested | low | patch | Test-only: wrong column count, and a precipitation file with no data header. |
