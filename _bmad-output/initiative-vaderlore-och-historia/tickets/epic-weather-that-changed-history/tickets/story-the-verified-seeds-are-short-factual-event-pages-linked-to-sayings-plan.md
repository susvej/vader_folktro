---
title: 'The verified seeds are short factual event pages linked to sayings'
type: feature
ticket: '2'
created: '2026-12-24'
status: built
baseline_revision: '8f7f5a70804486ed2816eb263d82cde3e4e641cf'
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

**Traces:** FR-HIS-01, FR-HIS-02, FR-HIS-03, FR-HIS-04, FR-HIS-05, FR-HIS-06, FR-HIS-08, FR-KG-10, NFR-UX-01, NFR-RIG-01; INV-1, INV-2, INV-3, INV-4

**Problem:** Only one seed (1658) is in the graph, with no text, so Kerstin cannot yet read any sourced story of weather shaping history.

**Approach:** Write every confirmed or revised seed from the signed-off seed sheet as a `:WeatherRelatedEvent` with a short factual Swedish text, its date and precision, evidence types, sources with licences and, where sourced, a climate context; extend the 2.4 date rule to ranges and decades; render the text on the event pages from 2.5.

## Boundaries & Constraints

**Always:** INV-1: every claim in an event text rests on a source the event names (`dct:source`), and the text follows the seed sheet's revised framing. INV-2: every source carries a licence. INV-3: texts are our own words; nothing copied from any source (short attributed figures are fine). INV-4: texts in Swedish. Where sources disagree (dates, tolls), the text says so (NFR-RIG-01). Nothing before 1722 is instrumental. A climate context appears in a text only when the event carries it with a cited source (FR-HIS-03).

**Never:** No invented scenes, dialogue or first-person narration (FR-HIS-01). No deferred, reserve or dropped seeds. No images. No attestations unless the seed sheet clears a first-hand text for reuse (none is cleared, so none in this story). No change to the saying or verdict models.

**Decisions (builder, 2026-12-24):**
- Event texts: `:hasText` widened to events, Swedish (@sv), one per event, about 100 words (test fails above 110).
- Dates: the 2.4 rule is extended with EDTF intervals `YYYY/YYYY` (precision `years`, start before end) and decades `YYYX` (precision `decade`); pages show "1867–1869" and "1750-talet". The pre-1722 instrumental rule uses the start year.
- Seeds: all 17 confirmed or revised rows (1658 Belts, Armfeldt 1718–19, famine 1867–69, D-Day 1944, Kvarken 1809, Great Frost 1708–09, Lützen 1632, Finland 1601, famine 1695–97, Jostedalsbreen c. 1750, Backafloden 1872, Gudrun 2005, Gävle 1998, Laki 1783 / Iceland 1784–85, Swedish famine 1771–73, Andrée 1897, Uppsala series 1722). Jostedalsbreen only if source [46] can be read first; otherwise left out and noted.
- The 1658 event keeps exact-day precision (2.4 decision), not the story's season.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-HIS-08 | Seeds written | Real graph | One event per seed in the decision list, each passing the check | No error expected |
| FR-HIS-02 | Range and decade | `1867/1869` years; `175X` decade | Check passes; page shows "1867–1869", "1750-talet" | No error expected |
| FR-HIS-02 | Bad range | `1869/1867`, `1867/1869` with precision year, `17X5` | Check fails naming the event | Non-zero exit |
| FR-HIS-03 | Unsourced climate link | Event with a Little Ice Age context and no cited source | Check fails naming the event | Non-zero exit |
| FR-HIS-04 | Topic link | Any event | Page links sayings sharing a topic, or states that none exists yet | No error expected |
| NFR-UX-01 | Bite-sized | Every real event text | At most 110 words | Test fails naming the event |
| INV-4 | Swedish text | Event `:hasText` without @sv, or two | Check fails naming the event | Non-zero exit |

</frozen-after-approval>

## Code Map

