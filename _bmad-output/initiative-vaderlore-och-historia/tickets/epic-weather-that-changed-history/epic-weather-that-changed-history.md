---
type: epic
title: "The history seeds are verified and written up as short factual events, dated at their precision and linked to sayings by topic"
parent: initiative-vaderlore-och-historia
covers: [E6]
okrs: []
invariants: [INV-1, INV-2, INV-3, INV-4]
sources:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/epic-outline.md
companions: []
after: []
refined: true
risk: medium
---

# Weather that changed history

## Description

Research the history seeds (RT-10) and write each up as a short, factual, history-book-style event in the graph, with no invented or dramatised text.

## Outcome

Kerstin reads a short, sourced story of weather deciding a historical outcome, tied to a date, without any invented narration.

## Invariants

- Binding: INV-1, INV-2, INV-3, INV-4 — see the initiative.

## Requirements

- **RT-10 — Verify seeds:** The builder shall verify each history seed and any climate-context claim against sources before writing it up.
- **FR-HIS-08 — Seeds:** The graph shall hold the verified seeds: Karl X Gustav 1658, Armfeldt 1718–19, the famine 1867–69, D-Day 1944, fog/storm/frost battles, Little Ice Age events.
- **FR-HIS-01 — Factual style:** Each event text shall be factual history-book style with no invented or dramatised text.
- **FR-HIS-02 — Dated:** Each event shall carry a date and its precision.
- **FR-HIS-03 — Sourced climate context:** IF no cited source supports a climate-period context, THEN the event text shall omit it.
- **FR-HIS-04 — Linked by topic:** Each event shall share at least one topic with a saying where one fits.
- **FR-HIS-05 — First-hand sources:** WHERE available, the event shall carry attestations in the original language with Swedish alongside.
- **FR-HIS-06 — Evidence type:** Each event claim shall record its evidence type.
- **FR-KG-10 — Climate period nodes:** WHERE a source supports it, the event shall link to its climate-period node with the source.
- **NFR-UX-01 — Bite-sized:** Each event text shall stay within about 100 words (A-11).
- **NFR-RIG-01 — Rigour:** Each event text shall state uncertainty where the sources disagree.

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved |
| --- | --- | --- | --- | --- |
| 1 | Verify the history seeds (spike) | RT-10 | INV-1 | — |
| 2 | Write up the seeds as events | FR-HIS-01, FR-HIS-02, FR-HIS-03, FR-HIS-04, FR-HIS-05, FR-HIS-06, FR-HIS-08, FR-KG-10, NFR-UX-01, NFR-RIG-01 | INV-1, INV-2, INV-3, INV-4 | — |

## Done when

- Every seed that survives verification is an event page on the site, dated at its precision, with its evidence type.
- No event text states a climate context without a cited source.
- Each event links to at least one saying through a topic, or the absence is noted.

## Boundaries

- Non-goal: invented or dramatised narration (brief section 6).
- Non-goal: the reused event ontology and formal date model (P2).
- Non-goal: the farmer's perspective (OQ-12), not ticketed.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/initiative-vaderlore-och-historia.md, section Capabilities
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, section 7.2

## Notes

- Decision (2026-12-23): FR-HIS-07 (temperature-trend story) sits in epic-weather-data-pipeline, as the outline places it.
