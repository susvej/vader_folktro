---
type: epic
title: "Swedish, English and other-language sayings are in the graph with attestations, variants, day names and testability class"
parent: initiative-vaderlore-och-historia
covers: [E3]
okrs: []
invariants: [INV-1, INV-2, INV-3, INV-4]
sources:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/epic-outline.md
companions: []
after: []
refined: true
risk: medium
---

# Corpus of sayings

## Description

Collecting the sayings from the vetted sources (spikes 1.2, 1.3) into the graph: language, attestations, translations, variant links, old day names, observable flag and testability class. **Story note (builder's decision):** sayings with no evidence, or that are false, are perfectly fine to record; gathering never filters by truth (FR-CNT-02).

## Outcome

The builder finds every collected saying in the graph, in its original language with Swedish alongside, linked to its variants and first-hand sources.

## Invariants

- Binding: INV-1, INV-2, INV-3, INV-4 — see the initiative.

## Requirements

- **FR-CNT-01 — Multilingual sayings:** The corpus shall hold sayings in Swedish, English and other languages, each with its language tag.
- **FR-CNT-02 — No truth filter:** The builder shall record sayings regardless of evidence or truth.
- **FR-CNT-03 — Original plus Swedish:** Non-Swedish sayings shall appear in the original language, with a Swedish translation for languages other than English.
- **FR-CNT-04 — Variant links:** The corpus shall link each saying to its known variants within and across languages.
- **FR-CNT-05 — Attestations:** Each saying shall have at least one first-hand attestation, and may have several across time.
- **FR-CNT-06 — Observable:** Each saying shall be marked observable or not observable.
- **FR-CNT-07 — Old day names:** Each calendar-day saying shall show the old Swedish day name beside the modern date.
- **FR-CNT-09 — How did it travel:** WHERE evidence allows within the time box, a widespread saying shall carry a likely route and oldest attestation per language, flagged as hypothesis.
- **FR-TST-06 — Class assigned:** Each saying shall be assigned one testability class.
- **NFR-LIC-04 — Edition rights:** The builder shall quote only from editions and scans cleared in spike 1.2 or 1.3.
- **NFR-LANG-02 — Tagged text:** Every original wording and translation shall be a separate literal with its language tag.
- **NFR-UX-01 — Bite-sized:** Each saying's explanation text shall stay within the bite-size rule (A-11: about 100 words).

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved |
| --- | --- | --- | --- | --- |
| 1 | Swedish sayings with attestations and day names | FR-CNT-01, FR-CNT-02, FR-CNT-05, FR-CNT-06, FR-CNT-07, FR-TST-06, NFR-LIC-04, NFR-LANG-02, NFR-UX-01 | INV-1, INV-2, INV-3 | — |
| 2 | English and other-language sayings, translations and variants | FR-CNT-01, FR-CNT-02, FR-CNT-03, FR-CNT-04, FR-CNT-05, NFR-LIC-04, NFR-LANG-02 | INV-2, INV-3, INV-4 | — |
| 3 | How did it travel? (time-boxed) | FR-CNT-09 | INV-1 | — |
| 7 | Sayings frozen as a static data source | NFR-DUR-01 | INV-4, INV-6 | — |
| 8 | Parent motifs gather sayings that share an idea, such as rain in sunshine | FR-CNT-04 | INV-4, INV-6 | — |
| 9 | Sayings that are hard to understand carry a short explanation | NFR-UX-01 | INV-1, INV-4, INV-6 | — |

## Done when

- Every saying from the cleared sources chosen for P1 is in the graph and passes the build check.
- Every non-English foreign saying has a Swedish translation; every saying has at least one attestation.
- Every saying has an observable flag and a testability class.
- Calendar-day sayings show the old day name on their pages.

## Boundaries

- Non-goal: verdicts and tests (epic-testing-and-verdicts), including "spread everywhere, yet not true" (FR-CNT-08).
- Non-goal: the year schedule (epic-website-experience story 2).
- Non-goal: the directional :derivedFrom (epic-later-ideas).

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/initiative-vaderlore-och-historia.md, section Capabilities
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, section 7.1

## Notes

- Decision (2026-12-23): Builder's story note — sayings with no evidence, or that are false, are fine to record (FR-CNT-02).
- Decision (2026-12-23): FR-CNT-09 is one time-boxed, low-investment story here.
- Decision (2026-12-23): FR-CNT-08 moved to epic-testing-and-verdicts story 5, since it needs verdicts.
- Open question: OQ-10 — who translates non-Swedish sayings, and how a translation's source is recorded; story 2 waits on it. Owner: the builder.
