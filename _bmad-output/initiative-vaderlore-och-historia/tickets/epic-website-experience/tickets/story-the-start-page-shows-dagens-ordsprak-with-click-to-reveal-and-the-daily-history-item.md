---
id: 3
type: story
title: "The start page shows Dagens ordspråk with click-to-reveal and the daily history item"
parent: epic-website-experience
covers: [FR-WEB-01, FR-WEB-02, FR-TST-04, FR-TST-05, NFR-UX-01, NFR-UX-02, NFR-PRIV-01]
related: [A-11, A-12]
okrs: []
invariants: [INV-1, INV-4, INV-5]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: [2]
refined: true
hitl: false
risk: medium
---

# The start page shows Dagens ordspråk with click-to-reveal and the daily history item

## Description

The core daily experience: Dagens ordspråk, a guess, one click to reveal; the history item for the date. Simple, no chart, nothing recorded.

## Requirements

- **FR-WEB-01 — Saying of the day:** The start page shall show the saying scheduled for today.
- **FR-WEB-01 — Guess:** The start page shall offer a guess of whether the saying holds before the verdict is shown.
- **FR-WEB-01 — Reveal:** WHEN the visitor clicks reveal, the page shall show the verdict in a single step with no chart.
- **FR-TST-04 — Scale value:** The reveal shall show the verdict as Stämmer, Stämmer delvis, Stämmer inte or the fourth label.
- **FR-TST-05 — Link:** For a tested saying, the reveal shall link to its Ordagrant and Testbart.
- **NFR-PRIV-01 — No record:** The site shall not store or send the guess.
- **FR-WEB-02 — History item:** The start page shall show the history item scheduled for today, with its date precision.
- **NFR-UX-01 — Bite-sized:** Each daily item shall show at most about 100 words before any click.
- **NFR-UX-02 — No streaks:** The start page shall show no streaks, counts or missed days.

## Invariants & Boundaries

- Binding invariants: INV-1, INV-4, INV-5
- Out: layered reveals; charts in the reveal (brief section 6).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-WEB-01 | Click reveal on 27 July | Verdict shown in one step | Manual check |
| NFR-PRIV-01 | Guess, then inspect network and storage | No request or stored value for the guess | Manual check |
| FR-WEB-02 | A day with a month-precision event | Event shown with "december 1650"-style date | Manual check |
| NFR-UX-02 | Visit after weeks away | Only today's items; no backlog | Manual check |

Verify: On 27 July the start page shows the Sjusovardagen saying; a click reveals the verdict with a link to Ordagrant/Testbart; the history item for the date is shown.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-website-experience/epic-website-experience.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-WEB-01, FR-WEB-02, NFR-UX-01, NFR-UX-02

## Notes

- Open question: No UX design exists for the start page; the builder decides layout unless Sally (UX) is brought in.
- From 7.2: items_for's fallback saying can be tied to a month, season or movable feast (about 600 of 2,160), because the graph holds none of these; decide before the start page shows unscheduled days.
