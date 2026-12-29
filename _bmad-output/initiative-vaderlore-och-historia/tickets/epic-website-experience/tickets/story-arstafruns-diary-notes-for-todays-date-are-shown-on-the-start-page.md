---
id: 9
type: story
title: "Årstafrun's diary notes for today's date are shown on the start page"
parent: epic-website-experience
covers: [E7-REQ-01]
okrs: []
invariants: [INV-1]
context: []
after: [3]
refined: true
hitl: false
risk: low
---

# Årstafrun's diary notes for today's date are shown on the start page

## Description

Under the day's history item, the start page shows 2-3 weather notes that Märta Helena Reenstierna (Årstafrun) wrote on this calendar date in different years. Approved by the owner 2026-12-28; built before story 6.

## Requirements

- **E7-REQ-01:** WHEN a visitor opens the start page, the site shall show 2 or 3 of her notes for that date from different years.
- **E7-REQ-01:** The site shall quote each note verbatim with its year.
- **E7-REQ-01:** The site shall credit and link the database and state CC BY 4.0.
- **E7-REQ-01:** IF a row has no weather note, THEN the site shall not show it.

## Invariants & Boundaries

- Binding invariant: INV-1
- Out: an external day-by-day site, notes from other sources, rewording her text, temperature beside a note.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E7-REQ-01 | 28 December | 2-3 notes, different years, credited | Manual check |
| E7-REQ-01 | Every date | At least 2 notes | Test |

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-website-experience/epic-website-experience.md, section Requirements
- database — https://researchdata.se/en/catalogue/dataset/snd1216-1
