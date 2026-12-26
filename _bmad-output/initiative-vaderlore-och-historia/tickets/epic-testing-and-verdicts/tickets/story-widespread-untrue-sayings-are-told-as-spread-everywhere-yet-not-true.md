---
id: 5
type: story
title: "Widespread untrue sayings are told as 'spread everywhere, yet not true'"
parent: epic-testing-and-verdicts
covers: [FR-CNT-08]
related: [FR-CNT-02, FR-CNT-04]
okrs: []
invariants: [INV-1]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["3.2", "3.5", 1]
refined: true
hitl: false
risk: low
---

# Widespread untrue sayings are told as 'spread everywhere, yet not true'

## Description

Negative results are content: a saying found in many languages with no evidence for it is an anecdote in itself.

## Requirements

- **FR-CNT-08 — Story type:** The graph shall mark a saying as "spread everywhere, yet not true" when it has variants in several languages and a Stämmer inte verdict.
- **FR-CNT-08 — Shown:** The saying page shall show the label with its variants and the basis of the verdict.

## Invariants & Boundaries

- Binding invariants: INV-1
- Out: the "how did it travel?" line (epic-sayings-corpus story 3).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-CNT-08 | A saying with variants in three languages and Stämmer inte | Label shown with variants and verdict basis | Manual page check |

Verify: At least one saying page shows the "spread everywhere, yet not true" label with its variants and the lack of evidence.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/epic-testing-and-verdicts.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-CNT-08

## Notes

- Assumption: "Several languages" means at least three; the builder may change the threshold.
- Decision (2026-12-26): To save Claude usage, the candidate list is made by a deterministic script over the graph: motifs with sayings in at least three languages, ranked by language count, joined with their verdicts from story 4.1. A verdict is carried to the other sayings of its motif by the script, not judged again. The local embedding model `bge-m3` may help find motif look-alikes that lack a verdict; it only proposes. Claude chooses the sayings to tell and writes the Swedish anecdotes, since the local models write weak Swedish. Before the build, the options and their quality risks are shown to the owner (see `CLAUDE.md`).
