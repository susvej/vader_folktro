---
id: 6
type: story
title: "Every saying has a verdict or a recorded no-prior-work outcome"
parent: epic-testing-and-verdicts
covers: [FR-TST-01, FR-TST-02, FR-TST-05, NFR-RIG-01]
okrs: []
invariants: [INV-1, INV-3, INV-4]
context: [_bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/tickets/story-each-saying-shows-its-prior-work-verdicts-and-our-verdict-with-ordagrant-and-testbart-plan.md]
after: [1, "3.8"]
refined: false
hitl: true
risk: high
---

# Every saying has a verdict or a recorded no-prior-work outcome

## Description

Story 1 gave 78 sayings external verdicts and our verdict. The epic is done only when every saying in the corpus has at least one verdict or a recorded "no prior work found, not testable" outcome; 12,434 sayings have neither. Since stories 3.5 and 3.8, most sayings sit in motifs and families, so much of this can be reached through what is already known instead of judging each saying again. This story covers the rest of the corpus, cheapest step first, and records an outcome for every saying.

## Requirements

- **FR-TST-01 — Outcome for every saying:** Every saying shall have at least one verdict or a recorded outcome "no prior work found", with its testability class.
- **FR-TST-01 — Through the motif:** WHERE a saying shares a prediction motif with an assessed saying, the saying shall show that assessment as its prior work, marked as reached through the motif, without a new judgement. Image and advice motifs, and parent motifs from story 3.8, shall not pass assessments on.
- **FR-TST-01 — More external matches:** The builder shall look for further sayings that the external verdicts of spike 1.1 cover in other wordings or languages.
- **FR-TST-05 — Our verdict where chosen:** For sayings the owner chooses (the year schedule first), our verdict shall be drafted with Ordagrant and Testbart.
- **FR-TST-02 — A person confirms:** Every new verdict and every new external match shall be confirmed by a person before it is published as such; drafts are marked as not reviewed.
- **NFR-RIG-01 — Uncertainty:** Every new verdict of ours shall state its uncertainty.
- **FR-TST-01 — Report:** The build shall report, per language, how many sayings have a verdict, an assessment through their motif, or a no-prior-work outcome.

## Invariants & Boundaries

- Binding invariants: `INV-1` (cited), `INV-3` (attribution), `INV-4` (Swedish)
- Must not change: the 78 sayings' verdicts from story 1, except where a person corrects them.
- Must not change: saying texts, motifs and families.
- Boundary: no new statistical tests (story 4); no test recipes (story 2); no anecdotes (story 5).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| Outcome for every saying | The full graph | 0 sayings without a verdict, an assessment through a motif, or a no-prior-work outcome | Automated count |
| Through the motif | A saying in the Anders motif without its own verdict | Its page shows the motif mate's verdict as prior work, marked as through the motif | Manual page check |
| Not through images or families | A saying in an image motif or a story 3.8 family | No assessment passed on | Automated query |
| Person confirms | Any new verdict or match | Has a reviewer, or is marked as not reviewed and not shown as confirmed | Build check |
| Report | A full build | Counts per language | CLI output |

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/epic-testing-and-verdicts.md, section Done when
- story 1 — the verdict model, the mapping in `research/similar-work/verdicts-mapped.jsonl` and the 20 external records with no matching saying
- story 3.8 — families, which must not pass assessments on

## Notes

- Decision (2026-12-26): The owner asked for this story as the verdict follow-up after story 1; it waits for story 3.8 so that it works from the final motifs and families.
- Decision (2026-12-26): Following `CLAUDE.md`, the options and their quality risks are shown to the owner before the plan is approved. Proposed method:
  1. Script, free and exact: passing assessments through prediction motifs (the site already shows "a variant has been assessed"), and the no-prior-work outcome for every saying left. Low risk.
  2. Local `bge-m3`, free: finding sayings close to the 78 assessed ones and to the 20 external records with no matching saying. It only proposes.
  3. Gemini: judging those proposals and drafting our verdicts for the chosen sayings. Medium risk, so a person confirms each one (FR-TST-02).
  4. Claude: checks a sample, and drafts the verdicts that need research.
- Open question: whether a saying reached through its motif gets its own recorded outcome in the graph, or the site only reads it through the motif. The builder proposes; the owner decides.
- Open question: how many sayings get our own verdict beyond the year schedule. The owner decides after seeing the counts.
- Related: deferred work names a verdict proposal for u11296 and eight sayings whose wording needs context; story 3.9 covers the explanations.
