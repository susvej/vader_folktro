---
title: 'Events have their own page, with filters and a timeline'
type: feature
ticket: '3'
created: '2026-12-29'
status: built
baseline_revision: '4609e3cd388bd6b9648a5bf32d0a0c58fc9fb362'
route: 'full'
route_source: 'auto'
risk: 'low'
review: 'quick'
review_source: 'pinned'
lenses_ran: ['quick']
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The 17 events sit below thousands of sayings on "Alla ordspråk", cannot be filtered, and show no order in time.

**Approach:** "Alla ordspråk" lists sayings only. A new page "Väderhistoria" at `/historia`, linked in the menu, shows the events as one vertical timeline, oldest first, with filters for free text, month and year. The list itself is the timeline.

## Boundaries & Constraints

**Always:** Static pages; the list is complete without scripts; the script stores and sends nothing (NFR-PRIV-01); same security policy, no inline styles or handlers; public text in Swedish; two builds are byte-identical.

**Never:** A day filter; new or changed events or graph data (story 6.4); changes to event pages, the start page's history item or the saying filter's behaviour.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| E1 | No filter | Page opened, or no script | All events, oldest first; with script "Visar 17 av 17 händelser." | No error expected |
| E2 | Month, dated to day | november | Lützen (1632) and Backafloden (1872) show | No error expected |
| E3 | Month, season | juli / januari | Summer 1601 shows in June-August; winter 1708-09 in December-February | No error expected |
| E4 | Month, year or range | any month | Year-only and range events are hidden; a note under the filter says so | No error expected |
| E5 | Year | 1696; 1708; 1709 | A range matches every year in it; winter 1708-09 matches both years | No error expected |
| E6 | Free text | "BÄLT", with spaces around | Matches title and story text in any case | No error expected |
| E7 | Combined, no hit, Rensa | filters that exclude all | "Inga händelser matchar."; Rensa restores all | No error expected |

</frozen-after-approval>

## Code Map

- `src/vaderlore/site.py` -- `all_page` (heading, title, `#events` block); `page` (menu); `home_page` noscript text "alla ordspråk och händelser"; `event_date`, `SEASONS`, `MONTHS`; `pages()` (register page and script); module docstring.
- `src/vaderlore/filter.js` -- hides `#events` while a filter is on; drop that. Pattern for the new script.
- `src/vaderlore/schedule.py` -- `SEASONS`, `EDTF_SEASONS`: months of a season (reuse, do not redefine).
- `src/vaderlore/site.css` -- `.filter` styles, reuse.
- `src/vaderlore/about.py` -- "Bra att veta" says which pages have scripts.
- `README.md` -- page table, row `alla/index.html`.
- `tests/test_site.py` -- allowed scripts per page, menu string; `tests/test_filter.py` -- `RUNNER`, `test_events_show_only_when_no_filter_is_on`.
- Data: 17 events: 9 day, 6 year range or year, 2 season (`1601-22` summer, `1709-24` winter 1708-09).

## Tasks & Acceptance

**Execution:**
- [x] `src/vaderlore/site.py` -- add `history_page()` at `historia/index.html`: filter panel (hidden without script; search, "Månad", "År", "Rensa", count, the E4 note) and `<ol id="events" class="timeline">` with date, linked title and `data-m`, `data-y`, `data-x` per event; register `events.js`
- [x] `src/vaderlore/site.py` -- "Alla ordspråk" drops the events; heading and title "Alla ordspråk"; its intro and the noscript text on the start page point to Väderhistoria for events; menu link after "Alla ordspråk"; docstring
- [x] `src/vaderlore/events.js` -- new: filter the timeline per the matrix
- [x] `src/vaderlore/filter.js` -- remove the `events` handling
- [x] `src/vaderlore/site.css` -- timeline (line, mark per event), readable in light and dark and on a phone
- [x] `src/vaderlore/about.py`, `README.md` -- name the new page and its script
- [x] `tests/test_history_page.py` -- new: E1-E7, order, built page run through `events.js` with Node
- [x] `tests/test_site.py`, `tests/test_filter.py` -- menu string, allowed scripts; remove the events test

**Acceptance Criteria:**
- WHEN the site is built, the system shall list every event once on `/historia`, oldest first, each linking to its page with its date in Swedish.
- WHEN the site is built, "Alla ordspråk" shall list no event.
- The system shall link "Väderhistoria" in the menu of every page.
- The year choices shall be every year covered by an event, oldest first.

## Implementation Notes

Implemented directly in the planning session (no implementation subagent).

## Plan Change Log

## Review Triage Log

Pass 1 (quick): high 0, medium 0, low 3, false 0, maybe-false 0.

| Finding | Verdict | Route | Evidence and action |
|---|---|---|---|
| Timeline sorted by date text misorders winters, seasons and ranges that share a year | low | patch | `"1709-24"` sorts after `"1709-03-01"`; no current events collide. Added `event_start` and an order test. |
| Timeline links miss the tap-target padding | low | patch | The link is the second child, so `li > a:first-child` does not match. Added `.timeline a`. |
| README says three scripts | low | patch | `events.js` makes four. Corrected. |

## Design Notes

- A separate `events.js`, not a generalised `filter.js`: the two pages share almost nothing but the wiring. Search is plain substring; no whole-word mode.
- `data-m` holds month numbers ("06 07 08" for summer, one for a day or month, empty for year or range), from `schedule.EDTF_SEASONS`/`SEASONS`. `data-y` holds covered years. A winter `YYYY-24` covers YYYY-1 and YYYY.
- Sort by first covered date, then page path.

## Verification

**Commands:**
- `uv run pytest tests/test_history_page.py tests/test_site.py tests/test_filter.py tests/test_events.py tests/test_start_page.py` -- expected: all pass
- `uv run pytest` -- expected: all pass
- `uv run vaderlore-site --help` then a build to the scratch directory -- expected: `historia/index.html` exists

**Manual checks:**
- Screenshot `/historia` at desktop and phone width, light and dark.
