---
id: 4
type: story
title: "Prediction days show the saying's variants side by side"
parent: epic-website-experience
covers: [FR-WEB-06]
related: [FR-CNT-04]
okrs: []
invariants: [INV-4]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["3.2", 3]
refined: true
hitl: false
risk: low
---

# Prediction days show the saying's variants side by side

## Description

A Should: on prediction days such as Kyndelsmäss, one prediction rule shown across languages.

## Requirements

- **FR-WEB-06 — Side by side:** WHEN today's saying has variants in other languages, the start page shall show them side by side.
- **FR-WEB-06 — Original plus Swedish:** Each variant shall show its original wording with Swedish alongside.

## Invariants & Boundaries

- Binding invariants: INV-4
- Must not change: variants are shown without any order implying origin.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-WEB-06 | 2 February | Swedish, English, German and French variants side by side | Manual check |
| FR-WEB-06 | A day whose saying has no variants | No variants block | Manual check |

Verify: On 2 February the start page shows the Kyndelsmäss saying with its English, German and French variants side by side, each with Swedish.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-website-experience/epic-website-experience.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-WEB-06
