---
id: 3
type: story
title: "Kerstin approves the site and the content is locked"
parent: epic-operations-privacy-compliance
covers: []
related: [OQ-08, A-06, A-09, R-11, FR-AGT-10]
okrs: []
invariants: [INV-6]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: [2]
refined: true
hitl: true
risk: medium
---

# Kerstin approves the site and the content is locked

## Description

The gate between P1 and P2 (brief section 4). Kerstin reviews the site and gives explicit approval (A-09); the content is then locked as OQ-08 defines (A-06). People involved: Kerstin (review, approval) and the builder (lock).

## Requirements

- **Gate — Approval:** The builder shall record Kerstin's explicit approval with its date.
- **Gate — Feedback first:** WHEN Kerstin requests changes, the builder shall make them before approval is recorded.
- **Gate — Lock:** WHEN approval is recorded, the builder shall lock the content as defined under OQ-08.

## Invariants & Boundaries

- Binding invariants: INV-6
- Out: building the agent (epic-kerstins-agent starts only after this story).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| Gate | Kerstin's approval | Approval with date recorded in this ticket's Notes | Review |
| Gate | Lock | Lock in place as OQ-08 defines | Review |

Verify: Kerstin's approval is recorded with its date, and the content lock is in place.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-operations-privacy-compliance/epic-operations-privacy-compliance.md, section Done when
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, section 4, A-06, A-09, OQ-08

## Notes

- Unknown: OQ-08 — what exactly "lock the contents" means and how content is changed after the lock.
- Assumption: Timing the review for autumn or winter months (R-11) is the builder's call.
- Before Kerstin's approval, after stories 4.2 and 4.4: re-run the audit checks in tools/audit/ (story 4.6 added sources after the 8.2 audit).
