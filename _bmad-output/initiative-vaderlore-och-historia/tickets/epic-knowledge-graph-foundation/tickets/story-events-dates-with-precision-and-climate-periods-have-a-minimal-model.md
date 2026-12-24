---
id: 4
type: story
title: "Events, dates with precision and climate periods have a minimal model"
parent: epic-knowledge-graph-foundation
covers: [FR-KG-04, FR-KG-10, FR-HIS-02, FR-HIS-06]
related: [FR-KG-07, FR-KG-08, RT-08]
okrs: []
invariants: [INV-1, INV-2]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: [2]
refined: true
hitl: false
risk: medium
---

# Events, dates with precision and climate periods have a minimal model

## Description

A minimal local :WeatherRelatedEvent class for P1; aligning it to a reused event ontology and a formal date model is P2 work (FR-KG-07, FR-KG-08, RT-08). **Story note:** :hasTopic is the joint between sayings and history.

## Requirements

- **FR-HIS-02 — Date and precision:** Each event shall record a date and one precision value: day, month and year, season, or year.
- **FR-HIS-06 — Evidence type:** Each event claim shall record its evidence type: instrumental, documentary or chronicle, or proxy or reconstruction.
- **FR-KG-04 — Shared topics:** Events shall use :hasTopic with the same topic scheme as sayings.
- **FR-KG-10 — Climate period:** The graph shall hold climate periods as nodes.
- **FR-KG-10 — Sourced link:** IF a climate-period link to an event or saying has no cited source, THEN the build check shall fail.

## Invariants & Boundaries

- Binding invariants: INV-1 (sourced claims), INV-2 (source and licence)
- Out: a reused event ontology and OWL-Time (P2).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-HIS-02 | An event dated "winter 1658" with precision season | Check passes; date and precision returned | Automated test |
| FR-KG-04 | An event and a saying both tagged with topic "frost" | Each is reachable from the other through the topic | Automated query test |
| FR-KG-10 | A Little Ice Age link with no source | Build check fails | Negative test |

Verify: The 1658 Belts seed event, dated by season, shares the topic "is" with a seed saying, and the query returns both.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-knowledge-graph-foundation/epic-knowledge-graph-foundation.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-HIS-02, FR-HIS-06, FR-KG-04, FR-KG-10, FR-KG-07, FR-KG-08

## Notes

- Assumption: Dates are stored as EDTF strings in P1, which keeps the P2 OWL-Time choice open.
- From 2.2 (2026-12-24): :hasTopic is a datatype property holding short English texts (@en), one or more per item; events must use the same texts as sayings to share a topic. The SKOS topic scheme is deferred (deferred-work.md).
