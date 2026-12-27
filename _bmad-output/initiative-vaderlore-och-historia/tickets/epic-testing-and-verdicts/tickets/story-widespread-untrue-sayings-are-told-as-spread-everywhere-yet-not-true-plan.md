---
title: "Widespread untrue sayings are told as 'spread everywhere, yet not true'"
type: feature
ticket: '5'
created: '2026-12-26'
status: built
baseline_revision: '14ed545382fb5968b5bb038e28d505cb398ca4c5'
route: full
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

**Traces:** FR-CNT-08; INV-1

**Problem:** A saying found in many languages with no evidence for it is an anecdote in itself, but no page says so; the verdict shows only on the one saying it was attached to (story 4.1).

**Approach:** Mark in the graph the sayings of each widespread motif whose tested claim got our Stämmer inte, and show the label on their pages with the variants, the basis of the verdict and a short Swedish anecdote written by Claude.

**Decisions (owner, 2026-12-26):**
- Tools: a script makes the candidate list; no `bge-m3`; Claude checks each motif member, writes the Swedish and the code.
- "Several languages" means at least 3.
- February (mild February gives cold March) is not marked here. It is re-judged by our own test as the first test of story 4.4, and gets the mark there if the result is Stämmer inte.
- Low-trust sources are enough for the mark, as long as the page says they are low-trust. All six candidate motifs are marked.
- The tested claim of a Stämmer inte verdict is worded as the saying's claim, not its negation; the value and sources are unchanged.

## Boundaries & Constraints

**Always:** INV-1. The mark rests on our verdict (not an external one alone). Languages are counted over the marked sayings of one ordinary motif, never across a parent motif (`is_parent_motif`); no verdict carries over a parent. The graph changes only through the importer. The verdict node stays on its own saying (4.1 decision); other motif members get the mark and a link to it. Anecdotes are attributed to Claude and shown as not reviewed by a person.

**Never:** No new verdicts and no changed values or sources (story 4.6). No "how did it travel?" line (epic-sayings-corpus story 3). No tests or protocols (4.2, 4.4). No new listing page.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-CNT-08 | Saying in a motif with 3+ languages, our Stämmer inte | fixture | mark in graph; page shows label, anecdote, marked variants, verdict basis and uncertainty | No error expected |
| FR-CNT-08 | Two marked languages only, or reached only across a parent motif | fixture | no mark | importer stops, naming the entry |
| FR-CNT-08 | Entry whose verdict is not our Stämmer inte, or a motif member neither included nor excluded | bad input line | no files written | non-zero exit |
| FR-CNT-08 | Included member with its own, different verdict of ours | bad input line | no files written | non-zero exit |
| FR-CNT-08 | Saying in two marked motifs with the same tested saying | fixture | one label naming both | No error expected |
| FR-CNT-08 | Entry removed, then re-imported | fixture | its mark is gone | No error expected |
| FR-CNT-08 | Motif or verdict changed under an existing mark | fixture | check fails, naming the mark | non-zero exit |
| INV-1 | Marked page | variant without its own verdict | says which saying was tested, links it and its cited sources, says we ran no test of our own | No error expected |
| INV-1 | All the verdict's sources are T3 | fixture | page says it rests only on low-trust sources | No error expected |
| INV-1 | Excluded or family saying | fixture | no label | No error expected |

</frozen-after-approval>

## Code Map

- `src/vaderlore/import_verdicts.py` -- `build` (:469), `write` (:532), `_is_generated` (:524); extend for the story entries; deterministic, stops on bad input.
- `src/vaderlore/site.py` -- `verdicts_section`, `assessed_variants`, `variants`; add the label block to `saying_page`.
- `graph/ontology/vaderlore.ttl`, `graph/shapes/shapes.ttl` -- additions only.
- `src/vaderlore/graph.py` -- `is_parent_motif`; reuse.
- `graph/verdicts/` -- our verdicts (attributed to `agent:vaderlore`), values under `verdict-value/`.
- Language of a saying: the language tag of `:hasText`, region subtag dropped.

## Tasks & Acceptance

