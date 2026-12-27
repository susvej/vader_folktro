---
title: 'A static year schedule is proposed and the builder chooses it'
type: feature
ticket: '2'
created: '2026-12-26'
status: built
baseline_revision: '0943e3174eae956460ff72648c7ade5933c56379'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/research/content-volume/summary.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-CNT-10, FR-WEB-02, NFR-OPS-01, NFR-UX-02; INV-1

**Problem:** The graph holds 12,510 sayings and 17 events, but nothing says which of them belongs to which day, so the site cannot have a saying of the day.

**Approach:** A command proposes a saying for each day, and a history item where one fits, with alternatives. The owner approves or replaces every slot. Only approved slots are stored, as Turtle, and a lookup returns a date's items or a fallback.

**Decisions (owner, 2026-12-25):** fill 365 days with sayings and shrink the history strand to its dated events; a saying for the week or the month is fine on a day without its own; a variant group appears at most once in a year.

**Decisions (owner, 2026-12-26):** built on its own branch from `main`, with no dependency on story 3.8; Claude's parts run on Sonnet to save tokens; subagents only for review.

**Decisions (owner, 2026-12-26, open questions):**
- The schedule covers 1 January to 31 December 2027 with real dates, movable feasts included. A later year's proposal skips groups used in earlier stored years.
- The day comes first: a saying for the exact day in any language goes before a nearby Swedish one. Within a step the order is Swedish, then Nordic, then other languages.
- A script finds about 8 candidates per day and applies every rule; Gemini only ranks them. Pilot on one month with a cost estimate before the full run.
- The owner approves on a local page, one month at a time, with the proposal and four alternatives per day.
- History items: the 9 day-dated events on their own days, and each season event on the 1st of each month of its season (1601: June, July, August; 1709: December, January, February). Events dated only to years are not scheduled. Other days have no history item.

## Boundaries & Constraints

**Always:** INV-1 (only sayings and events already in the graph with sources). The proposal is deterministic for the same inputs. A stored slot names who approved it. Turtle in git is the master copy.

**Never:** No rules that change the schedule at run time. No change to saying, event, motif or verdict files. No start-page layout, guess or reveal (story 7.3). No parent motifs (story 3.8). No slot marked approved without the owner's decision.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-CNT-10 | Day-fit first | 2 February; 27 July | a Kyndelsmäss saying; a Sjusovaredagen saying | No error expected |
| FR-CNT-10 | No saying for the day | 16 December | nearest day saying within 3 days, else month or season, else an observable undated sign | No error expected |
| FR-CNT-10 | Movable feast | 28 March 2027 | a Påskdagen saying | No error expected |
| FR-CNT-10 | Variant group used | two sayings share a motif | only one of them is in the year | check fails, naming both slots |
| FR-WEB-02 | Precision order | events with day, month and season precision match one date | the day event, then month, then season | No error expected |
| FR-WEB-02 | Season only | 1 July, with only a season-precision event | the summer 1601 event is proposed | No error expected |
| FR-CNT-10 | Unapproved slot | a decision file with undecided days | nothing stored; the undecided days are listed | non-zero exit |
| FR-CNT-10 | Unscheduled day | lookup for a date with no slot | a fallback saying from the corpus, the same one each time for that date | No error expected |
| NFR-UX-02 | One day only | lookup for a date | that date's items only | No error expected |

**Decisions (owner, 2026-12-26, during the build):** the schedule is stored a month at a time, January first, and the check asks for every date of a stored month only (this replaces "365 slots" in NFR-OPS-01 until the last month is stored). In the same build: one saying removed, three parent motifs added and a comment on the sayings that count days from Christmas (this lifts "no change to saying or motif files" for these).

</frozen-after-approval>

## Code Map

- `graph/sayings/<lang>/*.ttl` -- `:calendarDay` (237 distinct days; 128 in Swedish), `:dayName` (also movable feasts), `:observable`. No month or season precision in the graph.
- `research/content-volume/unique-sayings.jsonl` -- `precision`, `month`, `season`, `feast`, `theme`, `gloss`; joined through the `unique_id` in each saying file's header comment (all 12,510 match).
- `graph/variants/motifs.ttl` -- variant groups are `:hasMotif` links (story 3.5), not `:variantOf`; 3,553 sayings have no motif. A saying may have several.
- `graph/events/*.ttl` -- 17 events: 9 dated to a day, 2 to a season (1601 summer, 1709 winter), none to a month, 6 to years only.
- `graph/verdicts/` -- 78 sayings have a verdict; 10 of them have a calendar day.
- `src/vaderlore/graph.py` -- `load`, `vocab`, `verdicts_of`: reuse. `daynames.py` -- `movable_feast`, `is_weekday`: reuse.
- `src/vaderlore/check.py:261` `check_graph` -- add scripted schedule rules here; `counts` (280).
- `graph/ontology/vaderlore.ttl`, `graph/shapes/shapes.ttl` -- add the slot class, properties and shape. `:calendarDay` is the naming pattern.
- `tests/conftest.py` `make_small_graph` -- copies all but the sayings, so it must cut the schedule to the chosen sayings.
- `src/vaderlore/site.py` `home_page` -- do not change; story 7.3 uses the lookup.
- `research/content-volume/scripts/group_undated.py` -- Gemini call, key, price and saved-response pattern (`ask`, `ask_checked`, `PRICES`); copy the pattern, do not import from it or edit it (story 3.8 is changing it).
- 128 days of 2027 have no fixed-day saying in any language, 14–20 December among them.

