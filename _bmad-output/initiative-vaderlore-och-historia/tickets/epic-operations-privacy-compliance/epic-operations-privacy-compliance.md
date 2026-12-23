---
type: epic
title: "Content is backed up and restorable, the launch audit passes, and Kerstin approves the site so the content is locked"
parent: initiative-vaderlore-och-historia
covers: [E8]
okrs: []
invariants: [INV-2, INV-3, INV-5, INV-6]
sources:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/epic-outline.md
companions: []
after: []
refined: true
risk: high
---

# Operations, privacy and compliance

## Description

Backups and a tested restore, the pre-launch licence, attribution and privacy audit, and the gate: Kerstin reviews and approves, and the content is locked. Hosting and the first deploy live in epic-knowledge-graph-foundation story 5; the schedule a year ahead in epic-website-experience story 2.

## Outcome

The builder can lose the hosting or the laptop and restore the site, launches with every licence and credit in order, and P2 starts on locked content.

## Invariants

- Binding: INV-2, INV-3, INV-5, INV-6 — see the initiative.

## Requirements

- **NFR-DUR-01 — Git master:** The git repository shall remain the master copy, with a remote copy off the builder's machine.
- **NFR-DUR-03 — Backups and restore:** The builder shall run automated off-site backups and a tested restore procedure in open formats.
- **NFR-OPS-01 — Unattended:** The site shall keep serving without builder action for the scheduled year.
- **NFR-LIC-01 — Source and licence audit:** Every saying, data series and external verdict on the site shall show its source and licence.
- **NFR-LIC-02 — No copying audit:** The site shall contain no copied text or photos from SMHI or other sites.
- **NFR-LIC-03 — SMHI credit audit:** Every page using SMHI data shall carry the credit and the processed statement.
- **NFR-LIC-04 — Edition audit:** Every quoted attestation shall come from a cleared edition or scan.
- **FR-WEB-08 — Källor complete:** The Om sajten / Källor page shall list every source, dataset and licence in the graph.
- **NFR-PRIV-01 — No tracking audit:** The site shall load no analytics or tracking.
- **NFR-PRIV-02 — Consent audit:** IF Kerstin is named anywhere, THEN her consent record shall exist.
- **FR-EXP-02 — Consent before naming:** The site shall name Kerstin only with her documented consent.

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved |
| --- | --- | --- | --- | --- |
| 1 | Off-site backups and a tested restore | NFR-DUR-01, NFR-DUR-03, NFR-OPS-01 | INV-6 | — |
| 2 | Pre-launch licence, attribution and privacy audit | NFR-LIC-01, NFR-LIC-02, NFR-LIC-03, NFR-LIC-04, FR-WEB-08, NFR-PRIV-01, NFR-PRIV-02, FR-EXP-02 | INV-2, INV-3, INV-5 | — |
| 3 | The gate: Kerstin approves and the content is locked | — (brief section 4) | INV-6 | — |

## Done when

- A restore from the off-site backup to a clean machine rebuilds the live site.
- The audit checklist passes with zero open findings.
- Kerstin's approval is recorded and the content lock is in place.

## Boundaries

- Non-goal: hosting choice and first deploy (epic-groundwork-and-prior-work-research story 5, epic-knowledge-graph-foundation story 5).
- Non-goal: the agent's nightly export (NFR-DUR-02) and spending cap (NFR-SEC-01), both P2.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/initiative-vaderlore-och-historia.md, section Capabilities
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, sections 4, 8

## Notes

- Decision (2026-12-23): The gate is story 3 at the end of P1.
- Decision (2026-12-23): Backups (story 1) start as soon as the site is live, not at the end.
- Open question: OQ-08 — what "lock the contents" means and how content changes after the lock; story 3 waits on it. Owner: the builder.
