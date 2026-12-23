---
id: 3
type: story
title: "Kerstin's corrections are recorded as attributed verdicts, with her consent"
parent: epic-testing-and-verdicts
covers: [FR-EXP-01, FR-EXP-02, NFR-PRIV-02]
related: [A-04, FR-WEB-09]
okrs: []
invariants: [INV-1, INV-2]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["2.3"]
refined: true
hitl: true
risk: medium
---

# Kerstin's corrections are recorded as attributed verdicts, with her consent

## Description

Kerstin gives documented consent to be named (A-04); then each correction she emails is recorded in the graph as a quote or verdict attributed to her. People involved: Kerstin (consent, corrections) and the builder (recording).

## Requirements

- **NFR-PRIV-02 — Consent stored:** The builder shall store Kerstin's documented consent before publishing her name.
- **FR-EXP-02 — No consent:** IF no consent record exists, THEN the site shall show her correction without her name.
- **FR-EXP-01 — Recorded:** WHEN Kerstin sends a correction, the builder shall record it as a quote or verdict attributed to her.
- **FR-EXP-01 — Provenance:** Each recorded correction shall carry its date and the email as provenance.

## Invariants & Boundaries

- Binding invariants: INV-1, INV-2
- Out: any web form for corrections; the email link (2.5) is the channel.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-EXP-01 | Kerstin emails a correction | Saying page shows it attributed to Kerstin with date | Manual page check |
| FR-EXP-02 | Consent record removed | Her name disappears from the page on rebuild | Negative test |

Verify: A real correction from Kerstin appears on the saying page attributed to her, and the consent record is on file.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/epic-testing-and-verdicts.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, section 7.5, NFR-PRIV-02, A-04
