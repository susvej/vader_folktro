---
type: epic
title: "SMHI series are turned into derived results with provenance, feeding tests, the temperature-trend story and today-versus-past"
parent: initiative-vaderlore-och-historia
covers: [E5]
okrs: []
invariants: [INV-1, INV-2, INV-6]
sources:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/epic-outline.md
companions: []
after: []
refined: true
risk: medium
---

# Weather data pipeline

## Description

One derived-data pipeline: scripts read the SMHI series and write derived results with provenance into the graph, described with DCAT. It feeds the static temperature-trend story (here), our own tests (epic-testing-and-verdicts story 4) and today-versus-past (epic-website-experience story 6).

## Outcome

The builder reruns one script and every derived number on the site is regenerated, with the dataset, script version and date recorded.

## Invariants

- Binding: INV-1, INV-2, INV-6 — see the initiative.

## Requirements

- **RT-05 — SMHI current-weather API:** The builder shall establish SMHI's current-weather API, its licence and the long-record stations in the hemma region.
- **FR-DAT-03 — Historical series:** The pipeline shall use the Uppsala (from 1722) and Stockholm (from 1756) series and the precipitation series chosen in spike 1.4.
- **FR-DAT-01 — One pipeline:** The pipeline shall record, for each derived result, the dataset and version, the script and version, and the run date.
- **FR-KG-11 — Hybrid pattern:** The graph shall describe each series with DCAT and store derived results linked to the producing script, per the decision of spike 2.1.
- **FR-KG-09 — Series provenance:** Each data series shall carry its source, licence and PROV-O provenance.
- **NFR-LIC-03 — SMHI credit:** Each page using SMHI data shall credit SMHI and state that the data has been processed.
- **FR-HIS-07 — Temperature-trend story:** The site shall show a static story on historical temperature trends from the long Uppsala/Stockholm series.

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved |
| --- | --- | --- | --- | --- |
| 1 | SMHI series to derived results with DCAT and provenance | FR-DAT-01, FR-DAT-03, FR-KG-09, FR-KG-11, NFR-LIC-03 | INV-1, INV-2, INV-6 | — |
| 2 | Static temperature-trend story | FR-HIS-07, NFR-LIC-03 | INV-1, INV-2 | — |
| 3 | SMHI current-weather API spike | RT-05 | INV-2 | — |

## Done when

- A rerun of the pipeline from a fresh clone regenerates every derived result with provenance.
- The temperature-trend story page is live with SMHI credit and the "data processed" statement.
- The API spike's findings are linked from epic-website-experience story 6.

## Boundaries

- Non-goal: our own statistical tests (epic-testing-and-verdicts story 4) and the today-versus-past corner (epic-website-experience story 6), which consume this pipeline.
- Non-goal: charts in the daily reveal (brief section 6).

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/initiative-vaderlore-och-historia.md, section Capabilities
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, sections 7.7, 7.2 (FR-HIS-07), 9

## Notes

- Decision (2026-12-23): Builder's story note — a story on historical temperature trends, static content, Should (FR-HIS-07).
- Decision (2026-12-23): The today-versus-past corner (FR-WEB-05, FR-DAT-02) sits in epic-website-experience story 6 to keep epic order acyclic; its API spike stays here.
