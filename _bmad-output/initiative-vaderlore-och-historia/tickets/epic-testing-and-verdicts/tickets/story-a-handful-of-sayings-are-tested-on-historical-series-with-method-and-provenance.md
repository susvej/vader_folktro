---
id: 4
type: story
title: "A handful of sayings are tested on historical series, with method and provenance"
parent: epic-testing-and-verdicts
covers: [FR-TST-05, FR-TST-07, FR-TST-09, NFR-RIG-01]
related: [OQ-05, RT-06, R-05, R-12]
okrs: []
invariants: [INV-1, INV-2]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: [1, "5.1"]
refined: true
hitl: true
risk: high
---

# A handful of sayings are tested on historical series, with method and provenance

## Description

Our own statistical tests on the derived series from 5.1. The builder chooses which sayings from a proposal (OQ-05). **Story note (builder's decision):** sayings are not tested word for word; each test publishes Ordagrant against Testbart.

## Requirements

- **FR-TST-07 — Proposal:** The builder shall choose the sayings to test from a written proposal of candidates.
- **FR-TST-05 — Testbart first:** Each test shall state its Testbart claim before any result is computed.
- **FR-TST-07 — Method:** Each test page shall document method, data, period and result.
- **FR-TST-07 — Provenance:** Each result shall link to the derived data and script version that produced it.
- **FR-TST-09 — Conditions:** WHERE the result differs by season or condition, the verdict shall carry that condition.
- **NFR-RIG-01 — Uncertainty:** Each result shall state its uncertainty.
- **FR-TST-07 — No data:** IF no adequate series exists for a saying, THEN the builder shall record a test recipe instead.

## Invariants & Boundaries

- Binding invariants: INV-1, INV-2
- Out: "held better then than now" (epic-later-ideas).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-TST-05 | Sjusovardagen test | Testbart: rain on 27 July vs more rain in following 7 weeks | Manual page check |
| FR-TST-07 | Any test result | Linked to script version and dataset version | Automated query |
| FR-TST-07 | A saying needing precipitation with no series | Recipe recorded, no verdict faked | Review |

Verify: The Sjusovardagen saying page shows the Testbart claim, the method, the result with uncertainty and the data provenance.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/epic-testing-and-verdicts.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-TST-05, FR-TST-07, FR-TST-09, OQ-05

## Notes

- Open question: OQ-05 — which handful of sayings to test; answered by the builder's choice from the proposal.
- High risk: an expert reader checks one test's method before publishing (beyond the criteria).
- From 4.5 (owner, 2026-12-26): make 'mild February gives cold March' the first own test. Testbart, fixed before computing: after a February warmer than normal, March is colder than normal more often than after other Februaries (normal = the surrounding 30 years). If the result is Stämmer inte, add its motif to research/similar-work/widespread-untrue.jsonl so it gets the 'spread everywhere' mark.
- From story 4.6: scheduled sayings about birds and trees (group C of its first pass) with no published test are candidates for our own test against arrival and phenology dates.
- Test design for the 31 January sayings (original and present saints' days, then and now, origin country and Sweden): _bmad-output/initiative-vaderlore-och-historia/research/own-tests/january-test-design.md. Needs German and English series researched first.
- From 4.2: each class-1 saying has a generated template recipe (graph/outcomes/test-methods.ttl). It is a starting point, not a test design. After recording own-test verdicts, run vaderlore-testmethods again so tested sayings drop their recipe.
