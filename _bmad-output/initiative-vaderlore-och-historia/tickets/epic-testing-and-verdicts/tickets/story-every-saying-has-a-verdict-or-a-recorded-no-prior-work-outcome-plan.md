---
title: 'Every saying has a verdict or a recorded no-prior-work outcome'
type: feature
ticket: '6'
created: '2026-12-26'
status: in-review
baseline_revision: 'e0e44c9c9e613e19dfd811ef28422c88f033eae3'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick, edge-case-hunter]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/tickets/story-each-saying-shows-its-prior-work-verdicts-and-our-verdict-with-ordagrant-and-testbart-plan.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-TST-01, FR-TST-02, FR-TST-05, NFR-RIG-01; INV-1, INV-3, INV-4

**Problem:** Of 12,511 sayings, 80 have a verdict and 705 more share a prediction motif with one; 11,726 have neither a verdict nor a recorded outcome.

**Approach:** Show motif mates' verdicts as prior work, look for further matches of the external verdicts, search published work and draft our verdicts for scheduled sayings, record "no prior work found" for the rest, and report counts per language.

**Decisions (owner, 2026-12-26):**
- Our own verdicts are drafted only for scheduled sayings at first (January to March 2027).
- A verdict reached through a motif is worked out at build time, never copied into the graph.
- Further external matches: local `bge-m3` proposes, Gemini judges, a person confirms.
- The recorded outcome reads "Inget tidigare arbete funnet i vår genomgång", with the date.
- First-pass groups A (no forecast) and B (harvest, damage, deaths) are not searched. Groups C (birds, trees) and D (weather, season), 64 sayings, are searched; for C, migration and arrival-date studies count. A C claim nobody has tested may be tested by us in story 4.4.
- Claude searches the 64 (chosen after the pilot, `research/similar-work/search-pilot.md`).
- Every cited page is opened and the supporting passage found before the citation is used; otherwise it is dropped.

## Boundaries & Constraints

**Always:** INV-1, INV-3, INV-4. A person confirms every new external match and every new source tier before it enters the graph. Our drafted verdicts state their uncertainty and show as not reviewed until a person reviews them.

**Never:** No change to existing verdicts from stories 4.1 and 4.5 unless a person corrects them. No change to saying texts, motifs or families. No assessment passed through image, advice or parent motifs. No statistical tests (4.4), test recipes (4.2) or anecdotes. No change to the start page answer (7.3).

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-TST-01 | Through a motif | No own verdict; prediction motif mate assessed | Page shows the mate's verdict value and sources, marked "via motivet", with a link | No error expected |
| FR-TST-01 | Image, advice or parent motif only | Mate assessed | Nothing passed; page shows the no-prior-work line | No error expected |
| FR-TST-01 | Mates disagree | Motif `feb-mild-kall-var` | Each mate's verdict shown with its saying | No error expected |
| FR-TST-01 | No outcome | Saying with no verdict, reach or record | Build check fails, naming the saying | non-zero exit |
| FR-TST-01 | Stale record | Recorded "no prior work" but now assessed or reached | Build check fails | non-zero exit |
| FR-TST-02 | Unconfirmed match or tier | Proposal not confirmed | Not written to the graph; importer stops on an unconfirmed tier | non-zero exit |
| NFR-RIG-01 | Our verdict lacks uncertainty | Fixture | Build check fails | non-zero exit |

</frozen-after-approval>

## Code Map

- `src/vaderlore/graph.py:105,146` -- `variants_of`, `verdicts_of`; `load` reads every `*.ttl` under `graph/`.
- `src/vaderlore/site.py:236-247` `assessed_by_motif` (the pass rule, to move to `graph.py`), `:542` `assessed_variants` (link line only today), `:557` `verdicts_section`.
- `src/vaderlore/check.py:260,369` -- scripted rules, `check()`.
- `src/vaderlore/import_verdicts.py` -- generates `graph/verdicts/`; inputs `research/similar-work/verdicts-mapped.jsonl` (21 `no-saying`, 8 `class` lines) and `survey-table.md` (tiers, confirmers).
- `src/vaderlore/schedule.py:559-590` Gemini call (reuse); `:680` local review page (pattern to copy).
- `tools/grouping/local_group_trial.py` -- `bge-m3` calls.
- First pass: `story-every-saying-has-a-verdict-or-a-recorded-no-prior-work-outcome-first-pass.md`, beside this plan.

## Tasks & Acceptance

