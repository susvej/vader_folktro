---
id: 2
type: story
title: "A static year schedule is proposed and the builder chooses it"
parent: epic-website-experience
covers: [FR-CNT-10, FR-WEB-02, NFR-OPS-01, NFR-UX-02]
related: [OQ-07, RT-11, A-03, A-12]
okrs: []
invariants: [INV-1]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["1.6", "3.2", "4.1", "6.2"]
refined: true
hitl: true
risk: medium
---

# A static year schedule is proposed and the builder chooses it

## Description

OQ-07 answered: the schedule is static; a proposal is generated and the builder chooses; a saying that fits the day has top priority. The 365-day target follows the content-volume decision of spike 1.6. The builder chooses the slots.

## Requirements

- **FR-CNT-10 — Proposal:** The proposal shall assign one saying and one history item to each day the volume decision supports.
- **FR-CNT-10 — Day-fit first:** WHERE a saying is tied to the day, the proposal shall place it on that day ahead of other sayings.
- **FR-WEB-02 — Precision order:** The proposal shall match history items by exact date first, then month and year, then season.
- **FR-CNT-10 — Builder chooses:** The builder shall approve or replace every slot before it is stored.
- **NFR-OPS-01 — A year ahead:** The builder shall store the approved schedule in the repository for a full year ahead.
- **NFR-UX-02 — No backlog:** The schedule shall show each day's items on that day only, with no catch-up queue.
- **FR-CNT-10 — Empty day:** IF a day has no scheduled item, THEN the start page shall show a fallback item from the corpus.

## Invariants & Boundaries

- Binding invariants: INV-1
- Out: rules that change the schedule at run time.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-CNT-10 | 2 February in the proposal | A Kyndelsmäss saying | Review of the proposal |
| FR-WEB-02 | A day with only a season-precision event | That event is proposed | Automated test |
| FR-CNT-10 | An unscheduled day | Fallback item shown | Automated test |

Verify: The stored schedule covers the agreed days; 2 February and 27 July carry their day sayings; every slot is marked builder-approved.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-website-experience/epic-website-experience.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-CNT-10, FR-WEB-02, NFR-OPS-01, OQ-07

## Notes

- Assumption: The fallback item for an empty day is a saying from the corpus; the builder may choose another rule.
- Volume decision (spike 6, research/content-volume/summary.md): fill 365 days with sayings; shrink the history strand to its dated events (10 day-dated). Fill order per day: exact-day saying, then the nearest märkesdag within ±3 days, then a month or season saying, then an observable undated sign.
- Decision (owner, 2026-12-25): A-12 answered: a saying "for this week" or "for this month" is fine on a day without its own.
- Decision (owner, 2026-12-25): each variant group (story 3.2's `:variantOf` groups) appears at most once in a year's schedule.
- To consider (owner, 2026-12-25): if the corpus is large enough, plan a 2- or 3-year cycle, with no group repeated within a cycle. Spike 6 counts about 12,100 unique sayings, 3,067 of them tied to a day.
