---
title: 'Swedish sayings are in the graph with attestations, day names, observable flag and class'
type: feature
ticket: '1'
created: '2026-12-25'
status: ready-for-dev
baseline_revision: '8639b0121638e86ef15b046e52338ae1d381eda0'
route: full
route_source: auto
risk: medium
review: ''
review_source: ''
lenses_ran: []
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/research/content-volume/brief.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-CNT-01, FR-CNT-02, FR-CNT-05, FR-CNT-06, FR-CNT-07, FR-TST-06, NFR-LIC-04, NFR-LANG-02, NFR-UX-01; INV-1, INV-2, INV-3

**Problem:** The graph holds one Swedish saying (Matt. 16). Spike 6 extracted 3,584 Swedish weather-saying attestations (2,645 unique) into `sayings.jsonl`, but none of them are in the graph, and the model has no term for the observable flag or the old day name.

**Approach:** Add the missing terms to the model, then write a re-runnable importer. It turns the spike 6 rows into Turtle (one file per unique saying, with its attestations, plus one source file per source) and passes the build check. Saying pages then show the day name, the date, the observable flag and the class.

**Decisions (owner, 2026-12-25):**
- Scope: import all 2,645 unique Swedish sayings with their attestations. Each saying carries a marker that it is machine-extracted and not yet reviewed by a person (A-08), so review can happen over time.
- Clearance: sources vetted in spike 1.2 or in the Swedish sources sweep count as cleared (NFR-LIC-04). Each attestation carries its source's licence: old books Public Domain Mark, Folke CC BY per record, Korp CC BY 4.0.
- Testability class by rule: a dated weather prediction (day, movable feast, month or season) → historical-data; an undated observable sign → observation; everything else → not-testable. Changeable per saying later.
- Model: add the new terms (observable flag, old day name, review marker) and widen `:calendarDay` to sayings. Additions only; no existing term changes.
- Swedish explanation (NFR-UX-01): none written in this story. The about-100-word limit is checked by the build once explanation text exists.

## Boundaries & Constraints

**Always:** INV-1 (every saying traces to an attestation with a source), INV-2 (every source and attestation carries a licence), INV-3. Original wording is kept verbatim, tagged @sv. No truth filter (FR-CNT-02). The importer is deterministic: the same input gives the same files and IDs.

**Never:** No variant links (story 3.2). No non-Swedish sayings (3.2). No mining of new pools (3.4). No verdicts (epic 5). Existing terms in `vaderlore.ttl` are not changed or removed; new terms are added only. No hand edits to generated files; changes go through the importer.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-CNT-07 | Sjusovaredagen saying | row with month 7, day 27 | saying has day name "Sjusovaredagen"@sv and date --07-27; page shows "Sjusovaredagen, 27 juli" | No error expected |
| FR-CNT-05 | Unique saying with 81 attestations | Sjusovare group | one :Saying, 81 :Attestation nodes, each with source, locator and year | No error expected |
| FR-CNT-05 | Attestation with a page image | corpus page with image_url | :hasScan set | omitted when none |
| FR-TST-06 | Saying without a class | fixture | build check fails, naming the saying | non-zero exit |
| FR-CNT-06 | Saying without the observable flag | fixture | build check fails | non-zero exit |
| FR-CNT-07 | Day-dated saying without a day name | fixture | build check fails | non-zero exit |
| NFR-LIC-04 | Row from a source not on the cleared list | e.g. one stray Swainson row tagged sv | skipped | listed in the import report |

</frozen-after-approval>

## Code Map

- `graph/ontology/vaderlore.ttl` -- add the observable and day-name properties; widen `:calendarDay` (now only on derived results, line 252) so a saying can carry its modern date. Saying properties sit at lines 58–136, attestation properties at 175–238.
- `graph/shapes/shapes.ttl` -- saying shape at line 49: add observable (exactly 1) and the day-name-with-date rule. Class is already exactly 1 (line 87). The attestation shape (line 152) needs locator, year, original text and licence.
- `graph/schemes/verdicts.ttl:133` -- the four testability classes: historical-data, observation, prior-work, not-testable.
- `graph/sayings/himmelen-ar-rod-matt-16.ttl` -- golden example of a saying with its attestation. Keep the file as it is.
- `graph/sources/bibeln-1917.ttl` -- golden example of a source node.
- `src/vaderlore/graph.py:70` -- `load` reads every `graph/**/*.ttl`, so new folders need no loader change.
- `src/vaderlore/check.py:261` -- `check_graph`; extend it with any rule SHACL cannot express.
- `src/vaderlore/site.py:220` -- saying pages; add the day name, date and observable rows.
- `tests/test_check.py`, `tests/test_site.py`, `tests/fixtures/` -- extend these.
- `_bmad-output/.../research/content-volume/sayings.jsonl` -- read-only input: filter `lang == "sv"`, not excluded, not an event, with `unique_id` grouping. Figurative rows (109) are left out.
- `corpus/<id>/pages/gemini/NNNN.json` -- `image_url` for `:hasScan`. Read only.

## Tasks & Acceptance

**Execution:**
- [ ] `graph/ontology/vaderlore.ttl` -- add the observable, day-name and review-marker terms and widen `:calendarDay` -- needed for FR-CNT-06 and FR-CNT-07
- [ ] `graph/shapes/shapes.ttl` -- require observable; require a day name where a date is present -- build-check enforcement
- [ ] `src/vaderlore/daynames.py` -- table of modern date → old Swedish day name (märkesdagar), plus feast-name aliases from the rows -- FR-CNT-07
- [ ] `src/vaderlore/import_sayings.py` -- importer that writes `graph/sources/` and `graph/sayings/sv/`, plus an import report -- the main work
- [ ] `graph/sayings/sv/*.ttl`, `graph/sources/*.ttl` -- generated output, committed
- [ ] `src/vaderlore/site.py` -- show the day name, date and observable flag on saying pages
- [ ] `tests/test_import.py`, `tests/test_check.py`, `tests/test_site.py` -- matrix cases above
- [ ] `pyproject.toml` -- add the `vaderlore-import` script entry

**Acceptance Criteria:**
- FR-CNT-01: the system shall tag every imported saying text and original text @sv.
- FR-CNT-05: WHEN the build check runs, every saying shall have at least one attestation with a locator.
- FR-CNT-07: WHEN the Kyndelsmäss saying page is opened, it shall show "Kyndelsmäss", 2 februari, an attestation with source and edition, the observable flag and the class.

## Design Notes

- One file per unique saying keeps diffs readable and matches `graph/sayings/`. IDs are a slug of the main text plus a short hash of `unique_id`, so they stay stable across re-runs.
- `:hasText` is the wording of the most-attested variant. Every attestation keeps its own verbatim `:originalText`.
- `:hasTopic` is the spike 6 theme as an @en literal, the same form the Matt. 16 saying uses.

## Verification

**Commands:**
- `uv run vaderlore-import` -- expected: writes the files and a report with counts per source
- `uv run vaderlore-check` -- expected: 0 problems
- `uv run pytest` -- expected: all tests pass
- `uv run vaderlore-site` -- expected: builds; open `saying/<sjusovare-id>/index.html` and the Kyndelsmäss page

**Manual checks:**
- The Kyndelsmäss and Sjusovaredagen pages show the day name, date, attestations, observable flag and class.
