---
id: 2
type: story
title: "English and other-language sayings are in the graph, translated and linked as variants"
parent: epic-sayings-corpus
covers: [FR-CNT-01, FR-CNT-02, FR-CNT-03, FR-CNT-04, FR-CNT-05, NFR-LIC-04, NFR-LANG-02]
related: [RT-02, RT-03, OQ-10, A-02, A-08]
okrs: []
invariants: [INV-2, INV-3, INV-4]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["1.3", 1, 4]
refined: true
hitl: false
risk: medium
---

# English and other-language sayings are in the graph, translated and linked as variants

## Description

English sayings (Inwards, Dunwoody, per spike 1.2) and other-language sayings (per spike 1.3), linked to Swedish sayings as symmetric variants. Sayings with no evidence, or that are false, are fine to record (FR-CNT-02).

## Requirements

- **FR-CNT-01 — Tagged:** Each saying shall carry the language tag of its original language.
- **FR-CNT-02 — No truth filter:** The builder shall record a saying from a cleared source whether or not evidence supports it.
- **FR-CNT-03 — Original shown:** Each non-Swedish saying page shall show the saying in its original language.
- **FR-CNT-03 — Translation:** Each saying in a language other than Swedish or English shall carry a Swedish translation.
- **FR-CNT-03 — Gloss:** WHERE the builder adds a short Swedish gloss to an English saying, the page shall show it.
- **FR-CNT-04 — Variants:** The builder shall link each saying to its known variants with :variantOf.
- **FR-CNT-05 — Several attestations:** A saying shall accept several attestations, ordered by date as a timeline.
- **NFR-LIC-04 — Cleared only:** IF an edition is not cleared in spike 1.2 or 1.3, THEN the builder shall not quote its wording.
- **NFR-LANG-02 — Separate literals:** The original and its translation shall be separate literals on the same node.

## Invariants & Boundaries

- Binding invariants: INV-2, INV-3, INV-4
- Must not change: :variantOf stays symmetric; no direction is asserted.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-CNT-04 | Kyndelsmäss saying and its English, German and French Candlemas variants | Each page lists the others as variants | Manual page check |
| FR-CNT-03 | A German saying | Original shown with Swedish translation | Manual page check |
| FR-CNT-05 | A saying with three attestations | Shown in date order | Automated query |
| NFR-LANG-02 | A translation stored in the same literal as the original | Build check fails | Negative test |

Verify: Open the Kyndelsmäss saying page: the English, German and French Candlemas variants are listed, each in the original with Swedish alongside.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/epic-sayings-corpus.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-CNT-01..05, NFR-LANG-02, OQ-10

## Notes

- Unknown: OQ-10 — who translates non-Swedish sayings (the builder, or an LLM with review), and how a translation's source is recorded.
