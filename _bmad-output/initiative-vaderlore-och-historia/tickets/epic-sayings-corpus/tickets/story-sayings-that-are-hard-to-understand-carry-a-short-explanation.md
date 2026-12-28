---
id: 9
type: story
title: "Sayings that are hard to understand carry a short explanation"
parent: epic-sayings-corpus
covers: [NFR-UX-01]
okrs: []
invariants: [INV-1, INV-4, INV-6]
context: [_bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-sayings-that-share-an-idea-are-gathered-under-parent-motifs-such-as-rain-in-sunshine.md]
after: [8, "7.2"]
refined: false
hitl: true
risk: medium
---

# Sayings that are hard to understand carry a short explanation

## Description

Some sayings mean nothing to a reader today without context. "När soln skiner då det regnar, så kommer en sjöman hem" predicts no weather; it is one of many folk explanations of rain in sunshine, and nothing on its page says so. Story 8 gives many such sayings a family that explains them. This story finds the sayings that are still hard to understand, starting with those visitors will see, and gives each a short Swedish explanation within the bite-size rule (NFR-UX-01, about 100 words).

## Requirements

- **NFR-UX-01 — Find candidates:** The builder shall flag candidate sayings from signals already in the data: testability class not-testable, members of image or advice motifs, the figurative flag, and extraction notes that call the meaning uncertain.
- **NFR-UX-01 — Judge clarity:** For every candidate, and for every saying in the year schedule, a model shall rate whether a Swedish reader today understands what the saying means: clear, partly or unclear, with what is missing.
- **NFR-UX-01 — Shown first:** The sayings of the year schedule (epic 7 story 2) rated partly or unclear shall get an explanation first; others follow as far as the owner decides.
- **NFR-UX-01 — Family first:** IF a saying's parent motif or motif label from story 8 already explains it, THEN it shall not get its own explanation.
- **NFR-UX-01 — Explanation:** Each explanation shall be in Swedish, at most about 100 words, say what the saying means and why people said it, and cite its basis.
- **INV-1 — Basis:** An explanation shall build on the source page around the saying or on a cited reference; WHERE neither explains the saying, the text shall say that it is an interpretation.
- **NFR-UX-01 — Page:** WHEN a saying has an explanation, its page shall show it below the saying.
- **NFR-UX-01 — Who wrote it:** The graph shall record who wrote each explanation and whether a person has checked it.

## Invariants & Boundaries

- Binding invariants: `INV-1` (cited), `INV-4` (Swedish), `INV-6` (git is master)
- Must not change: saying texts, translations, motifs and verdicts; an explanation is added beside them.
- Boundary: an explanation says what a saying means, not whether it is true; truth stays with the verdicts (epic 4).
- Boundary: no explanation for every saying by default; only those rated partly or unclear and chosen by the owner.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| Find candidates | The full graph | A list of candidates with the signals that flagged each | Script output |
| Judge clarity | Candidates and schedule sayings | Each rated clear, partly or unclear, with what is missing | Digest file count equals input count |
| Family first | A saying whose story 8 parent explains it | No own explanation | Automated query |
| Interpretation marked | The sailor saying, if its source gives no explanation | The text says it is an interpretation | Manual page check |
| Bite size | Every explanation | At most about 100 words, @sv | Build check |
| Owner sample | About 10 explanations | Owner approves or corrects them | Owner review |

Verify: Open the sailor saying's page: it shows its rain-in-sunshine family and, if still needed, a short explanation marked as interpretation.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/epic-sayings-corpus.md, section Requirements (NFR-UX-01)
- story 8 — parent motifs, which explain many sayings without their own text
- epic 7 story 2 — the year schedule, which decides which sayings are shown

## Notes

- Decision (2026-12-26): The owner asked for this story after finding the sailor saying hard to understand.
- Decision (2026-12-26): Following `CLAUDE.md`, the options and their quality risks are shown to the owner before the plan is approved. Proposed method:
  1. Script, free: the candidate signals. Counts on 2026-12-26: 601 not testable, 1,679 in image or advice motifs, about 1,630 figurative, 186 with an extraction note on uncertain meaning. These are signals only: many figurative sayings are clear, and the sailor saying carries none of them.
  2. Clarity rating: Gemini, one short question per saying. The local `gemma4:e4b` was a weak judge in the trial of 2026-12-26 (medium to high risk); it may be tested for free on about 50 sayings the owner has rated by hand, and used only if it matches.
  3. Writing: Claude writes the explanations for the shown sayings from the source page around each saying, since the local models write weak Swedish. Kerstin may flag sayings she finds confusing.
- Open question: how far beyond the year schedule explanations go. The owner decides after seeing the ratings.
- Decision (2026-12-27): January 2027, and much wider: every saying that may confuse a reader today should be explained, above all those with non-standard or archaic words. An explanation of an archaic word says which modern word it is ("blädror" is "bubblor"). Which sayings confuse is uncertain to judge by machine, so lean towards explaining when in doubt and let the builder sample the ratings. This replaces the limit to the year schedule first and to the owner's chosen subset.
- Decision (2026-12-27): the Swedish sayings and the January 2027 schedule moved to story 10. This story keeps the sayings in other languages, in January 2027.