**Execution:**
- [x] `tools/widespread/candidates.py` -- list motifs with 3+ languages joined with our verdicts; print members of the Stämmer inte ones for Claude to read
- [x] `_bmad-output/.../research/similar-work/widespread-untrue.jsonl` -- per motif: tested saying, included and excluded members, Swedish anecdote; nothing in it that the graph does not source
- [x] `_bmad-output/.../research/similar-work/verdicts-mapped.jsonl` -- reword the negated `testable_claim` of the spider, cattle, cat, rowan-berry and ash/oak verdicts
- [x] `graph/ontology/vaderlore.ttl`, `graph/shapes/shapes.ttl` -- one node per marked motif: motif, tested saying, members, anecdote `@sv`, attributed to Claude
- [x] `src/vaderlore/import_verdicts.py` -- `--stories` input; write `graph/stories/`, cleaning stale files there (exact `HEADER` first line); read motif links and languages from the graph
- [x] `src/vaderlore/check.py` -- members still in the motif, not `fam-`, tested saying still has our Stämmer inte, 3+ languages
- [x] `src/vaderlore/site.py`, `site.css` -- label, anecdote, marked variants, tested saying, basis, uncertainty, source trust
- [x] `tests/` -- matrix rows; `test_verdicts.py` passes its own `--stories`; `conftest.py` keeps only marks on sayings in the small graph

**Acceptance Criteria:**
- FR-CNT-08: at least one real saying page shall show the label with its variants and the lack of evidence.
- INV-1: each marked page shall link the sources behind the verdict.
- WHEN the importers run a second time, they shall write 0 files.

## Implementation Notes

- Members read one by one (2026-12-26). Besides the five named under Design Notes, two more are excluded: `wie-die-mutter-gottes-…` (six weeks, no weather named; sv, da, no remain) and `wenn-um-lichtmess-der-dachs-noch-…` (predicts from the badger, not from the weather; excluded from both Candlemas motifs).
- `graph/stories/` files have their own header line (`STORY_HEADER`, naming widespread-untrue.jsonl), matched exactly like `HEADER` when stale files are removed.
- The other marked variants are listed inside a closed `<details>` element, so long Candlemas lists stay out of the way.

## Plan Change Log

## Review Triage Log

| Finding | Verdict | Evidence | Route |
|---|---|---|---|
| `users_of` leaves marked pages out of "Används på" | low | It followed only a page's own links, not the story's. | patch |
| Sjusovare analysis cites German institutes, but the block lists only Yr and TV 2 | medium | The verdict's `rests_on` holds only the Norwegian and Danish sources (story 4.1); the tested saying's own page has the same gap. | defer |
| Sjusovare mark covers German variants although the analysis speaks of Scandinavia | low | Same root cause as the row above; the claim (seven weeks of rain) is the same, and the owner approved the six motifs. | defer |
| "inte just den här" would be false for a member with its own Stämmer inte verdict | low | The importer and check allow such a member; none exists today. | patch |

## Design Notes

Counts on 2026-12-26 (languages / sayings), our Stämmer inte: Candlemas clear gives more winter (7/59) and animals look out (5/24); moon phase changes weather (4/12); Visitation weather lasts a month (4/4); busy spiders give fine weather (3/4); Seven Sleepers rain lasts seven weeks (3/4). Look-alikes such as Visitation rain lasting forty days (8/22) claim something else and get no mark.

- Exclude: `de-la-madona-de-la-ceriola-593384`, `drugiego-lutego-niedzwiedz-bude-rozwala-albo-571f2d`, `na-gromniczna-marja-niedzwiedz-bude-rozwali-727ce3`, `neve-o-nevischio-…-967296`, `la-chandeleur-noire-…-fff99c`; check `wie-die-mutter-gottes-uber-das-2ca16a` (keep 3 languages only without it: sv, da, no). Keep `die-spinnen-fleiig-…-669baf`: its original text says the weather turns fine.
- Trust in words: T3 only → "Bygger bara på källor med låg trovärdighet."
- Seven Sleepers: the page shows our analysis, which says German institutes find some support in southern Germany.

## Verification

**Commands:**
- `uv run vaderlore-import`, `uv run vaderlore-import-verdicts`, each twice -- second run writes 0 files
- `uv run vaderlore-check`, `uv run pytest`, `uv run vaderlore-site` -- all pass
