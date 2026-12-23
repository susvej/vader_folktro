---
id: 1
type: story
title: "Swedish sayings are in the graph with attestations, day names, observable flag and class"
parent: epic-sayings-corpus
covers: [FR-CNT-01, FR-CNT-02, FR-CNT-05, FR-CNT-06, FR-CNT-07, FR-TST-06, NFR-LIC-04, NFR-LANG-02, NFR-UX-01]
related: [RT-03, RT-12, A-08, A-11]
okrs: []
invariants: [INV-1, INV-2, INV-3]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["1.2", "2.3"]
refined: true
hitl: false
risk: medium
---

# Swedish sayings are in the graph with attestations, day names, observable flag and class

## Description

The Swedish corpus from the sources cleared in spike 1.2. **Story note (builder's decision):** sayings with no evidence, or that are false, are perfectly fine to record (FR-CNT-02).

## Requirements

- **FR-CNT-01 — Swedish tagged:** Each Swedish saying shall carry the language tag sv.
- **FR-CNT-02 — No truth filter:** The builder shall record a saying from a cleared source whether or not evidence supports it.
- **FR-CNT-05 — Attestation:** Each saying shall link to at least one attestation with source, edition, locator, date and original wording.
- **FR-CNT-05 — Scan link:** WHERE a scan exists, the attestation shall link to it.
- **FR-CNT-07 — Day name:** Each calendar-day saying shall record the old Swedish day name and the modern date.
- **FR-CNT-06 — Observable:** Each saying shall record observable true or false.
- **FR-TST-06 — Class:** Each saying shall record one testability class.
- **NFR-LIC-04 — Cleared only:** IF an attestation cites an edition not cleared in spike 1.2, THEN the builder shall not quote its wording.
- **NFR-LANG-02 — Tagged:** Each original wording shall be a literal with its language tag.
- **NFR-UX-01 — Bite-sized:** Each saying's Swedish explanation shall stay within about 100 words (A-11).

## Invariants & Boundaries

- Binding invariants: INV-1, INV-2, INV-3
- Must not change: the model from epic-knowledge-graph-foundation.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-CNT-07 | Sjusovardagen saying | Page shows "Sjusovardagen" and 27 juli | Manual page check |
| FR-CNT-02 | A saying known to be false | Recorded and published like any other | Review of the graph |
| FR-CNT-05 | Any saying | At least one attestation with locator | Automated query |
| FR-TST-06 | Any saying without a class | Build check fails | Negative test |

Verify: Open the Kyndelsmäss saying's page: it shows the old day name, the modern date, an attestation with its source and edition, the observable flag and the testability class.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/epic-sayings-corpus.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, section 7.1, FR-TST-06, NFR-LIC-04

## Notes

- Assumption: LLM tools may help with transcription and drafting, always with human review and word-for-word quotes from stored sources (A-08).
