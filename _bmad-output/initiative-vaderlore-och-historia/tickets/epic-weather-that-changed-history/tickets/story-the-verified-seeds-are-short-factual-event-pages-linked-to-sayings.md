---
id: 2
type: story
title: "The verified seeds are short factual event pages linked to sayings"
parent: epic-weather-that-changed-history
covers: [FR-HIS-01, FR-HIS-02, FR-HIS-03, FR-HIS-04, FR-HIS-05, FR-HIS-06, FR-HIS-08, FR-KG-10, NFR-UX-01, NFR-RIG-01]
related: [RT-10, A-08, A-11]
okrs: []
invariants: [INV-1, INV-2, INV-3, INV-4]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: [1, "2.4"]
refined: true
hitl: false
risk: medium
---

# The verified seeds are short factual event pages linked to sayings

## Description

The seeds confirmed in spike 1, written as events in the graph and shown on their pages through the site build from 2.5.

## Requirements

- **FR-HIS-08 — Seeds written:** The builder shall add each seed confirmed in spike 1 as an event.
- **FR-HIS-01 — Factual:** Each event text shall contain no invented scenes, dialogue or first-person narration.
- **FR-HIS-02 — Dated:** Each event shall record its date and precision.
- **FR-HIS-03 — Climate context:** IF the climate context has no cited source, THEN the event text shall omit it.
- **FR-KG-10 — Climate link:** WHERE a cited source supports it, the event shall link to the climate-period node with that source.
- **FR-HIS-04 — Topic link:** Each event shall share at least one topic with a saying where one fits.
- **FR-HIS-05 — Attestations:** WHERE a first-hand source is cleared, the event shall carry its attestation with the original and Swedish.
- **FR-HIS-06 — Evidence type:** Each event claim shall record its evidence type.
- **NFR-UX-01 — Bite-sized:** Each event text shall stay within about 100 words.
- **NFR-RIG-01 — Uncertainty:** WHERE sources disagree, the event text shall state the uncertainty.

## Invariants & Boundaries

- Binding invariants: INV-1, INV-2, INV-3, INV-4
- Must not change: the event model from 2.4.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-HIS-02 | The 1658 event | Date shown with season precision | Manual page check |
| FR-HIS-03 | An event with an unsourced Little Ice Age claim | Claim absent from text; build check fails on the link | Review plus negative test |
| FR-HIS-04 | Any event | At least one linked saying via topic, or noted absence | Automated query |
| NFR-UX-01 | Any event text | Under about 100 words | Automated word count |

Verify: Open the 1658 Belts event page: a factual text under 100 words, its date and precision, evidence type, sources, and a link to a saying sharing the topic.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-weather-that-changed-history/epic-weather-that-changed-history.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, section 7.2, NFR-UX-01, NFR-RIG-01
