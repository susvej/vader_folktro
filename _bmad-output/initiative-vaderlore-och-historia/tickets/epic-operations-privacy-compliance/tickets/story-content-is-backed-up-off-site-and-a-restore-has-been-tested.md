---
id: 1
type: story
title: "Content is backed up off-site and a restore has been tested"
parent: epic-operations-privacy-compliance
covers: [NFR-DUR-01, NFR-DUR-03, NFR-OPS-01]
related: [RT-13, R-07]
okrs: []
invariants: [INV-6]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["1.5", "2.5"]
refined: true
hitl: false
risk: high
---

# Content is backed up off-site and a restore has been tested

## Description

Durability from the day the site is live, using the backup option chosen in spike 1.5.

## Requirements

- **NFR-DUR-01 — Remote master:** The git repository shall have a remote copy off the builder's machine.
- **NFR-DUR-03 — Automated backup:** The backup shall run automatically to an off-site location.
- **NFR-DUR-03 — Open formats:** The backup shall hold only open formats: Turtle/TriG, the site source and derived files.
- **NFR-DUR-03 — Tested restore:** The builder shall document and rehearse a restore to a clean machine.
- **NFR-DUR-03 — Backup failure:** IF a backup run fails, THEN the builder shall receive a notification.
- **NFR-OPS-01 — Unattended:** The site shall keep serving the schedule without builder action.

## Invariants & Boundaries

- Binding invariants: INV-6

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| NFR-DUR-03 | Restore on a clean machine | Rebuilt site matches the live site | Manual rehearsal |
| NFR-DUR-03 | Backup target unreachable | Builder notified | Negative test |

Verify: Restore the latest backup on a clean machine and rebuild; the result matches the live site.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-operations-privacy-compliance/epic-operations-privacy-compliance.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, NFR-DUR-01, NFR-DUR-03, NFR-OPS-01

## Notes

- High risk: re-run the restore rehearsal once more before the gate (beyond the criteria).
- Assumption: Backup-failure notification by email; the brief does not say how.
