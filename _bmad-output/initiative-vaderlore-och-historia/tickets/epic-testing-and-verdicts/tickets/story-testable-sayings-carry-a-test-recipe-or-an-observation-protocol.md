---
id: 2
type: story
title: "Testable sayings carry a test recipe or an observation protocol"
parent: epic-testing-and-verdicts
covers: [FR-TST-06, FR-TST-08]
related: [FR-CNT-06, G3]
okrs: []
invariants: [INV-1]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: [1]
refined: true
hitl: false
risk: low
---

# Testable sayings carry a test recipe or an observation protocol

## Description

Recipes let Kerstin test a saying herself on data; protocols let scouts test observable sayings outdoors. The observable flag (from epic-sayings-corpus) and class 2 drive this.

## Requirements

- **FR-TST-08 — Recipe:** Each class-1 saying without our own test shall carry a test recipe naming data and method.
- **FR-TST-06 — Protocol:** Each class-2 saying shall carry an observation protocol.
- **FR-TST-08 — Feasibility:** Each protocol shall state its season feasibility.
- **FR-TST-08 — Age:** Each protocol shall state whether children can carry it out.

## Invariants & Boundaries

- Binding invariants: INV-1
- Out: recording scout results; per-saying "questions scouts ask" lists (brief section 6).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-TST-06 | A class-2 saying with no protocol | Build check fails | Negative test |
| FR-TST-08 | Red-sky protocol | States summer sunsets are too late for children | Manual page check |

Verify: An observable saying page shows a protocol with season and age notes; a data-testable saying page shows a recipe.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/epic-testing-and-verdicts.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-TST-06, FR-TST-08
