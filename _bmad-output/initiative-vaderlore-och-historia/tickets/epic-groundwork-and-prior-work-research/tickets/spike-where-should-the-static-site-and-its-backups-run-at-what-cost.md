---
id: 5
type: spike
title: "Where should the static site and its backups run, at what cost?"
parent: epic-groundwork-and-prior-work-research
covers: [RT-13]
related: [NFR-COST-01, NFR-DUR-03, NFR-ACC-02, NFR-OPS-01, OQ-04, OQ-03]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: []
refined: true
hitl: true
risk: low
---

# Where should the static site and its backups run, at what cost?

## Description

P1 is a static site generated from the Turtle files at build time, with no triple store or endpoint. It needs low running cost (NFR-COST-01), off-site backups with a tested restore and no lock-in (NFR-DUR-03). Server logs are fine (OQ-03 answered). Waiting on the answer: 2.5 (first live slice), 8.1 (backups).

**Question for deep recon:** Which static-site hosting options (with build from a git repository) and off-site backup options fit a hobby budget, keep open formats with no lock-in, and need little maintenance; what does each cost per month?

## Approach

1. Run bmad-deep-recon with the question above.
2. Compare at least three hosting options and two backup options.
3. Include custom-domain support, since the domain (OQ-09) is still open.
4. Recommend one combination; the builder decides.

## Acceptance Criteria

1. **Comparison table:** Each option has monthly cost, build-from-git support, lock-in notes and maintenance effort.
   Verify: _bmad-output/initiative-vaderlore-och-historia/research/hosting/
2. **Recorded decision:** The chosen hosting and backup option is written down with its cost.
   Verify: the summary in the research folder.
3. **Owner sign-off:** The builder confirms the choice against the budget.
   Verify: sign-off line in the summary.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-groundwork-and-prior-work-research/epic-groundwork-and-prior-work-research.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, RT-13, NFR-COST-01, NFR-DUR-03

## Notes

- Open question: OQ-04 — the hosting budget; the choice needs it. Owner: the builder.
