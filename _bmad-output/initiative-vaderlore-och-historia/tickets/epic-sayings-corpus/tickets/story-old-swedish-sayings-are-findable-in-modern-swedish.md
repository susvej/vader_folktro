---
id: 10
type: story
title: "Old Swedish sayings are findable in modern Swedish"
parent: epic-sayings-corpus
after: [1]
refined: false
hitl: true
risk: low
---

# Old Swedish sayings are findable in modern Swedish

## Description

The free-text search misses old spellings and words: searching "bubblor" does not find "bublor" or "blädror". Each Swedish saying gets a modern, correctly spelled Swedish version that the search also reads. The attested wording stays as it is.

## Requirements

- Every Swedish saying whose wording differs from modern Swedish has a modern version; archaic words are replaced by modern ones ("blädror" by "bubblor").
- The graph records who wrote the modern version and whether a person has checked it. It is kept apart from the importer's files, so a re-import does not remove it.
- The search on "Alla ordspråk" reads both versions. The saying page shows the modern version, marked as ours.

## Invariants & Boundaries

- Must not change: saying texts, translations, motifs and verdicts.

## Notes

- Decision (2026-12-27): wanted before 2027-01-01, after the small fixes (story 7.7).
- Following `CLAUDE.md`, the owner chooses among script, local model, Gemini and Claude before the plan is approved.
- Decision (2026-12-27): the story takes in the Swedish part of story 3.9: each Swedish saying also gets a line for every archaic or dialect word and, where a reader today may not understand it, a short explanation (at most about 40 words; our interpretation is marked as such). Translation and explanation are stored in separate fields.
- Decision (2026-12-27): first the 31 sayings of the January 2027 schedule, in any language, written by Claude, approved by the owner and shown on the saying page and Dagens ordspråk. The other Swedish sayings follow: Gemini translates and lists words, Claude writes the explanations (research/modern-swedish/plan.md).
- Done (2026-12-27): the other Swedish sayings too; results and what was left out in research/modern-swedish/plan.md. Not checked by a person.
