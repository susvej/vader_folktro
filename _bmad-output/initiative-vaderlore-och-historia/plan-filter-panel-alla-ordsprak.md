---
title: 'Filter panel on Alla ordspråk'
type: feature
ticket: ''
created: '2026-12-27'
status: built
baseline_revision: '38fde2408ab75354d5c1983bfeca54559b289536'
route: full
route_source: auto
risk: low
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** "Alla ordspråk" lists 12,511 sayings in one long list, so a reader cannot find the sayings for a subject, a date or a source.

**Approach:** A filter panel on `alla/index.html`, run by a second own script, hides the list lines that do not match. Live on the site before 2027-01-01. Success: on the live page, choosing a topic and a month shows only matching sayings with a count.

Filters: topic (one or more), month, calendar day, saints' day, source, language, free-text search.

**Decided (owner, 2026-12-27):**
- Free-text search matches the wording and its Swedish translation. No verdict, citation-year, page-image or observable filter.
- Month and calendar day come from the graph's calendar days only; month-only precision from the import data is left out.
- The saints' day filter lists every day name except weekdays (saints, holidays, movable feasts), labelled "Helgdag eller namnsdag".

## Boundaries & Constraints

**Always:** The full list shows without scripts, and the panel does not show without them. No third-party resources, inline script, inline style or `<form>`; the script stores and sends nothing (NFR-PRIV-01). Byte-identical builds (NFR-DUR-01). Swedish text. Chosen topics match any of them (a saying has one topic in practice); different filters must all match.

**Never:** No filtering of the events list. No verdict or content changes. No search server, fetch or JSON index (the CSP blocks it). No province filter (not in the graph).

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| F1 | No choice | page loads | all sayings shown, count 12,511 | No error expected |
| F2 | Two topics + month | Regn, Vind, februari | sayings with either topic and a February date | No error expected |
| F3 | No match | impossible combination | no lines, "Inga ordspråk matchar." | No error expected |
| F4 | Clear | "Rensa" pressed | all sayings shown, choices reset | No error expected |
| F5 | Back navigation | return from a saying page | list matches the chosen controls | No error expected |
| F6 | No scripts | scripts off | full list, no panel | No error expected |
| F7 | Free text | "regn", any capitals | sayings whose wording or Swedish translation holds it | No error expected |

</frozen-after-approval>

## Code Map

- `src/vaderlore/site.py` -- `all_page()` (~l. 957) builds the list; `page()` layout; `pages()` writes `today.js`, add `filter.js` the same way (`SCRIPT_FILE`, l. 51; CSP already `script-src 'self'`); `MONTHS`, `language_name`, `_swedish`; `about_page()` says only the start page has a script; module docstring too.
- Graph data per saying: `v.hasTopic` (16 English tokens, needs Swedish labels; `red sky at evening/morning` 2 each), `v.calendarDay` (`--MM-DD`, 3,238 sayings), `v.dayName` (262 values incl. weekdays and movable feasts), `v.hasPrimarySource` plus attestation `v.hasSource` (41 sources), `hasText` language (25), `v.observable`, attestation `v.attestedDate`, `v.hasScan`, `verdicts_of()` (250 sayings).
- `src/vaderlore/today.js`, `src/vaderlore/site.css` (`[hidden]` rule exists).
- `tools/audit/scan.py` `check_tags()` -- allows only `today.js` on `index.html`.
- `tests/test_site.py:243` -- same allowance; `tests/test_start_page.py:183` -- Node runner pattern for testing a script against a fake DOM.
- `README.md` ~l. 215-230 -- site files.

## Tasks & Acceptance

**Execution:**
- [x] `src/vaderlore/site.py` -- render the panel (hidden, above the list), filter values as short `data-` attributes on each saying line, option lists with counts from the graph, ship `filter.js`; update om-sajten text and docstring
- [x] `src/vaderlore/filter.js` -- show the panel, apply filters, live count, clear button, reapply on `pageshow`
- [x] `src/vaderlore/site.css` -- panel layout, phone and desktop
- [x] `tools/audit/scan.py`, `tests/test_site.py` -- allow `filter.js` on `alla/index.html` only
- [x] `tests/test_filter.py` -- page attributes against the small graph; F1-F4 and F7 with Node
- [x] `README.md` -- describe the panel

**Acceptance Criteria:**
- WHEN the site is built, the system shall list every saying on `alla/index.html`, none hidden in the HTML
- WHEN a filter changes, the system shall show the number of matching sayings, announced to screen readers
- WHEN the audit scan runs on the built site, the system shall report no new finding
- WHEN the page is used on a phone-width screen, the system shall show every control without sideways scrolling

## Implementation Notes

- Implemented directly, without a subagent. Page `alla/index.html`: 4.1 MB (was 2.6 MB).
- `data-` keys: `t` topics, `d` MMDD, `n` day names, `k` sources (`s` is too close to the sayings), `l` languages, `x` other wordings and translation.
- 2026-12-27: 490 tests pass, check OK, audit scan 0 findings. Headless Edge: filtering under 70 ms, clear about 250 ms, choices survive going back, no sideways scroll at 360 px.

## Plan Change Log

## Review Triage Log

Pass 1 (quick, 2026-12-27): 0 high, 0 medium, 3 low, 0 false.

- low, patch: a graph with no sayings kept the panel and heading. Confirmed in `filtered_sayings()`; now returns nothing for both.
- low, patch: the weekday test could not fail (no weekday in the small graph). Replaced by a test that sets "Fredag" on a saying.
- low, patch: language counts were keyed by name, shared by `no` and `nb`. Now paired with the code; no `nb` in the graph today.

## Design Notes

Data attributes on the existing lines keep one copy of the list and need no fetch. Page is 2.6 MB now; expect about 2 MB more uncompressed, mostly the translations for search. Filtering 12,511 lines in the browser is one pass per change.

All steps are scripts and code; no bulk model work, so no Gemini or Ollama part.

## Verification

**Commands:**
- `uv run pytest -q` -- all pass
- `uv run vaderlore-check` -- OK
- `uv run vaderlore-site --out site` then `uv run python tools/audit/scan.py site` -- no new finding

**Manual checks:**
- Open the built `/alla` in a browser, wide and phone width: filters, count, clear, back navigation
