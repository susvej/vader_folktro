---
id: 6
type: story
title: "Today's hemma weather is compared with the same date in the past"
parent: epic-website-experience
covers: [FR-WEB-05, FR-DAT-02, NFR-OPS-01]
related: [RT-05, RT-06, A-01, R-06]
okrs: []
invariants: [INV-1, INV-2]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["5.1", "5.3", "2.5"]
refined: true
hitl: false
risk: medium
---

# Today's hemma weather is compared with the same date in the past

## Description

A Should: today's SMHI observation or forecast for the hemma region (Stockholm; Uppsala, Södertälje, Norrtälje, Västerås) beside historical values for the date, using the stations and variables chosen in spike 5.3.

## Requirements

- **FR-DAT-02 — Fetch:** The site shall fetch today's temperature and precipitation or cloudiness for the hemma stations from SMHI's open data.
- **FR-WEB-05 — Compare:** The corner shall show today's values beside the historical values for the same date from 5.1.
- **FR-WEB-05 — Credit:** The corner shall credit SMHI and state that the data has been processed.
- **FR-WEB-05 — Graph and records:** The corner shall show a dot-per-year temperature graph for the date with the coldest and warmest daily means (owner, 2026-12-28).
- **FR-WEB-05 — Sun and snow:** The corner shall show sunrise, sunset, day length and snow depth (owner, 2026-12-28).
- **NFR-OPS-01 — API down:** IF the SMHI API does not respond, THEN the page shall load without the corner.

## Invariants & Boundaries

- Binding invariants: INV-1, INV-2
- Out: a chart library, history comparison for cloudiness or wind, diary notes (story 9).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-WEB-05 | Normal API response | Today's temperature beside the historical mean for the date | Manual check |
| NFR-OPS-01 | API blocked | Page loads; corner hidden; no error shown | Negative test |

Verify: The corner shows today's temperature beside the historical mean for the date; with the API blocked, the page still loads without the corner.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-website-experience/epic-website-experience.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-WEB-05, FR-DAT-02, NFR-OPS-01, RT-05
