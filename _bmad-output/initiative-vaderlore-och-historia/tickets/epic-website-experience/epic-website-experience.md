---
type: epic
title: "Visitors get Dagens ordspråk and a daily history item from a static year schedule, and can explore further"
parent: initiative-vaderlore-och-historia
covers: [E7]
okrs: []
invariants: [INV-1, INV-4, INV-5, INV-7]
sources:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/epic-outline.md
companions: []
after: []
refined: true
risk: medium
---

# Website daily experience

## Description

The daily experience on top of the live site from epic-knowledge-graph-foundation story 5: the accessibility decision, the static year schedule, Dagens ordspråk with click-to-reveal, the daily history item, variants side by side, browsing with the observable filter, and today versus the past.

## Outcome

Kerstin opens the site any day, guesses whether the saying of the day holds, reveals the verdict in one click, and reads a history item for the date, with nothing tracked and nothing piling up while she is away.

## Invariants

- Binding: INV-1, INV-4, INV-5, INV-7 — see the initiative.

## Requirements

- **E7-REQ-01 — Diary notes:** The start page shall show 2-3 of Årstafrun's weather notes for today's calendar date.
- **NFR-ACC-04 — Accessibility target:** The builder shall decide the site's accessibility target and apply it to every page.
- **FR-CNT-10 — Year schedule:** The site shall have content scheduled for every day the content-volume decision supports, up to 365.
- **FR-WEB-01 — Dagens ordspråk:** The start page shall show a saying of the day with a guess and a single click-to-reveal of its verdict.
- **FR-WEB-02 — Daily history item:** The start page shall show a history item matched to today's date at the best available precision.
- **FR-WEB-04 — Explore:** Visitors shall be able to browse sayings and stories beyond the daily items.
- **FR-WEB-05 — Today versus the past:** The site shall compare today's hemma weather with historical values for the same date.
- **FR-DAT-02 — Current weather:** The site shall fetch current weather for the hemma region from SMHI's open data.
- **FR-WEB-06 — Variants side by side:** On prediction days, the site shall show the saying's variants side by side.
- **FR-WEB-07 — Observable filter:** Visitors shall be able to filter sayings to observable ones.
- **FR-TST-04 — Verdict shown:** The reveal shall show the verdict on the four-step scale.
- **FR-TST-05 — Ordagrant and Testbart shown:** The reveal shall link to Ordagrant and Testbart for tested sayings.
- **NFR-UX-01 — Bite-sized:** Each daily item shall be readable at a glance, about 100 words (A-11).
- **NFR-UX-02 — Tolerates absence:** The site shall show no streaks, missed-day counts or backlog.
- **NFR-OPS-01 — Low maintenance:** The site shall run unattended from a schedule set a year ahead and degrade gracefully when the SMHI API fails.
- **NFR-PRIV-01 — No tracking:** The site shall not record guesses or visits beyond server logs.

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved |
| --- | --- | --- | --- | --- |
| 1 | Decide and apply the accessibility target | NFR-ACC-04 | INV-7 | — |
| 2 | Static year schedule, proposed and chosen | FR-CNT-10, FR-WEB-02, NFR-OPS-01, NFR-UX-02 | INV-1 | — |
| 3 | Dagens ordspråk and the daily history item | FR-WEB-01, FR-WEB-02, FR-TST-04, FR-TST-05, NFR-UX-01, NFR-UX-02, NFR-PRIV-01 | INV-1, INV-4, INV-5 | — |
| 4 | Variants side by side on prediction days | FR-WEB-06 | INV-4 | — |
| 5 | Browse and the observable filter | FR-WEB-04, FR-WEB-07 | INV-4 | — |
| 6 | Today versus the past | FR-WEB-05, FR-DAT-02, NFR-OPS-01 | INV-1, INV-2 | — |
| 9 | Årstafrun's diary notes for today's date | E7-REQ-01 | INV-1 | — |

## Done when

- The start page shows a scheduled saying and history item for every day in the chosen schedule.
- The reveal is one click, records nothing, and shows the verdict with a link to Ordagrant/Testbart.
- Every page meets the accessibility target decided in story 1.
- With the SMHI API unreachable, the site still serves every page.

## Boundaries

- Non-goal: a layered reveal or charts in the reveal; recording guesses; streaks or a "while you were away" digest (brief section 6).
- Non-goal: shareable cards, the holiday then-and-now comparison and a home-screen icon (epic-later-ideas).
- Non-goal: mobile-first design (NFR-ACC-03 dropped, decision 2026-12-23).

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/initiative-vaderlore-och-historia.md, section Capabilities
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, section 7.3, section 8

## Notes

- Decision (2026-12-23): OQ-07 answered — the schedule is static; a proposal is made and the builder chooses; a saying that fits the day has top priority.
- Decision (2026-12-23): NFR-ACC-04 is decided in story 1 (builder unsure about WCAG 2.2 AA; A-10).
- Decision (2026-12-23): Today versus the past (FR-WEB-05, FR-DAT-02) sits here as story 6 to keep epic order acyclic.
- Dropped: NFR-ACC-03 — not mobile-first, decision 2026-12-23.
- Decision (2026-12-28): Diary notes are their own story (9), built before story 6; story 6 gains a graph, records, sun times and snow depth.
- Open question: OQ-11 — which ways of browsing the site needs; story 5 waits on it. Owner: the builder.
- Open question: No UX design exists (DESIGN.md / EXPERIENCE.md); without Sally (UX) in a fresh chat, the builder decides layout and states. Owner: the builder.
