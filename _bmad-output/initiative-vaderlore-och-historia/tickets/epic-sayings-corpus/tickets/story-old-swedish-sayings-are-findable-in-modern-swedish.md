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
