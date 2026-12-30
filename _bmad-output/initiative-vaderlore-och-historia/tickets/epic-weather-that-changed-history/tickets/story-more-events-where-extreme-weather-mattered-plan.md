---
title: 'More events where extreme weather mattered: all 52 candidates'
type: 'feature'
ticket: story-more-events-where-extreme-weather-mattered (id 4)
created: '2026-12-29'
status: 'draft'  # ready-for-dev once the owner has decided the three points under "Owner decisions"
---

## Intent

The owner wants **all 52** candidate events on the site, at the same quality as the 17 events of
story 6.2. Start from `research/history-candidates/events.sv.md` (Swedish drafts), `events.md`
(English, kept for later use) and `check-round1.md` / `check-round1.json` (Wikipedia check,
2026-12-29). The drafts are leads, not sources.

## Quality bar, per event

1. Every claim in the Swedish text rests on a source in `dct:source`; figures are attributed
   (FR-HIS-01, INV-1, INV-3, INV-4). Wikipedia is not cited as a source.
2. Each source has a tier and reason, proposed by Claude and confirmed by the owner, recorded as in 6.2.
3. The text says soberly how much the weather mattered and where the popular story overstates it.
4. About 100 words of Swedish in our own words; an English label; a date as precise as the
   sources allow, with precision, evidence type and topics. Calendar (Julian or Gregorian)
   stated for exact days before 1753.
5. Climate context only where a source gives one.

A claim that cannot be sourced is removed. An event whose **weather role** cannot be sourced is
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
   claim the source URL, the exact supporting sentence, tier and reason.
3. **Quote check** (script, extend `tools/verify-events/`): fetch each source, confirm the quoted
   sentence is there, and have Gemini say whether it supports the claim. Flag the rest. Sources
   that cannot be fetched (books, paywalls) are listed as read by hand, or not used.
4. **Pilot batch of 8**, then stop for the owner: Vasa, Campanius, Salamis (BC date), Maya
   (year range), France 1788–89 and the hard winter 1779–80 (weak in round 1), Sweden 2018,
   Great Storm 1987. Report what the check flagged, tokens and Gemini cost used, and adjust.
5. **Remaining 44** in four batches of 11. Per batch: research, sheet, check, texts, a review
   page (claim, source link, quote, text) for the owner, then import and tests.
6. **Link to sayings** and topics as 6.2 does, and offer the day-precision events to the
   schedule for the months not yet stored (May–December).

## How the work is split (CLAUDE.md)

| Step | Proposed | Alternative | Risk of quality loss |
|---|---|---|---|
| Find sources | Claude, web search, 2–3 sources per event | Gemini with search (cheaper on Claude, may cite sources that do not say it) | Low / medium-high |
| Check quotes exist | Script | none | Low |
| Does the quote support the claim | Gemini, Claude reads flags | Claude reads all (dearer) | Medium-low / low |
| Swedish text | Claude | Gemini draft, Claude edits | Low / medium |
| Turtle files, links, dates | Script | by hand | Low |
| Local models | not used | gemma4 was a weak judge in trials | High |

Gemini cost: round 1 was $0.43 for one article per event. Estimate for this story: a few dollars.
The price of `gemini-3.8-flash` doubles on 2027-01-01.

## Acceptance

- [ ] All 52 events are on the site or listed with the reason they are held back.
- [ ] Each published claim has a source whose text was checked to support it.
- [ ] The owner has approved each batch and confirmed the tiers.
- [ ] `uv run vaderlore-check` and `uv run pytest -q` pass.

## Owner decisions

1. Source finding: Claude (proposed) or Gemini with search?
2. Approval in batches of about 11, after a pilot of 8 (proposed)?
3. Session model: Sonnet (proposed, cheaper) or a stronger model for the research and texts?
