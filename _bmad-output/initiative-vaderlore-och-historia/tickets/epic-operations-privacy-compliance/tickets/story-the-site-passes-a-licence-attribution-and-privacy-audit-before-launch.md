---
id: 2
type: story
title: "The site passes a licence, attribution and privacy audit before launch"
parent: epic-operations-privacy-compliance
covers: [NFR-LIC-01, NFR-LIC-02, NFR-LIC-03, NFR-LIC-04, FR-WEB-08, NFR-PRIV-01, NFR-PRIV-02, FR-EXP-02]
related: [A-01, A-02, A-04, R-04]
okrs: []
invariants: [INV-2, INV-3, INV-5]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["7.3"]
refined: true
hitl: true
risk: high
---

# The site passes a licence, attribution and privacy audit before launch

## Description

A checklist audit of the whole site before Kerstin's review. The builder runs it and fixes findings.

## Requirements

- **NFR-LIC-01 — Source and licence:** The audit shall confirm every saying, data series and external verdict page shows source and licence.
- **NFR-LIC-02 — No copying:** The audit shall confirm no text or photo is copied from SMHI or any surveyed site.
- **NFR-LIC-03 — SMHI credit:** The audit shall confirm every SMHI-data page carries the credit and processed statement.
- **NFR-LIC-04 — Editions:** The audit shall confirm every quoted attestation comes from a cleared edition or scan.
- **FR-WEB-08 — Källor:** The audit shall confirm the Källor page lists every source, dataset and licence in the graph.
- **NFR-PRIV-01 — Tracking:** The audit shall confirm no page loads analytics or tracking.
- **NFR-PRIV-02 — Consent:** The audit shall confirm a consent record exists for every place Kerstin is named.
- **FR-EXP-02 — Unnamed without consent:** IF no consent record exists, THEN the builder shall remove Kerstin's name before launch.

## Invariants & Boundaries

- Binding invariants: INV-2, INV-3, INV-5

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| NFR-LIC-01 | Automated scan of all pages | Zero pages missing source or licence | Automated check |
| FR-WEB-08 | Compare Källor with graph sources | No source missing | Automated diff |
| NFR-PRIV-01 | Network inspection of start page | No tracking requests | Manual check |

Verify: The audit checklist is complete with zero open findings, saved beside this ticket.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-operations-privacy-compliance/epic-operations-privacy-compliance.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, section 8 (Attribution and licensing, Privacy), section 10

## Notes

- High risk: a second person (Kerstin or another reader) spot-checks five pages (beyond the criteria).
