---
title: 'Swedish sayings are in the graph with attestations, day names, observable flag and class'
type: feature
ticket: '1'
created: '2026-12-25'
status: built
baseline_revision: '8639b0121638e86ef15b046e52338ae1d381eda0'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick, quick]
review_loop_iteration: 1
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
- [x] `graph/ontology/vaderlore.ttl` -- add the observable, day-name and review-marker terms and widen `:calendarDay` -- needed for FR-CNT-06 and FR-CNT-07
- [x] `graph/shapes/shapes.ttl` -- require observable; require a day name where a date is present -- build-check enforcement
- [x] `src/vaderlore/daynames.py` -- table of modern date → old Swedish day name (märkesdagar), plus feast-name aliases from the rows -- FR-CNT-07
- [x] `src/vaderlore/import_sayings.py` -- importer that writes `graph/sources/` and `graph/sayings/sv/`, plus an import report -- the main work
- [x] `graph/sayings/sv/*.ttl`, `graph/sources/*.ttl` -- generated output, committed
- [x] `src/vaderlore/site.py` -- show the day name, date and observable flag on saying pages
- [x] `tests/test_import.py`, `tests/test_check.py`, `tests/test_site.py` -- matrix cases above
- [x] `pyproject.toml` -- add the `vaderlore-import` script entry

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

## Plan Change Log