- `graph/ontology/vaderlore.ttl` -- widen `:hasText` domain (line ~68) to saying or event; add precision concepts in `graph/schemes/events.ttl` (`years`, `decade`).
- `graph/shapes/shapes.ttl` -- `WeatherRelatedEventShape`: `:hasText` max 1, @sv; add the two precisions to the `sh:in` list.
- `src/vaderlore/check.py` -- `_EDTF_FORMS`, `edtf_form`, `event_year`: add interval and decade forms; keep `fullmatch`.
- `src/vaderlore/site.py` -- `event_date()` (ranges, decades), `event_page()` (render `:hasText` first, and a Swedish "no saying shares a topic yet" line when `sharing_topic` is empty).
- `graph/events/`, `graph/sources/`, `graph/agents/`, `graph/climate/` -- one file per event; reuse existing sources (Neumann, Bengtsson, videnskab.dk, lex.dk, Wikipedia); new sources from the history-seeds source appendix by `[n]`, with tier and reason in the file header comment (deferred-work: tiers as data later). New climate period only where a context is sourced: Late Maunder Minimum (Great Frost, [32]/[33]).
- `tests/` -- extend `test_check.py` (date forms, text shape) and `test_site.py` (range/decade dates, text shown, absence line); add a real-graph test for seed count, word limit and evidence types.

## Tasks & Acceptance

**Execution:**
- [x] Model -- ontology, scheme, shapes, check: `:hasText` on events, `years` and `decade` precisions with tests -- FR-HIS-02, INV-4
- [x] Site -- `event_date`, `event_page` text and absence line, with tests -- FR-HIS-04
- [x] Tracer -- 1658 Belts text (corrected island route; Dahlbergh's role as his own claim), shown on its page -- verify case
- [x] Remaining 16 events (Nigardsbreen added 2026-12-24 from [46], dated 1743/1748, precision years) with sources and licences, each text checked against its seed-sheet row and the report section -- FR-HIS-01/03/06/08, NFR-RIG-01
- [x] Real-graph tests: seed count, word limit, every event has evidence type and source -- NFR-UX-01
- [x] `README.md` -- event text and the new date forms in "Adding an event"

**Acceptance Criteria:**
- Verify case: WHEN the 1658 Belts page is opened, it shall show a factual Swedish text under 100 words, its date and precision, evidence types, sources with licences, and either a linked saying sharing a topic or the line saying none exists yet.

## Design Notes

- Text style: history-book, third person, past tense; figures attributed ("enligt SMHI"); disputed values given as both ("11 eller 12 januari 1719"). Each text ends with no moral or drama.
- Topics: short English strings, reusing saying topics where they fit ("frost", "sea ice", "storm", "fog", "snow", "drought", "harvest failure"); only the red-sky sayings exist, so most pages show the absence line until epic 3 adds sayings.

## Verification

**Commands:**
- `uv run pytest -q` -- expected: all pass
- `uv run vaderlore-check` -- expected: exit 0, 16 or 17 events
- `uv run vaderlore-site --out site` -- expected: exit 0

## Review Triage Log

Note: the build landed on `main` (`cad5298`) and deployed before review, because another session switched the checkout to `main` and moved hosting to GitHub Pages (`31c0bc3`, which also swept in part of the 6.2 code).

| # | Finding | Verdict | Route | Evidence |
|---|---------|---------|-------|----------|
| 1 | Four overdue re-checks ([32], [37]/[38], [25], [23]) not done before use | medium | patch | history-seeds.md staleness table requires them before story 2; no record in the event files. |
| 2 | Uppsala text claims no instrumental measurements before 1722 | medium | patch | Sources support no instrumental *series*; reworded. |
| 3 | D-Day text has a sentence with no object | medium | patch | Garbled Swedish on a live page. |
| 4 | Armfeldt lacks `:hasCalendar` though seed sheet says Gregorian | low | patch | Seed sheet: 11 Jan G [8] / 12 Jan G [9]. |
| 5 | Jostedalsbreen omission noted only in a test comment | low | patch | Plan says "left out and noted"; deferred-work entry added. |
| 6 | Diff includes the GitHub Pages migration (`31c0bc3`) with loose ends | — | reject | Another session's work, not this change; loose ends (private-mirror tick, amendment sign-off) reported to the builder. |
| 7 | `title_plain` would use an event's text as title | low | patch | No current event hits it; direct correction. |
| 8 | FR-HIS-03 text guard matches only two spellings | low | patch | Regex widened; direct correction. |
| 9 | "has the form of a years" | low | patch | Direct wording fix. |
