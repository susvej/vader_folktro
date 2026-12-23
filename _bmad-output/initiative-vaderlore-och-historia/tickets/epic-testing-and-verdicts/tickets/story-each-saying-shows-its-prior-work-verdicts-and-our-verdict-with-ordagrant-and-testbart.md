---
id: 1
type: story
title: "Each saying shows its prior-work verdicts and our verdict, with Ordagrant and Testbart"
parent: epic-testing-and-verdicts
covers: [FR-TST-01, FR-TST-02, FR-TST-03, FR-TST-04, FR-TST-05, FR-TST-09, FR-TST-11, FR-TST-12, NFR-RIG-01, NFR-LIC-02]
related: [RT-01, A-08, R-02, R-12]
okrs: []
invariants: [INV-1, INV-2, INV-3, INV-4]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["1.1", "3.1"]
refined: true
hitl: true
risk: high
---

# Each saying shows its prior-work verdicts and our verdict, with Ordagrant and Testbart

## Description

Prior work first, per saying, building on spike 1.1. A person confirms each tier (the builder or Kerstin). **Story note (builder's decision):** sayings are not tested word for word; every tested saying shows Ordagrant against Testbart.

## Requirements

- **FR-TST-01 — Search first:** WHEN a saying is taken up, the builder shall search prior work before any own test.
- **FR-TST-01 — External verdict:** The builder shall record each finding with source, tier, date accessed, and whether it cites data.
- **FR-TST-02 — Tier confirmed:** An LLM may propose a tier; the builder or Kerstin shall confirm it with a reason.
- **FR-TST-03 — Prior work suffices:** WHERE a credible external verdict exists, the builder shall be able to base our verdict on it.
- **FR-TST-04 — Scale:** Our verdict shall take one of the four scale values.
- **FR-TST-05 — Ordagrant and Testbart shown:** Each tested saying page shall show the Ordagrant claim and the Testbart claim.
- **FR-TST-05 — Not word for word:** Each tested saying page shall state that sayings are not tested word for word.
- **FR-TST-09 — Conditions:** WHERE a verdict holds only under conditions, the page shall show them.
- **FR-TST-11 — All verdicts shown:** The saying page shall list every verdict with attribution, basis and date.
- **FR-TST-12 — SMHI cited:** WHERE SMHI tested the saying, the page shall show our analysis first, then cite and link SMHI's with page title and date.
- **FR-TST-12 — Agreement:** The page shall note whether we agree with the external verdict.
- **NFR-LIC-02 — No copying:** The page shall contain no text or photos copied from the external source.
- **NFR-RIG-01 — Uncertainty:** Each verdict shall state its basis and uncertainty.

## Invariants & Boundaries

- Binding invariants: INV-1, INV-2, INV-3, INV-4
- Out: an elaborate SMHI comparison view (brief section 6).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-TST-12 | "Om Anders slaskar skall julen braska" | Our analysis, then "källa: SMHI" with title, date and link | Manual page check |
| FR-TST-05 | Any tested saying | Ordagrant and Testbart both shown, with the not-word-for-word statement | Manual page check |
| FR-TST-02 | External verdict without confirmer | Build check fails | Negative test |
| NFR-LIC-02 | Compare page text with the SMHI page | No copied sentences | Manual review |

Verify: The red-sky saying page shows the Library of Congress verdict as T2, cited and linked, our verdict with a season condition if any, and Ordagrant versus Testbart.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/epic-testing-and-verdicts.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, section 7.4, section 10

## Notes

- Decision (2026-12-23): The builder or Kerstin confirms tiers; this is the hitl step.
