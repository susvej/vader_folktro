---
title: 'How far have others already tested weather sayings?'
type: chore
ticket: '1'
created: '2026-12-25'
status: built
baseline_revision: '32a926c64c2e53718c6a4cefd7adfe59de53b96b'
route: oneshot
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** RT-01, INV-3

**Problem:** The RT-01 deep recon (2026-12-23) is done and the builder has signed it off, but the spike has no plan file and was never closed. survey-table.md still says "tiers proposed, awaiting confirmation". In verdict-table.md, 43 rows in sections D–F give a free-text basis ("physics", "principles jury") instead of the data / citation / assertion value AC2 asks for.

**Approach:** Close the spike out without new research (builder's decision, 2026-12-25): bring the stale status text up to date, map each free-text basis onto the table's own three-value legend (keeping the detail after a colon), check all five acceptance criteria against the files, and add one ticket note.

</frozen-after-approval>

## Implementation Notes

Oneshot: the edits are text corrections in two research files plus this plan and one ticket note, well under 100 lines. Work happens in the worktree `../Kerstin-spike-1-1` on `spike/1-1-prior-testing`; files that story 3.2 or other sessions own are not touched.

How the basis values are mapped, following the legend in verdict-table.md and the wording in section B:
- Physics, optics, reasoning, a jury of physical principles, compiling, an observer's experience or assessment → `assertion: <detail>` (the legend says an assertion "states the verdict, perhaps with a physical explanation, but shows no evidence").
- Garriott's station tallies (station named, observers' own counts, no n) → `data (weak): <detail>`, which matches the table's own summary line ("apart from some rough Weather Bureau station tallies"). Changed after review; the first pass had `assertion with figure`.
- Humphreys on the moon → `citation (vague): unnamed observation records`, as in G1 and N4 and as the survey says ("observation records cited once"). Changed after review.
- Rows that give no verdict (E19 BoM, Garriott's red-sky listing) → `none (no verdict)`, now defined in the legend.

Done 2026-12-25:
- verdict-table.md: 46 basis cells rewritten as mapped above (the first pass missed E16 line 159 and E17 line 160; line 195 now puts `citation` first). A `none` entry was added to the legend, and the "What the table shows" count now covers sections C to F. No verdict cell was changed.
- summary.md: two stale "proposed tiers" lines updated. The sign-off line was left as signed.
- survey-table.md also says that G4's conditional drop to T2 still stands.
- survey-table.md: frontmatter status, the "Confirmed by" sentence, and the three tier-count lines now say "confirmed". The tiers themselves are unchanged (the 12a8e45 diff only filled in the Confirmed by column).
- Ticket note: added to the ticket's Notes by hand on the builder's request, because `tickets.py note` refuses a ticket that has a plan.
- Still open owner actions from summary.md (outside this spike's acceptance criteria): get a library copy of Malberg; search LIBRIS for Nyberg.

## Review Triage Log

Quick review, pass 1 (high 0 / medium 3 / low 5 / false 1 / maybe-false 0):
- medium, patched: E16 line 159 was missed; its "physics, no data" passed only because the check matched "data" anywhere in the cell.
- medium, patched: the check could pass a non-conforming cell; it is now anchored on the leading value.
- medium, patched: the Humphreys moon row was mis-mapped (the survey says the records were cited). It is now `citation (vague)`, and the precedent cited in the plan is corrected.
- low, patched: the Garriott tallies contradicted the table's summary line. They are now `data (weak)`.
- low, patched: `none` was not in the legend and was written two ways. It is now defined and the two cells match.
- low, patched: the "What the table shows" count said sections C and D only.
- low, patched: summary.md still said "proposed tiers"; survey-table.md now notes that G4's condition stands.
- low, rejected: cells mixing "assertion + physics" and "assertion: physics", and the "Proposed tier" header and the "builder decides" wording on N1/E17. Every cell now leads with its legend value, and the header records how tiers were proposed. Cosmetic only.
- resolved by the builder (2026-12-25): the ticket note was added. tickets.py note refused because the ticket has a plan, so the line was appended to the ticket's Notes by hand, at the builder's request.
- false: "lenses_ran and status are wrong". `quick` was launched, and the status stays in-progress until finalize.

## Verification

**Commands:**
- awk check over verdict-table.md: every row's basis starts with data, citation, assertion or none (an anchored match), plus an Accessed date → expected: only line 56 ("second-hand assertion, no method", an older section-B row that is fine), all others pass. Result: 149 rows, 1 known.
- Tier count in survey-table.md → expected: T1 16, T2 7, T3 20, and all 43 rows have a Confirmed by value.

**Manual checks:**
- AC1–AC5 of the spike ticket each point to an existing file or line (survey table, verdict table, build-on columns, summary.md linked from the ticket Notes, sign-off line in summary.md).
