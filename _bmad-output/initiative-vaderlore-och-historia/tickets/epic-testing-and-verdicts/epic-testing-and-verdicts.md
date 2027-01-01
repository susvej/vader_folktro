---
type: epic
title: "Each saying carries attributed verdicts from prior work, our own tests or observation, with Ordagrant and Testbart shown"
parent: initiative-vaderlore-och-historia
covers: [E4]
okrs: []
invariants: [INV-1, INV-2, INV-3, INV-4]
sources:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/epic-outline.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/ideas.md
companions: []
after: []
refined: true
risk: high
---

# Testing and verdicts

## Description

Prior work first, then our own tests, recipes or observation protocols; Kerstin's corrections recorded as attributed verdicts. **Story note (builder's decision):** when tests are added to claims, state that sayings are not tested word for word — each shows Ordagrant against Testbart (FR-TST-05).

## Outcome

Kerstin sees, for each saying, a verdict on the four-step scale with what exactly was tested and on what basis, and can dispute it.

## Invariants

- Binding: INV-1, INV-2, INV-3, INV-4 — see the initiative.

## Requirements

- **FR-TST-01 — Prior work first:** WHEN a saying is tested, the builder shall first search prior work and record findings as external verdicts.
- **FR-TST-02 — Tiers confirmed:** Each external verdict shall carry a person-confirmed T1–T3 tier, never inferred from the URL alone.
- **FR-TST-03 — Prior work can suffice:** WHERE a credible external verdict exists, the builder may base our verdict on it without an own test.
- **FR-TST-04 — Scale:** Each verdict shall use one of the four scale values.
- **FR-TST-05 — Not word for word:** Each tested saying page shall show Ordagrant and Testbart, stating that sayings are not tested word for word.
- **FR-TST-06 — Observation class:** Each class-2 saying shall carry an observation protocol.
- **FR-TST-07 — Own tests:** The builder shall run a handful of statistical tests on historical series, documented with method and provenance.
- **FR-TST-08 — Recipes and protocols:** Testable sayings shall carry a test recipe or an observation protocol with season and age feasibility.
- **FR-TST-09 — Conditions:** A verdict may carry conditions such as season or wind direction.
- **FR-TST-11 — Attributed verdicts:** Each saying page shall show every verdict with its attribution, basis and date.
- **FR-TST-12 — Cite SMHI:** WHERE SMHI or another site tested a saying, the page shall show our analysis, then cite and link theirs, noting agreement.
- **FR-EXP-01 — Kerstin's corrections:** WHEN Kerstin sends a correction, the builder shall record it as a quote or verdict attributed to Kerstin with provenance.
- **FR-EXP-02 — Consent:** IF Kerstin's documented consent is absent, THEN the site shall not name her as a source.
- **FR-CNT-08 — Spread but untrue:** The site shall present sayings found in many languages without evidence as a "spread everywhere, yet not true" story type.
- **NFR-RIG-01 — Rigour:** Each verdict shall state its method and uncertainty.
- **NFR-LIC-02 — Build on, don't copy:** External verdicts shall be cited and linked, never copied.
- **NFR-PRIV-02 — GDPR:** The builder shall store Kerstin's consent record before her name is published.

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved |
| --- | --- | --- | --- | --- |
| 1 | Prior work per saying, external verdicts, verdicts with Ordagrant/Testbart | FR-TST-01, FR-TST-02, FR-TST-03, FR-TST-04, FR-TST-05, FR-TST-09, FR-TST-11, FR-TST-12, NFR-RIG-01, NFR-LIC-02 | INV-1, INV-2, INV-3, INV-4 | — |
| 2 | Test recipes and observation protocols | FR-TST-06, FR-TST-08 | INV-1 | — |
| 3 | Kerstin's corrections with consent | FR-EXP-01, FR-EXP-02, NFR-PRIV-02 | INV-1, INV-2 | — |
| 4 | A handful of our own statistical tests | FR-TST-05, FR-TST-07, FR-TST-09, NFR-RIG-01 | INV-1, INV-2 | — |
| 5 | Spread everywhere, yet not true | FR-CNT-08 | INV-1 | — |
| 6 | Every saying has a verdict or a recorded no-prior-work outcome | FR-TST-01, FR-TST-02, FR-TST-05, NFR-RIG-01 | INV-1, INV-3, INV-4 | — |
| 7 | The testable January sayings tested | FR-TST-05, FR-TST-07, FR-TST-09, NFR-RIG-01, NFR-LIC-02 | INV-1, INV-2 | — |
| 8 | The testable February sayings tested | FR-TST-05, FR-TST-07, FR-TST-09, NFR-RIG-01, NFR-LIC-02 | INV-1, INV-2 | — |
| 9 | The testable March sayings tested | FR-TST-05, FR-TST-07, FR-TST-09, NFR-RIG-01, NFR-LIC-02 | INV-1, INV-2 | — |

## Done when

- Every saying in the corpus has at least one verdict or a recorded "no prior work found, not testable" outcome.
- Every tested saying page shows Ordagrant and Testbart.
- Every external verdict is cited and linked with a confirmed tier.
- Kerstin's consent is on file before any correction names her.

## Boundaries

- Non-goal: an elaborate comparison view against SMHI's verdicts (brief section 6).
- Non-goal: "held better then than now" (FR-TST-10), in epic-later-ideas.
- Non-goal: recording scout activity results (brief section 6).

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/initiative-vaderlore-och-historia.md, section Capabilities
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, sections 7.4, 7.5

## Notes

- Decision (2026-12-23): Builder's story note — when tests are added to claims, state that sayings are not tested word for word (Ordagrant vs Testbart, FR-TST-05).
- Decision (2026-12-23): FR-CNT-08 ("spread everywhere, yet not true") sits here as story 5, since it needs verdicts.
- Decision (2026-12-23): Story 3 (corrections) does not wait on the site; corrections arrive by email.
- Decision (2027-01-01): stories 8 and 9 test the scheduled February and March sayings, February first, as story 7 did January.
- Open question: OQ-05 — which handful of sayings get our own statistical tests; story 4 opens with a proposal the builder chooses from. Owner: the builder.
