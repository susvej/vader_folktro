---
title: 'Events, dates with precision and climate periods have a minimal model'
type: feature
ticket: '4'
created: '2026-12-24'
status: built
baseline_revision: 'eb8dc5c3b03f026911dd4feefb6c4cbc0a888723'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/research/history-seeds/seed-sheet.md
  - _bmad-output/initiative-vaderlore-och-historia/research/history-seeds/history-seeds.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-KG-04, FR-KG-10, FR-HIS-02, FR-HIS-06; INV-1, INV-2

**Problem:** The graph has sayings and verdicts but no events, dates with precision or climate periods, so the history strand (epic 6) has nowhere to go.

**Approach:** Add a minimal local `:WeatherRelatedEvent` with an EDTF date, a precision value, the calendar of the sources, evidence types and shared English topics; climate periods as nodes linked to events or sayings only through a context node with a cited source; seed the 1658 Belts event and the Little Ice Age; extend the check's tests.

## Boundaries & Constraints

**Always:** INV-1: an event names its sources, and a climate-period link names a cited source. INV-2: every source carries a licence. Topics are short English texts (@en), the same strings sayings use (2.2 decision). Events before 1722 never carry the evidence type instrumental (FR-HIS-06). Every text literal carries a language tag.

**Never:** No reused event ontology, OWL-Time or GeoNames/Wikidata places (P2, FR-KG-07/08). No event texts for the site (epic 6 story 2) and no pages (2.5). Do not change the saying or verdict models beyond widening `:attests` to events and letting sayings carry a climate context.

**Decisions (builder, 2026-12-24):**
- The 1658 seed event uses exact-day precision from the signed-off seed sheet (Little Belt crossing `1658-02-09` Gregorian, 30 Jan 1658 Julian), not the ticket's season; the season case is covered by a fixture.
- Topic sharing is tested with fixtures. The real 1658 event gets "sea ice"@en and "frost"@en with no matching saying yet; epic 3 or 6 supplies one.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-HIS-02 | Season date | An event dated winter 1658 (EDTF `1658-24`) with precision season | Check passes; date and precision returned | No error expected |
| FR-HIS-02 | Missing precision | An event with a date but no precision, or two precisions | Check fails, naming the event | Non-zero exit |
| FR-HIS-02 | Bad date | A date that is not valid EDTF, or whose form does not fit the precision | Check fails, naming the event | Non-zero exit |
| FR-HIS-06 | Evidence type | An event with no evidence type, or one outside the scheme | Check fails, naming the event | Non-zero exit |
| FR-HIS-06 | Pre-1722 instrumental | An event before 1722 with evidence type instrumental | Check fails, naming the event | Non-zero exit |
| FR-KG-04 | Shared topic | An event and a saying both with topic "frost"@en | Each reachable from the other through the topic | No error expected |
| FR-KG-10 | Unsourced climate link | A Little Ice Age context on an event or saying with no cited source | Check fails, naming the event or saying | Non-zero exit |

</frozen-after-approval>

## Code Map

- `graph/ontology/vaderlore.ttl` -- add classes and properties; widen `:attests` comment and the attestation shape to accept `:WeatherRelatedEvent` (FR-HIS-05 attestations come in epic 6).
- `graph/schemes/` -- new `events.ttl` (precision, evidence types, calendars). Pattern: `graph/schemes/verdicts.ttl` from 2.3.
- `graph/shapes/shapes.ttl` -- new event, climate-period and climate-context shapes; widen `:attests` from `sh:class :Saying` to saying or event.
- `src/vaderlore/check.py` -- add a scripted rule for EDTF validity and date/precision fit, and the pre-1722 instrumental rule if SHACL cannot express it cleanly; add events to `counts()`. Reuse the `Problem` pattern.
- `src/vaderlore/graph.py` -- add `sharing_topic(graph, node)` returning the sayings and events that share a topic with a node.
- `graph/events/`, `graph/climate/`, `graph/sources/` -- seed data. Sources and tiers come from `research/history-seeds/seed-sheet.md` row 1 (signed off).
- `tests/` -- fixture per matrix row; follow the `run()`/`failing_nodes()`/`iri()` pattern; the `valid` fixture gains an event.

## Tasks & Acceptance