## Tasks & Acceptance

**Execution:**
- [x] `graph/ontology/vaderlore.ttl`, `graph/shapes/shapes.ttl` -- `:ScheduleSlot` with `:scheduledOn` (xsd:date), `:scheduledSaying` (one), `:scheduledEvent` (at most one), `:slotFit` (xsd:token: day, near, month, season, any) and `:approvedBy` (a prov:Person), and its shape.
- [x] `src/vaderlore/schedule.py` -- candidates and assignment: exact day or movable feast, then within 3 days, then month, then season, then observable undated; each group once; events by precision. Weekday sayings count as undated.
- [x] `src/vaderlore/schedule.py` -- lookup `items_for(graph, date)`: the date's saying and event, or the fallback (an observable undated Swedish saying, fixed by the date).
- [x] `src/vaderlore/check.py` -- a stored year has one slot for each of its dates; no group twice in a year.
- [x] `src/vaderlore/schedule.py`, `pyproject.toml` -- command `vaderlore-schedule` with `candidates`, `rank` (Gemini, responses saved), `page` (local review page) and `store` (decision file to `graph/schedule/2027.ttl`; refuses undecided days and repeated groups).
- [x] `tests/test_schedule.py`, `tests/conftest.py` -- every matrix row, with Gemini faked; the small graph drops `schedule/`.
- [x] Pilot: rank February; show the owner the result and the cost of a full run. HALT for approval.
- [ ] Full run and review page. HALT while the owner approves the year; then `store`, check and site build. (January done; February to December are story 7.7.)

**Acceptance Criteria:**
- NFR-OPS-01: WHEN the approved schedule is stored, `graph/schedule/2027.ttl` shall hold 365 slots, one per date.
- FR-CNT-10: Every stored slot shall name `agent:susanne` in `:approvedBy`, set only from the owner's decision file.
- FR-CNT-10: WHEN the owner replaces a saying with one whose group is used elsewhere, the page shall warn and name the other day.
- FR-CNT-10: WHEN the page is closed and reopened, decisions already made shall remain.
- INV-1: Every scheduled saying and event shall be a declared node in the graph.

## Implementation Notes

2026-12-26:
- Code, shapes, check and tests are done: 202 tests pass, `vaderlore-check` OK, site builds.
- Candidates share no variant group with each other (2,920, 8 a day), so any alternative is safe to pick.
- "Near" takes the nearest day first; Swedish, Nordic, other decides at equal distance.
- Gemini can also mark a candidate unfit, which puts it last; otherwise it orders only within equal fit, distance and language.
- The page is a local server that saves each decision to `decisions.json`; it has a button that approves a month's remaining proposals.
- February pilot: 28 days, 10,695 input and 1,947 output tokens, 0.015 USD; a year about 0.20 USD (0.40 from 2027-01-01).
- Gemini is now told the own day of a borrowed saying. `main` (story 3.8) is merged; direct members of a parent motif count as a group. 411 tests pass.
- Full year ranked: 149,202 input and 23,286 output tokens, 0.20 USD; no day's proposal is marked unfit. Waiting for the owner to approve the year on the page.

## Plan Change Log

2026-12-26: owner's January review. Store per month; `#1d8c9e` removed; parent motifs for Petri stol, Vincentius and Pålsmäss; `:hasSayingComment` on 52 sayings. Saying codes and a warning for unsaved search text added to the review page. The rest of 2027 is approved later, in its own story.

## Review Triage Log

| Finding | Verdict | Route and evidence |
|---|---|---|
| `rank` raised `KeyError` on a removed saying still in `candidates.json` | medium | patched: `Project.candidates` filters; tested |
| A removed saying or event in a decision broke the whole review page | medium | patched: that day is undecided again; tested |
| `--approver` could store another name than `agent:susanne` | low | patched: option removed |
| Fallback saying can be tied to a month, season or movable feast | medium | deferred: the graph holds none of these; noted on story 7.3 |
| A parent motif's direct member and a child motif's member do not clash | low | rejected: the owner was told only direct members group together |

## Design Notes

- Month, season and theme come from `unique-sayings.jsonl`, since the graph lacks them. Only the proposal reads that file; the stored schedule, check and lookup need the graph alone.
- Exact days are assigned before other days, so a nearby day never takes a saying that its own day needs. A saying without a motif is its own group.
- Candidates, Gemini responses and the decision file are kept in `research/content-volume/imports/schedule-2027/`, so a rerun gives the same proposal without paying again.
- The start page is static and cannot know the date. This story supplies the lookup; story 7.3 decides how the page uses it.

## Verification

**Commands:**
- `uv run pytest tests/test_schedule.py tests/test_check.py tests/test_site.py` -- expected: pass
- `uv run vaderlore-check` -- expected: 0 problems, before and after the schedule is stored
- `uv run vaderlore-site` -- expected: builds
- `git diff --stat main -- graph/sayings graph/events graph/variants graph/verdicts` -- expected: empty

**Manual checks:**
- The owner approves all twelve months on the page; 2 February and 27 July carry their day sayings.
