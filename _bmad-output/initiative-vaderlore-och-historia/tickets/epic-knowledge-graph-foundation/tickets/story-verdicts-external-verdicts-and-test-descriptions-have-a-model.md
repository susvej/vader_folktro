---
id: 3
type: story
title: "Verdicts, external verdicts and test descriptions have a model"
parent: epic-knowledge-graph-foundation
covers: [FR-KG-05, FR-TST-02, FR-TST-04, FR-TST-05, FR-TST-06, FR-TST-11]
related: [OQ-01]
okrs: []
invariants: [INV-1, INV-2]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: [2]
refined: true
hitl: true
risk: medium
---

# Verdicts, external verdicts and test descriptions have a model

## Description

Verdicts as their own nodes, so a saying can carry ours, SMHI's and Kerstin's side by side. The builder decides the fourth verdict label here (OQ-01, placeholder until then).

## Requirements

- **FR-KG-05 — Verdict node:** Each verdict shall be a node with value, basis, attribution through prov:wasAttributedTo, and date.
- **FR-KG-05 — Conditions:** A verdict shall accept zero or more conditions, such as season or wind direction.
- **FR-TST-04 — Scale:** The verdict scheme shall hold exactly four values: Stämmer, Stämmer delvis, Stämmer inte, and the fourth label.
- **FR-TST-11 — Several verdicts:** A saying shall accept several verdicts with different attributions.
- **FR-TST-02 — Tier:** Each external verdict shall record source, T1–T3 tier, tier reason, confirming person, date accessed, and whether it cites data.
- **FR-TST-02 — Unconfirmed tier:** IF a tier has no confirming person, THEN the build check shall fail.
- **FR-TST-05 — Ordagrant and Testbart:** A tested saying shall store its Ordagrant (literal) claim and its Testbart (testable) claim as separate literals.
- **FR-TST-06 — Testability class:** Each saying shall carry exactly one of the four testability classes.

## Invariants & Boundaries

- Binding invariants: INV-1 (sourced claims), INV-2 (source and licence)
- Must not change: the saying model from story 2.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-TST-11 | A saying with our verdict and an SMHI external verdict | Both returned with their attribution | Automated query test |
| FR-TST-04 | A verdict value outside the scheme | Build check fails | Negative test |
| FR-TST-02 | An external verdict with tier but no confirmer | Build check fails | Negative test |
| FR-TST-06 | A saying with two testability classes | Build check fails | Negative test |

Verify: The red-sky seed saying carries a T2 external verdict and our verdict with a season condition; both show their basis and attribution when queried.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-knowledge-graph-foundation/epic-knowledge-graph-foundation.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-KG-05, FR-TST-02, FR-TST-04, FR-TST-05, FR-TST-06, FR-TST-11, OQ-01

## Notes

- Open question: OQ-01 — the fourth verdict label (proposal: Går inte att avgöra; alternatives Oprövat, Obevisat). The builder decides in this story. Owner: the builder.