**Execution** (in order):
- [x] `src/vaderlore/graph.py`, `site.py` -- one "assessed through motif" rule; the saying page shows mates' verdicts marked as such
- [x] `graph/ontology/vaderlore.ttl`, `shapes/shapes.ttl` -- `:noPriorWorkAsOf` (xsd:date) on a saying, additions only
- [x] `src/vaderlore/outcomes.py` (`uv run vaderlore-outcomes`) -- writes `graph/outcomes/no-prior-work.ttl` for sayings neither assessed nor reached; date 2026-12-23 (spike 1.1), or the search date for the 64; prints per-language counts of own, via motif, no prior work
- [x] `check.py`, `site.py` -- missing and stale outcome rules; the no-prior-work line on the page
- [x] `tools/verdict-matching/` -- `bge-m3` proposals for the mapped and `no-saying` external findings against sayings not yet assessed; Gemini judges; pilot on known mappings first and report found and missed
- [x] `research/similar-work/search-pilot.md` -- about 10 assessed sayings, searched blind by Gemini (Google search) and by Claude; report known sources found, new ones, unsupported citations; the owner chooses the searcher
- [x] `research/similar-work/` -- search the 64; new works into `survey-table.md` with proposed tier; findings, and our verdict with Ordagrant, Testbart, uncertainty, into `verdicts-mapped.jsonl`
- [x] `tools/verdict-matching/review.py` -- owner page to confirm matches and tiers; only confirmed rows go to the importer
- [x] first-pass group A -- class `not-testable` through the saying importer
- [x] `tests/` -- matrix rows

**Acceptance Criteria:**
- FR-TST-01: WHEN the graph is built, the system shall report 0 sayings without a verdict, a motif assessment or a no-prior-work record.
- FR-TST-05: WHERE a searched saying has published work, the system shall show our verdict with Ordagrant and Testbart.
- INV-3: every new external verdict shall cite and link its source, paraphrased.

## Implementation Notes

- Search pilot run before approval at the owner's request (2026-12-26): Gemini 8 of 32 citations verified, Claude 30 of 30; see `research/similar-work/search-pilot.md`. The owner chose Claude.

- Matching (2026-12-27): pilot on 86 known claim-saying pairs: bge-m3 top 60 found 66, Gemini kept 55 of them; catch-all rows (E3, E4, E5, E9, E21, F14, F21, F23, F24, F25, F27) left out. 188 proposals on 157 sayings in `research/similar-work/match-proposals.jsonl`, for the owner to confirm.

- Search of the 64 (2026-12-27): 13 have prior work, 51 none; results in `research/similar-work/searched.jsonl`. Searched by theme, not one query per saying. The findings and our drafts are in `verdicts-mapped.jsonl` with status `proposed`, which the importer skips until a person confirms them on the review page; six new works are in `survey-table.md` with unconfirmed tiers.

- Spot check, the widest motif ("morgonrodnad bådar regn och oväder", 114 sayings, 6 assessed): `alba-rossao-vent-o-gossa-06bdb9`, `nar-morgonroa-drar-se-at-norr-693963`, `the-skie-being-red-at-evening-1d0f06`, `roujhe-de-mati-bagno-soun-versi-2a3ef9`, `abends-roth-ist-morgens-gut-morgens-e2bd51`, `evening-red-and-weather-fine-morning-e3bc55`, `aftonrodnad-gor-morgon-sot-och-morgonrodnad-d59ba6`, `morgenroth-mit-regen-droht-7e53ff`. For the owner.

## Plan Change Log

## Review Triage Log

Quick and Edge Case Hunter, 2026-12-27, on code and tests only.

| Finding | Verdict | Route and evidence |
|---|---|---|
| A refused finding ("Nej", or every source refused) stops the importer | high | patch: held-back rows include "excluded" |
| "Använd inte" on a tier writes **NO** into the survey table | high | patch: the label is kept, only the confirmation withheld |
| `match.py` fails on the search's rows after apply | medium | patch: they are skipped |
| A changed answer does not undo an earlier apply | medium | patch: apply starts from the unapplied records |
| Verdicts via a motif lack trust level and conditions | medium | patch: both shown |
| Tests hard-code the verdict counts | medium | patch: counted from the records |
| A partly matching source is marked as disagreeing | low | patch |
| A duplicate source match is dropped silently | low | patch: counted and printed |
| Two quick clicks can lose an answer | low | patch: one request at a time |
| Missing Gemini wordings pass silently | low | patch: stops |
| The motif spot-check sample is not in the plan | low | patch: in Implementation Notes |
| 13 searched sayings with unconfirmed findings read "no prior work" | medium | open: the owner decides; goes away when they answer the review page |
| A changed tier keeps the reason written for the proposed one | low | defer |
| A saying added later is dated to the first survey | maybe-false (medium if true) | defer |
| A finding on an already confirmed work waits forever | false | all six works of the findings are on the review page |
| A not-testable row that is not imported is ignored | low | reject: all five are imported; a guard adds code for no present case |

## Design Notes

- A searched saying with no published work gets the no-prior-work record, not a verdict: a verdict needs a basis.
- The record is generated, so it is regenerated after every verdict or motif change; the stale rule enforces it.
- Group A changes class because the current class came from "has a date". B and C keep theirs: harvest records or arrival dates could test them.
- One motif passes its verdict to 108 sayings; list a sample of its members for the owner's spot check.

## Verification

**Commands:**
- `uv run vaderlore-import-verdicts; uv run vaderlore-outcomes; uv run vaderlore-check` -- 0 problems
- `uv run pytest` -- all pass
- `uv run vaderlore-site` -- builds