**Execution:**
- [x] `graph/ontology/vaderlore.ttl` -- `:WeatherRelatedEvent` (prov:Entity) with `rdfs:label`, `:hasDate` (EDTF literal), `:hasDatePrecision`, `:hasCalendar`, `:sourceDate` (@sv, the date as the sources give it), `:hasEvidenceType` (1..n), `:hasTopic`, `dct:source` (1..n `:Source`); `:ClimatePeriod`; `:hasClimateContext` → `:ClimateContext` with `:climatePeriod`, `:citedSource`, `:uncertainty` (@sv) -- FR-HIS-02/06, FR-KG-10
- [x] `graph/schemes/events.ttl` -- SKOS: precision (day, month, season, year), evidence types (instrumental, documentary or chronicle, proxy or reconstruction), calendars (Julian, Gregorian, Swedish 1700–12) -- FR-HIS-02/06
- [x] `graph/shapes/shapes.ttl` -- event shape, climate-context shape (period and cited source required), climate-period shape -- matrix rows
- [x] `src/vaderlore/check.py`, `src/vaderlore/graph.py` -- EDTF/precision rule, pre-1722 instrumental rule, counts, `sharing_topic` -- matrix rows
- [x] `graph/climate/little-ice-age.ttl`, `graph/events/1658-crossing-of-the-belts.ttl`, `graph/sources/*.ttl` -- the Little Ice Age period; the 1658 event with its sources from the seed sheet and a Little Ice Age context cited to Bengtsson 2017 with its uncertainty -- verify case
- [x] `tests/test_check.py`, `tests/fixtures/` -- one test per matrix row plus the verify case -- matrix coverage
- [x] `README.md` -- "Adding an event" section -- usability

**Acceptance Criteria:**
- Verify case: WHEN the real graph is queried, the 1658 Belts event shall return its date, precision, calendar and evidence types, and `uv run vaderlore-check` shall pass.

## Design Notes

- Dates: `:hasDate` is EDTF in the proleptic Gregorian calendar, so daily matching works on today's date; `:hasCalendar` records the calendar the sources use and `:sourceDate` the date as they give it ("30 januari 1658 (g.s.)"@sv). Example: Little Belt crossing `1658-02-09`, calendar Julian, precision day.
- EDTF season codes: 21 spring, 22 summer, 23 autumn, 24 winter (`1658-24`). Precision must fit the form: day `YYYY-MM-DD`, month `YYYY-MM`, season `YYYY-2[1-4]`, year `YYYY`. EDTF literals use a datatype IRI (not a plain string), added to the language-tag allowlist.
- A climate context is a node, not a direct link, so the source and the uncertainty sit on the link itself (FR-HIS-03).
- Sources without an open licence use a rightsstatements.org IRI, as in 2.3.

## Verification

**Commands:**
- `uv run pytest -q` -- expected: all tests pass
- `uv run vaderlore-check` -- expected: exit 0, OK line counting events

## Review Triage Log

| # | Finding | Verdict | Route | Evidence |
|---|---------|---------|-------|----------|
| 1 | Direct `:climatePeriod` link on an event/saying passes with no context or source | medium | patch | No shape targets subjects of `:climatePeriod`; violates FR-KG-10 "only through a context node". |
| 2 | EDTF form regex accepts a trailing newline | low | patch | `re.match` with `$` matches before a final `\n`; direct correction (`fullmatch`). |
| 3 | `:hasCalendar` required though seed sheet has unstated calendars | medium | patch | Seed sheet: Öland 1676 "calendar not stated", Uppsala 1722 "unresolved"; required field forces unsupported claims (INV-1). Made optional. |
| 4 | No convention for the year of a winter spanning two years | low | patch | Fixture `1658-24` = "vintern 1657–58", matrix "winter 1658"; only consistent reading is the year of January; documented. |
| 5 | Climate-context test passes on the static message, not the folded detail | low | patch | Static `sh:message` contains ":citedSource" regardless of cause; assert on folded detail. |
| 6 | `sh:detail` folding changes message format for 2.3 failures | false | reject | Focus nodes unchanged, messages only gain detail; no named harm, all 2.3 tests pass. |
| 7 | Source tiers only in header comments, not queryable | low | defer | `:hasTier` is verdict-only (2.3); plan defers FR-HIS-05 event attestations to epic 6, where tiers attach. |
| 8 | "1 events" plural in OK line | low | reject | Same pre-existing pattern as other counts; cosmetic. |
