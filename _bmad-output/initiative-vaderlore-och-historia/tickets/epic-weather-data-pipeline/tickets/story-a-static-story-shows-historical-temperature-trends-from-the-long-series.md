---
id: 2
type: story
title: "A static story shows historical temperature trends from the long series"
parent: epic-weather-data-pipeline
covers: [FR-HIS-07, NFR-LIC-03]
related: [G4]
okrs: []
invariants: [INV-1, INV-2]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: [1, "2.5"]
refined: true
hitl: false
risk: low
---

# A static story shows historical temperature trends from the long series

## Description

**Story note (builder's decision):** a story on historical temperature trends, static content, Should. Kerstin can show it and post about it as a climate coach.

## Requirements

- **FR-HIS-07 — Trend story:** The site shall serve a static page on historical temperature trends from the long Uppsala/Stockholm series.
- **FR-HIS-07 — From derived results:** The page's figures shall come from derived results produced by story 1.
- **FR-HIS-07 — Stable link:** The page shall have a stable URL Kerstin can share.
- **NFR-LIC-03 — Credit:** The page shall credit SMHI and state that the data has been processed.

## Invariants & Boundaries

- Binding invariants: INV-1, INV-2
- Out: shareable image cards (epic-later-ideas).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-HIS-07 | Open the trend page | Long-series trend shown in Swedish | Manual page check |
| NFR-LIC-03 | Page footer | SMHI credit and processed statement present | Manual page check |

Verify: The trend story page is live at a stable URL, shows the long-series trend, and credits SMHI with the processed statement.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-weather-data-pipeline/epic-weather-data-pipeline.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-HIS-07, G4

## Notes

- From 5.1: derived datasets in graph/results/ use their own IRI as dcat:landingPage and <base>data/derived/<file> as dcat:accessURL; the site must serve data/derived/*.csv and a page per dataset (with :creditText and :processingNote) for these to resolve.
