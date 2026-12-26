---
id: 3
type: story
title: "Widespread sayings show how they likely travelled, within a time box"
parent: epic-sayings-corpus
covers: [FR-CNT-09]
related: [R-10]
okrs: []
invariants: [INV-1]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: [2, 5]
refined: true
hitl: false
risk: low
---

# Widespread sayings show how they likely travelled, within a time box

## Description

A Could, time-boxed and low investment (builder's decision): stop when the time box ends, whatever is done.

## Requirements

- **FR-CNT-09 — Route line:** WHERE evidence exists, a widespread saying shall show its likely route between languages.
- **FR-CNT-09 — Oldest attestation:** The route line shall name the oldest known attestation per language.
- **FR-CNT-09 — Hypothesis flag:** IF the route is uncertain, THEN the page shall mark it as a hypothesis.
- **FR-CNT-09 — Time box:** WHEN the time box ends, the builder shall stop and publish only the finished route lines.

## Invariants & Boundaries

- Binding invariants: INV-1
- Must not change: :variantOf stays symmetric; any direction is shown as text, not as :derivedFrom (epic-later-ideas).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-CNT-09 | A widespread saying with an uncertain route | Route line marked as hypothesis | Manual page check |
| FR-CNT-09 | Time box reached | Work stops; unfinished lines unpublished | Builder's log |

Verify: One widespread saying page shows a route line, the oldest attestation per language, and a hypothesis marker.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/epic-sayings-corpus.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-CNT-09, R-10

## Notes

- Unknown: The length of the time box; the builder sets it.
- Decision (2026-12-26): To save Claude usage, everything that can be counted is done by deterministic scripts over the graph, not by Claude reading sayings: which motifs span the most languages, each motif's earliest attested date per language, and source dependencies already recorded. The local Ollama embedding model `bge-m3` (free) may be used to find near-identical wordings across sources, a hint of copying between books; it only proposes, never decides. The historical reasoning and the Swedish text stay with Claude, within the time box. Before the build, the options and their quality risks are shown to the owner (see `CLAUDE.md`).
