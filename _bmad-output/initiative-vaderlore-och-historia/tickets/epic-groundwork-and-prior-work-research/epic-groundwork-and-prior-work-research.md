---
type: epic
title: "We know what exists, what we may use, and where the site runs, before building"
parent: initiative-vaderlore-och-historia
covers: [E1]
okrs: []
invariants: [INV-2, INV-3]
sources:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/epic-outline.md
companions: []
after: []
refined: true
risk: medium
---

# Groundwork and prior-work research

## Description

Research spikes, carried out by the builder with bmad-deep-recon, that settle what similar work exists, which lore sources and SMHI data can legally be used, how much dated content exists, and which hosting fits. Story 1 (RT-01) comes first, as decided.

## Outcome

The builder starts content and build work knowing the precedents, the usable sources and their rights, the data, the content volume and the hosting choice.

## Invariants

- Binding: INV-2 (source and licence), INV-3 (build on, don't copy) — see the initiative.

## Requirements

- **RT-01 — Similar work:** The builder shall survey existing similar work and its verdicts on sayings before other story work starts.
- **RT-02 — Other-language sources:** The builder shall identify weather-lore sources in languages other than Swedish and English, with availability and licence.
- **RT-03 — Lore sources:** The builder shall establish editions and digitised copies of Bondepraktikan, Hildebrandsson, märkesdagar collections, Inwards and Dunwoody.
- **RT-12 — Edition and scan rights:** The builder shall record the rights of each edition and scan intended for quotation.
- **RT-04 — SMHI long series:** The builder shall establish variables, coverage, versions, licence and attribution wording of the Uppsala and Stockholm series.
- **RT-06 — Precipitation series:** The builder shall identify long precipitation series for the Stockholm/Uppsala region.
- **RT-13 — Hosting:** The builder shall compare static-site hosting and backup options against running cost.
- **RT-11 — Content volume:** The builder shall estimate how many dated sayings and events exist and whether 365 days can be filled.

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved |
| --- | --- | --- | --- | --- |
| 1 | Survey of existing similar work | RT-01 | INV-3 | — |
| 2 | Swedish and English lore sources and scan rights | RT-03, RT-12 | INV-2 | — |
| 3 | Other-language lore sources | RT-02 | INV-2 | — |
| 4 | SMHI long series and precipitation | RT-04, RT-06 | INV-2 | — |
| 5 | Hosting options and costs | RT-13 | — | — |
| 6 | Content volume | RT-11 | — | — |

## Done when

- Each spike's findings are saved and its decision recorded where the waiting stories link it.
- A-01, A-02 and A-03 are each confirmed or refuted in a spike finding.
- The hosting choice is recorded and the first live slice (2.5) can deploy to it.

## Boundaries

- Non-goal: building, writing or modelling content; spikes only research and decide.
- Non-goal: the SMHI current-weather API (RT-05, in epic-weather-data-pipeline), weather data modelling (RT-07, epic-knowledge-graph-foundation), history seeds (RT-10, epic-weather-that-changed-history), event ontology (RT-08, P2) and phenology (RT-09, epic-later-ideas).

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/initiative-vaderlore-och-historia.md, section Capabilities
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, sections 9, 10, 11, 12

## Notes

- Decision (2026-12-23): Story 1 is the RT-01 survey and comes first (builder's decision).
- Decision (2026-12-23): Spikes 2 and 3 wait on story 1, because a found corpus can shrink them; spike 4 does not.
- Decision (2026-12-23): Spike 6 (content volume) waits on spikes 2 and 3 only, not on the history spike, to keep epic order acyclic.
- Assumption: bmad-deep-recon reports are saved under _bmad-output/initiative-vaderlore-och-historia/research/<spike-slug>/; adjust paths if deep recon saves elsewhere.
