---
title: 'More events where extreme weather mattered: all 52 candidates'
type: 'feature'
ticket: story-more-events-where-extreme-weather-mattered (id 4)
created: '2026-12-29'
status: 'in-progress'
baseline_revision: 'd7369d8b'
route: 'full'
route_source: 'auto'
risk: 'medium'  # public claims on the site; a wrong one misleads readers
---

## Intent

The owner wants **all 52** candidate events on the site, at the same quality as the 17 events of
story 6.2. Start from `research/history-candidates/events.sv.md` (Swedish drafts), `events.md`
(English, kept for later use) and `check-round1.md` / `check-round1.json` (Wikipedia check,
2026-12-29). The drafts are leads, not sources.

## Quality bar, per event

Owner, 2026-12-29: good secondary sources are enough, and **Wikipedia counts**. No primary sources
and no statistical analysis of our own are needed.

1. Every claim in the Swedish text rests on a secondary source in `dct:source` (Wikipedia,
   encyclopedias, museums, authorities, research or serious popular history); figures are attributed.
2. Each source has a tier and reason, proposed by Claude and confirmed by the owner, as in 6.2.
3. The text says soberly how much the weather mattered and where the popular story overstates it,
   as far as the sources say so.
4. About 100 words of Swedish in our own words; an English label; a date as precise as the
   sources allow, with precision, evidence type and topics. Calendar (Julian or Gregorian)
   stated for exact days before 1753.
5. Climate context only where a source gives one.

A claim that no source supports is removed. An event whose **weather role** no source supports is
held back and reported to the owner; it is not written around.

## Boundaries

- Always: model and file layout as `graph/events/*.ttl` from 6.2; corrections go into both
  candidate files too; tests pass before any commit of a batch.
- Ask first: dropping or merging an event, a change to the event page layout, push or merge.
- Never: publish a claim the owner has not had the chance to approve; long quotations from
  in-copyright works; reviewer agents.
- Story 6.3 (events page and timeline) is being built in another session and also reads events
  and touches `site.py`. Merge `origin/main` before each batch.

## Tasks

1. **Date model.** `check.py` accepts `YYYY-MM-DD`, month, season, year, year ranges and decades,
   four digits only. Add negative years (480 BC is `-0479`) to the check, shapes, sorting and
   Swedish date display ("480 f.Kr."), with tests. Multi-day events take the first day and say
   the span in the text; nothing else in the date model changes.
2. **Source sheet** `research/history-candidates/sheet.jsonl`, one row per event: claims, and per
   claim the source URL, the supporting sentence, tier and reason. Fill it from
   `check-round1.json`, which already holds the Wikipedia sentence for most claims; only
   unsupported claims need another source (11 events in `check-round1.md`).
3. **Quote check** (`tools/verify-events/verify.py`, extended to more than one source): run it
   again on the Swedish-ready texts, confirm each quoted sentence is in the source, and flag the rest.
4. **Pilot batch of 8**, then stop for the owner: Vasa, Campanius, Salamis (BC date), Maya
   (year range), France 1788–89 and the hard winter 1779–80 (weak in round 1), Sweden 2018,
   Great Storm 1987. Report what the check flagged and adjust.
5. **Remaining 44** in four batches of 11. Per batch: sheet, check, texts, a review page (claim,
   source link, quote, text) for the owner, then import and tests.
6. **Link to sayings** and topics as 6.2 does, and offer the day-precision events to the
   schedule for the months not yet stored (May–December).

## How the work is split (CLAUDE.md)

| Step | Proposed | Alternative | Risk of quality loss |
|---|---|---|---|
| Sources for the unsupported claims | Claude, web search | Gemini with search (may cite sources that do not say it) | Low / medium-high |
| Check quotes exist | Script | none | Low |
| Does the quote support the claim | Gemini, Claude reads flags | Claude reads all (dearer) | Medium-low / low |
| Swedish text | Claude, editing the drafts | Gemini | Low / medium |
| Turtle files, links, dates | Script | by hand | Low |
| Local models | not used | gemma4 was a weak judge in trials | High |

Gemini cost: round 1 was $0.43 for all 52. Expect about the same per full re-check.

## Acceptance

- [ ] All 52 events are on the site or listed with the reason they are held back.
- [ ] Each published claim has a source whose text was checked to support it.
- [ ] The owner has approved each batch and confirmed the tiers.
- [ ] `uv run vaderlore-check` and `uv run pytest -q` pass.

## Owner decisions (2026-12-29)

1. Claude finds the missing sources (web search). Good secondary sources are enough.
2. A pilot of 8, then batches of 11. Stop for the owner's review after the pilot.
3. No reviewer agents; no push or merge without being asked.

## Code Map

- `src/vaderlore/check.py`: `_EDTF_FORMS`, `edtf_form`, `event_year` (negative years).
- `src/vaderlore/site.py`: `swedish_date`, `event_date`, `event_span`, `event_start` (near line 244),
  `event_page`, the year select of the timeline (near line 1400).
- `src/vaderlore/schedule.py`: `read_events` splits `:hasDate` on "-" (breaks on negative years).
- `graph/events/*.ttl`, `graph/sources/*.ttl`: copy `1709-stora-frostvintern.ttl` and
  `anusik-2020-*.ttl`. Tier and reason are comments in the source file.
- `tests/test_events.py` (`SEEDS`), `tests/test_check.py` ("17 events", twice): grow with each batch.
- Sayings link to events by shared `:hasTopic`; nothing else to do for task 6.
- `tools/verify-events/verify.py`: round 1, one Wikipedia article per entry.

## Progress

- 2026-12-29: date model done (task 1); 612 tests pass.
- 2026-12-29: pilot batch of 8 (entries 1, 3, 8, 9, 14, 17, 47, 52) in `sheet.jsonl`, quotes checked
  (`tools/verify-events/check_sheet.py`), review page `research/history-candidates/review-batch-1.html`.
  A trial import into a copy of `graph/` passes `vaderlore-check`. **Waiting for the owner's review.**
- After approval: `build_events.py import` (limit it to the approved rows), add the slugs to
  `tests/test_events.py` `SEEDS`, raise "17 events" in `tests/test_check.py`, and put the pilot's
  corrections into `events.sv.md` and `events.md`.
- `sheet.jsonl` is now the source of truth for texts and claims; edit it directly.
- 2026-12-30: pilot approved and imported (25 events). Owner: tiers confirmed; only the directly
  weather-related claims go on the event page, collapsed (claims with `public` in the sheet);
  ranges over 20 years offer their first and last year in the year filter; say "väderobservatör"
  (gender neutral); give the Julian date too where it differs. All tests pass.
- 2026-12-30: batch 1 of 11 (entries 2, 4-7, 10-13, 15, 16) in the sheet, not approved; review page
  `research/history-candidates/review-batch-2.html`. To import: set `approved` on the rows, run
  `build_events.py import`, then update `SEEDS`, the event counts and `test_schedule.py`.
- 2026-12-30: batch 1 approved and imported (36 events). Batch 2 (entries 18-28) in the sheet, not
  approved; review page `research/history-candidates/review-batch-3.html`.

- 2026-12-30: entries 29-39 imported (58 events). Waiting for owner review in review-batch-6.html: entries 40-46 and 48-51, plus the owner's added entries 53-67 (Asia, Australia, Zanzibar 1872).
