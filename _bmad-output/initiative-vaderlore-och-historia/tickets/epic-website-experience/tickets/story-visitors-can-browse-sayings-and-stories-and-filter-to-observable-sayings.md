---
id: 5
type: story
title: "Visitors can browse sayings and stories and filter to observable sayings"
parent: epic-website-experience
covers: [FR-WEB-04, FR-WEB-07]
related: [OQ-11, FR-CNT-06]
okrs: []
invariants: [INV-4]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: [3]
refined: true
hitl: false
risk: low
---

# Visitors can browse sayings and stories and filter to observable sayings

## Description

Exploring beyond the daily items. How visitors browse is open (OQ-11, to be decided later); the observable filter supports scout planning.

## Requirements

- **FR-WEB-04 — Reach everything:** A visitor shall reach every saying and event page from the start page.
- **FR-WEB-04 — Browse ways:** The site shall offer the browse ways the builder decides under OQ-11.
- **FR-WEB-07 — Observable filter:** WHEN the visitor chooses the observable filter, the site shall list only observable sayings.

## Invariants & Boundaries

- Binding invariants: INV-4

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-WEB-04 | Any saying in the graph | Reachable from the start page | Automated link check |
| FR-WEB-07 | Observable filter on | Only observable sayings listed | Automated test |

Verify: From the start page a visitor reaches any saying or event, and the observable filter lists only observable sayings.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-website-experience/epic-website-experience.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-WEB-04, FR-WEB-07, OQ-11

## Notes

- Unknown: OQ-11 — which browse ways the site needs (topic, date, language, verdict, observable).
