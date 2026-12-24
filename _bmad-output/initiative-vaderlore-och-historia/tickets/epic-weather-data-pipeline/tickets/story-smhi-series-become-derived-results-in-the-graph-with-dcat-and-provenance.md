---
id: 1
type: story
title: "SMHI series become derived results in the graph, with DCAT and provenance"
parent: epic-weather-data-pipeline
covers: [FR-DAT-01, FR-DAT-03, FR-KG-09, FR-KG-11, NFR-LIC-03]
related: [RT-04, RT-06, RT-07, A-01, A-05]
okrs: []
invariants: [INV-1, INV-2, INV-6]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["1.4", "2.1", "2.2"]
refined: true
hitl: false
risk: medium
---

# SMHI series become derived results in the graph, with DCAT and provenance

## Description

The one pipeline the brief asks for (FR-DAT-01), shaped by the decision of spike 2.1 and the data sheet of spike 1.4.

## Requirements

- **FR-DAT-03 — Series used:** The pipeline shall read the Uppsala and Stockholm series and the precipitation series chosen in spike 1.4.
- **FR-KG-11 — DCAT:** The graph shall describe each series with publisher, licence, access URL and download date in DCAT.
- **FR-KG-11 — Derived results:** The pipeline shall write per-date derived results into the graph, linked to the producing script.
- **FR-DAT-01 — Provenance:** Each derived result shall record dataset and version, script and version, and run date.
- **FR-KG-09 — Series licence:** Each series shall carry its source and licence.
- **NFR-LIC-03 — Processed statement:** The series description shall carry the SMHI credit and a statement that the data has been processed.
- **FR-DAT-01 — Missing input:** IF a series file is missing or malformed, THEN the pipeline shall stop and leave existing results unchanged.

## Invariants & Boundaries

- Binding invariants: INV-1, INV-2, INV-6
- Must not change: raw series files are not converted into the graph unless spike 2.1 decides so.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-DAT-01 | Pipeline run | Each result has dataset version, script version, run date | Automated query |
| FR-KG-11 | Graph after run | Each series has a DCAT description with licence | Automated query |
| FR-DAT-01 | A corrupted series file | Pipeline stops; previous results unchanged | Negative test |

Verify: Rerun the pipeline from a fresh clone; the per-date Uppsala mean for 2 February is regenerated with dataset version, script version and run date.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-weather-data-pipeline/epic-weather-data-pipeline.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, section 7.7, FR-KG-11, NFR-LIC-03
- decision (spike 2.1, A-05) — _bmad-output/initiative-vaderlore-och-historia/research/weather-data-modelling/summary.md; pattern in research/weather-data-modelling/examples/a-sosa-prov-dcat.ttl