- 2026-12-25, owner: an attestation whose source record has no licence (some ISOF Folke records) is imported without a licence. Its citation (source, record, locator) is enough; the project is non-commercial. This relaxes INV-2 for those attestations only: source nodes still carry a licence, and attestations whose record has one still carry it. The attestation shape treats the licence as optional rather than required, and the import report counts the attestations without one.
- 2026-12-25, owner: a saying is never left out for lack of a year. An attestation with no year of its own, from a source with no publication year to fall back on (6 ISOF Folke records reprinted from printed collections), is imported without `:attestedDate` and listed in the import report. The attestation shape treats `:attestedDate` as optional (at most one), relaxing the story 2.2 rule; the "each with source, locator and year" check on the Sjusovare group still holds, since its rows all have a year or a book year to fall back on.
- 2026-12-25, owner, after review pass 1 (triage rows 1–4, intent gap on day names): (a) `src/vaderlore/daynames.py` holds the old Swedish almanac name for **every** fixed date that occurs in the Swedish rows (all 122), taken from a cited source on the historical Swedish almanac (saints' and name days, plus the märkesdagar), with the source named in the module. The table always wins over the rows' feast strings; the date-as-name placeholder and the unvetted feast fallback are removed, so the FR-CNT-07 build rule stays strict. (b) A saying whose majority precision is `movable` gets `:dayName` set to its feast, normalised through a table of movable feasts (Påsk, Pingst, Advent, Fastlagen, Långfredag, …), with no `:calendarDay`; an unrecognised feast falls back to the majority feast string and is listed in the import report. The page shows "Dag: <feast>". KEEP: everything else from implementation pass 1 (importer structure, determinism, licences per the earlier change-log entries, year optional, site rows, related-sayings cap, tests). Known-bad state avoided: graph holding dates or periods as day names.
- 2026-12-25, after review pass 2: refines (b). A weekday (Måndag … Söndag) is a recognised movable day name; a movable saying tied only to a weekday is classed as undated (observation or not-testable), since a weekday is not a feast. A feast the table does not recognise, or a string naming several feasts, gets **no** `:dayName` (none is required without a `:calendarDay`) and is listed in the import report, so periods, lists and OCR strings stay out of the graph. A movable-precision saying whose rows carry a fixed month and day (e.g. Christmas falling on a weekday, 25 Dec) is treated as fixed-day: `:calendarDay` plus the table name. The table holds the name in force just before 1901, not every name the date ever carried. Also recorded: `:observable true` was added to the two Matt. 16 sayings, the golden examples, because the new required flag would otherwise fail them; nothing else in them changed.

## Review Triage Log

Review pass 1 (lens: quick), 2026-12-25.

| # | Location | Finding | Verdict | Route | Evidence |
|---|---|---|---|---|---|
| 1 | src/vaderlore/daynames.py `day_name`; import_sayings.py `saying_turtle` | A date with no known name gets its Swedish date as `:dayName`, so 21 sayings pass the FR-CNT-07 rule with a placeholder | medium | intent_gap (group A) | Confirmed: 19 dates, 21 sayings (e.g. --03-22 "22 mars"); site hides them. Intent requires a day name but does not say what to do when none is known. |
| 2 | daynames.py `feast_alias` | Source feast strings become day names unvetted: periods (Flickveckan, Järnnätterna, Rötmånad), misplaced feasts ("Jul" on --05-10, "Dymmelveckan" on --10-24, "Fyrtio martyrer" on --04-18), OCR spellings | medium | intent_gap (group A) | Confirmed: 66 sayings named this way; most are real saints' days, about a dozen are wrong or not one day's name. |
| 3 | daynames.py comment above `_NOT_A_NAME` | Comment says glossed feasts like "Jul (day 9)" are unusable; code strips the gloss and accepts "Jul" | low | intent_gap (group A) | Confirmed; same root cause as 1–2 (fallback naming policy). |
| 4 | import_sayings.py movable-feast sayings | 203 movable-feast sayings record no feast name, so pages show no day | maybe-false | intent_gap (group A) | Intent says pages show "the day name, the date"; matrix covers only fixed days. Needs the owner's reading. |
| 5 | import_sayings.py `lit(s.day_name or "")` | Could write an empty `:dayName ""@sv` that satisfies the shape | low | patch | `day_name` never returns None today; trivial fix: fail instead of writing "". |
| 6 | import_sayings.py `folke_licences`, `scan_url` | Output depends on untracked `corpus/`; a missing Folke licence file silently drops every Folke licence | medium | patch | Confirmed: returns `{}` with no warning. Fix: fail when Folke rows are imported and the licence file is missing. |
| 7 | import_sayings.py `write` | Overwrite guard covers sources but not `graph/sayings/sv/` files | low | patch | Confirmed; direct fix: the same `_is_generated` check. |
| 8 | import_sayings.py `saying_id` | Saying and attestation IRIs follow the majority wording, so adding rows to a group (stories 3.2, 3.4) can rename them | medium | patch | Confirmed: `sid` slugs the majority `text_norm`. Fix: slug the lowest-row-id text, which new rows do not displace. |
| 9 | import_sayings.py saying licence; graph/sources/isof-*.ttl | rightsstatements.org CNE used as `dct:license` | low | reject | Owner decided citations suffice for licence-less records; CNE states that honestly, and replacing it needs a shape change. |
| 10 | tests/test_check.py | No test that an attestation licence, when present, must be an IRI | low | patch | Confirmed; direct fix: one test. |
| 11 | tests/test_site.py:197 | Inline-handler regex narrowed to inside tags | false | reject | Saying text is escaped by `e()`; handlers only act inside tags, which the regex still covers. |
| 12 | import_sayings.py `scan_url` | Page number used as image index for line-numbered sources (Rhodin) | low | patch | No such images exist today; direct fix: look up scans only for `unit == "bild"` sources. |

Review pass 2 (lens: quick), 2026-12-25.

| # | Location | Finding | Verdict | Route | Evidence |
|---|---|---|---|---|---|
| 13 | import_sayings.py movable branch | Movable-precision rows with a fixed month/day (Jul (weekday) 12-25, S. Mårtens Dagh 11-11) lose the date and the table name | medium | patch | Confirmed: branch never reads month/day; 53 such rows. |
| 14 | import_sayings.py unrecognised-feast fallback | Weekdays, lists, periods and OCR strings written as `:dayName` | medium | patch | Confirmed: 55 sayings; contradicts the change log's known-bad state. Plan (b) refined in the change log. |
| 15 | daynames.py `MOVABLE_FEASTS` | Multi-feast strings truncated to the first feast | low | patch | Confirmed ("långfredagen; pingst" → Långfredagen); direct fix: treat as unrecognised. Period names (Advent, Fastan) kept: the owner chose feast names such as Advent. |
| 16 | site.py `calendar_day`; tests/test_site.py | Date-as-name placeholder still filtered and tested | low | patch | Confirmed; direct deletion. |
| 17 | importer, day branch | Rows whose feast contradicts their date (Jul on --05-10, Dymmelveckan on --10-24) get the table name, conflict unreported | medium | defer | Extraction errors in spike 6 rows, not caused by this change; listed in deferred work for a review pass. |
| 18 | daynames.py `DAY_NAMES` | Some entries join names that succeeded each other before 1901 ("Philippus och Iacobus och Filippus", "Petri och Pauli dag och Petrus", "Maria Magdalena och Magdalena") | medium | patch | Confirmed against the downloaded articles: the "Före 1901" line lists every earlier name. Vårfrudag on --08-15 and Tjugondedag jul on --01-13 are correct per the source. |
| 19 | import_sayings.py `classify` | Weekday-only sayings classed historical-data | medium | patch | Confirmed; intent names movable feasts, not weekdays. |
| 20 | import_sayings.py `folke_licences`, `scan_url`; tests | Importer and tests need the untracked `corpus/` | medium | defer | Real, but `corpus/` belongs to another session; pass 1 made a missing file fail loudly. Settles when `corpus/` is committed. |
| 21 | import_sayings.py `write` stale removal in `graph/sources/` | A future importer reusing the header could have its sources deleted | low | defer | Hypothetical until story 3.2; noted in deferred work. |
| 22 | graph/sayings/*matt-16.ttl | Golden file edited without a plan record | low | reject | Edit is required by the new shape; now recorded in the change log. |
| 23 | graph/ontology/vaderlore.ttl | `:dayName` comment says it is always shown next to a date; header comment not updated | low | patch | Confirmed; direct comment fix. |
| 24 | shapes.ttl | `:extractedBy` not enforced; 2,644 vs 2,645 | false | reject | Hand-written sayings rightly lack the marker; the one missing saying is the Aasen row the matrix skips. |
| 25 | import_sayings.py `report` | Rules section omits the movable rules | low | patch | Direct text fix alongside 13–15. |
