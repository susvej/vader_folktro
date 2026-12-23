---
id: 1
type: story
title: "The site meets an accessibility target the builder has decided"
parent: epic-website-experience
covers: [NFR-ACC-04]
related: [A-10]
okrs: []
invariants: [INV-7]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["2.5"]
refined: true
hitl: true
risk: medium
---

# The site meets an accessibility target the builder has decided

## Description

The builder decides the target (the brief proposes WCAG 2.2 AA, A-10, but the builder is unsure). The brief names large readable text, good contrast, large tap targets and simple navigation for an older user. The builder makes the decision; the rest is build work.

## Requirements

- **NFR-ACC-04 — Decision:** The builder shall record the chosen accessibility target with its reason.
- **NFR-ACC-04 — Applied:** Every existing page type shall pass a check against the chosen target.
- **NFR-ACC-04 — Older user:** The pages shall use large readable text, sufficient contrast, large tap targets and simple navigation.

## Invariants & Boundaries

- Binding invariants: INV-7
- Must not change: no login or app install is introduced.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| NFR-ACC-04 | Decision record | Target and reason recorded in this ticket's Notes | Review |
| NFR-ACC-04 | Saying and event pages | Check against the target passes | Automated accessibility check plus manual review |

Verify: The decided target is recorded, and an accessibility check of the saying, event and Källor pages passes it.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-website-experience/epic-website-experience.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, NFR-ACC-04, A-10

## Notes

- Open question: Which accessibility target — WCAG 2.2 AA or another; the builder decides in this story.
