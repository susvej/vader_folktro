---
title: 'Each saying shows its prior-work verdicts and our verdict, with Ordagrant and Testbart'
type: feature
ticket: '1'
created: '2026-12-25'
status: built
baseline_revision: 'd745c731b2317cffa312a39209252ea720b2ddd3'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/research/similar-work/summary.md
  - _bmad-output/initiative-vaderlore-och-historia/research/similar-work/verdict-table.md
  - _bmad-output/initiative-vaderlore-och-historia/research/similar-work/survey-table.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-TST-01, FR-TST-02, FR-TST-03, FR-TST-04, FR-TST-05, FR-TST-09, FR-TST-11, FR-TST-12, NFR-RIG-01, NFR-LIC-02; INV-1, INV-2, INV-3, INV-4

**Problem:** Spike 1.1 found about 149 external verdicts on about 75–85 sayings (SMHI, Met Office, LoC, NOAA, DWD and others; all 43 tiers confirmed by the builder), but they sit in `research/similar-work/verdict-table.md` as free text. The graph holds verdicts only for the Matt. 16 pair, saying pages show no Ordagrant/Testbart statement, no agreement note and no uncertainty, and the build check accepts an external verdict whose tier no person confirmed.

**Approach:** Map each verdict-table row to the graph sayings it is about, write those findings as external verdicts with source, tier (proposed by Claude, confirmed by the builder), accessed date and cites-data flag, add our verdict with Ordagrant, Testbart, conditions, basis and uncertainty, and show them on the saying page: our analysis first, then each external verdict cited and linked, with whether we agree.

**Decisions (owner, 2026-12-25):**
- Scope: every usable verdict-table row (about 140 rows, about 80 sayings); snippet rows only if re-read first.
- Our verdict, Ordagrant and Testbart are drafted by Claude, attributed to `agent:claude` and shown as not yet reviewed by a person (as with translations; `:reviewedBy` widened to verdicts, additions only).
- Each finding is attached to its best-matching saying only; a variant page (same motif) says that a variant has been assessed and links to it.
- Any person-confirmed tier (T1–T3) is enough for our verdict (FR-TST-03); the tier is shown so readers can judge.

## Boundaries & Constraints

**Always:** INV-1, INV-2, INV-3, INV-4. External verdicts paraphrased in our words, cited and linked, never copied (NFR-LIC-02). A tier is confirmed by a person (`prov:Person`), never inferred from the URL. Our verdict uses one of the four scale values. Existing saying IDs and files from 3.1/3.2/3.4 unchanged; generated saying files are not edited.

**Never:** No own statistical tests (story 4.4). No test recipes or observation protocols (story 4.2). No Kerstin verdicts (story 4.3). No "spread everywhere, yet not true" stories (story 4.5). No elaborate SMHI comparison view. No verdicts for sayings the spike did not cover. Existing ontology terms not removed.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-TST-12 | SMHI tested the saying | "Om Anders slaskar skall julen braska" and its graph form(s) | page shows our analysis, then "källa: SMHI" with page title, date (accessed, the page is undated) and link, and whether we agree | No error expected |
| FR-TST-05 | Any saying with our verdict | a tested saying | page shows Ordagrant and Testbart and states that sayings are not tested word for word | No error expected |
| FR-TST-02 | External verdict without a person confirming its tier | fixture: tier proposed by Claude only | build check fails, naming the verdict | non-zero exit |
| NFR-RIG-01 | Our verdict without basis or uncertainty | fixture | build check fails, naming the verdict | non-zero exit |
| FR-TST-11 | Saying with two external verdicts and ours | fixture or real saying | all three listed with attribution, basis and date; ours first | No error expected |
| FR-TST-09 | Verdict with a season or wind condition | red sky (LoC: westerly winds, mid-latitudes) | conditions shown with the verdict | No error expected |
| NFR-LIC-02 | Page text against the external page | SMHI Anders page, LoC red-sky page | no copied sentences; verdicts paraphrased | Manual review |

</frozen-after-approval>

## Code Map

- `graph/ontology/vaderlore.ttl` -- `:Verdict` (:326) with `:hasVerdictValue`, `:hasBasis` (own-test / external-source / observation), `:hasCondition`, `:verdictSource`, `:hasTier`, `:tierReason`, `:tierProposedBy`, `:tierConfirmedBy`, `:citesData`, `:accessedOn`; `:literalClaim` / `:testableClaim` on the Saying (:137, :144); `:uncertainty` (:503) only on `:ClimateContext`; no agreement term; `:hasTruthComment` domain Saying but `site.py:388` reads it off the verdict.
- `graph/shapes/shapes.ttl:305-453` -- `VerdictShape`, `TierProposedOrConfirmed` (:380, proposer OR confirmer), `CompleteExternalVerdict` (:408).
- `graph/sayings/the-sky-is-red-matt-16.ttl`, `himmelen-ar-rod-matt-16.ttl` -- golden external verdict (LoC, T2, Claude proposed, susanne confirmed) and our derived verdict; template for every new one.
- `src/vaderlore/site.py` -- `verdict_html` (:379-406), `source_html` (:295), `saying_page` (:508-539; Ordagrant/Testbart rows :523, "Bedömningar" sorted by IRI :529).
- `src/vaderlore/check.py` -- verdicts checked only by SHACL; no scripted verdict rules.
- `research/similar-work/verdict-table.md` -- rows: Saying (free text) | Work (survey id) | Verdict | Basis (data / citation / assertion / none: detail) | Read (✔ or *snippet*) | Accessed. `survey-table.md` -- per work: URL, tier, reason, confirmed by, may cite / must not copy.
- Tests: `tests/test_check.py:353` `test_tier_with_only_a_proposer_passes` and `:576` `test_verify_case_removing_only_the_tier_confirmation_passes` assert the opposite of FR-TST-02 and must be reversed; `:569` `test_real_sayings_carry_no_ordagrant_or_testbart_until_tested` must change to "only sayings with our verdict carry them".

## Tasks & Acceptance

**Execution:**
- [x] `graph/ontology/vaderlore.ttl`, `graph/shapes/shapes.ttl` -- widen `:uncertainty` to verdicts; add an agreement term on our verdict pointing to the external verdict it agrees or disagrees with; require a person confirmer on every tier; require basis and uncertainty on our verdict; a saying with our verdict needs Ordagrant and Testbart -- additions only
- [x] `research/similar-work/verdicts-mapped.jsonl` (subagent fan-out, reviewed) -- one line per verdict-table row: survey id, the graph saying IDs it is about, value, conditions, basis, cites-data, paraphrased finding; snippet rows left out unless re-read; plus our verdict, Ordagrant and Testbart per saying
- [x] `src/vaderlore/import_verdicts.py` (`uv run vaderlore-import-verdicts`) -- deterministic; writes `graph/verdicts/<saying-id>.ttl` with external verdicts, our verdict and the saying's claims; sources from `survey-table.md` as `graph/sources/*.ttl`; stops on an unknown saying ID or survey id
- [x] `graph/sayings/the-sky-is-red-matt-16.ttl`, `himmelen-ar-rod-matt-16.ttl` -- add Ordagrant, Testbart, uncertainty and agreement (hand-written golden files)
- [x] `src/vaderlore/site.py` -- our verdict first, then external verdicts each with "källa: <work>", title, date, link, tier and whether we agree; the not-word-for-word statement with Ordagrant/Testbart; uncertainty; conditions; the review status of our verdict; on a saying whose motif holds an assessed variant, a line linking to it
- [x] `tests/` -- matrix rows; reverse the two proposer-only tests; change the Ordagrant test

**Acceptance Criteria:**
- FR-TST-01: the system shall record every used verdict-table row as an external verdict with source, tier, accessed date and cites-data.
- FR-TST-04: every verdict shall carry exactly one of the four scale values.
- NFR-LIC-02: no verdict text shall be copied from its source; each external verdict links its source page.
- INV-4: `vaderlore-check` shall report 0 problems, and no file in `graph/sayings/` shall be changed except the two Matt. 16 golden files.


## Implementation Notes

- Mapping (`research/similar-work/verdicts-mapped.jsonl`): 149 rows gave 173 row×work records. 135 are written as external verdicts on 78 sayings, and 1 is the golden LoC verdict (C9). The other 37 are not written: 20 have no matching saying in the graph, 8 are class rows that name no saying (D1 included, after review), and 8 are excluded. The excluded ones are A11 and E10 (aggregates), A13 (Malberg, not read), B8 (snippet), D8 and D14-N6 (DMI disclaims the page: link only), and E27 and F5 (no verdict). The mapping was done by five subagents and reviewed by the coordinator, who made three changes: swallows moved to a wording that states the rain outcome, C22 left unattached (a humorous wellerism), and the two dew records merged into one verdict. After a check against the live SMHI page, the Anders text now credits the test to Anders Dagsten, as reported by SMHI.
- Our verdict means a verdict `prov:wasAttributedTo agent:vaderlore`. Verdicts drafted by Claude are also attributed to `agent:claude` and carry no `:reviewedBy`. Our verdict is `verdict:<saying-id>-vaderlore`, the same pattern as the golden files.
- Agreement terms: `:agreesWith`, `:partlyAgreesWith` and `:disagreesWith`. `:hasTruthComment` is widened to verdicts and holds the paraphrased finding and our analysis.
- SV1 and SV2 bundle several SMHI articles, so each article used gets its own source (`sv1-anders-slaskar-julen-braskar` …), which gives every verdict its page title and link. E13 reuses `garriott-1903` and SV5 reuses `hildebrandsson-1894`.
- An external verdict's `dct:date` is the page's own date when it states one; otherwise it is the accessed date, and the page shows only "Läst".
- The small test graph (`tests/conftest.py`) now holds the Anders saying and its motif, the English red-sky saying, and only the verdict files of the sayings it selects.

## Plan Change Log

## Review Triage Log

| # | Finding (quick lens, iteration 0) | Verdict | Evidence | Route |
|---|---|---|---|---|
| 1 | C1-SV2 (red sky) and possibly C10-SV2 cite SMHI's Bondepraktikan article | medium | survey-table SV2 names a separate article "Red sky at night – sailors delight"; `ARTICLES` lacks it and C1-SV2 has `article: bondepraktikan` | patch |
| 2 | D1-SV2 class row written as a per-saying SMHI verdict | medium | status `ok` though its match_note says "Class row" and the verdict table says no single rule tested; every other class row is `class` | patch |
| 3 | External verdicts show no basis (FR-TST-11, NFR-RIG-01) | medium | `verdict_html` drops "Grund" when a source exists; the table's data/citation/assertion basis survives only as a Turtle comment | patch |
| 4 | English tier reasons and editions shown on Swedish pages | low | `:tierReason` written only `@en`; E-work editions `@en` | patch |
| 5 | Matt. 16 our verdicts drafted by Claude not attributed to Claude | low | no `prov:wasAttributedTo agent:claude`, so no "utkast av Claude" on those pages | patch |
| 6 | Agreement link across sayings; `agreement()` picks any of our verdicts | low | `himmelen-ar-rod-matt-16-vaderlore :agreesWith` the English saying's LoC verdict | patch |
| 7 | Anders: SMHI's figures shown as a test of the reversed wording | medium | A1-SV1 finding never states SMHI tested "Om Anders slaskar skall julen braska" | patch |
| 8 | Implementation Notes count 20 no-saying rows, the file has 21 | false (code) | concerns the plan's notes, no code defect | reject |
| 9 | E6 verdicts dated by the page's 2026 update | low | `WORKS["E6"].date = "2026-01-30"` for a 2017 article | patch |
| 10 | G3 links a private mirror while attributed to DWD T1 | low | attribution is DWD's text; edition notes the mirror; the DWD original should be sought | patch |

## Design Notes

- Verdicts for imported sayings go in generated `graph/verdicts/<saying-id>.ttl`, never in the importer-owned saying files; the triples about the saying (claims, `:hasTruthVerdict`) sit there too.
- SMHI's Kuriosa pages are undated: the page shows title, "läst 2026-12-23" and the link.
- Survey ids (SV1, E5 …) become source IDs; one source per work, reused across verdicts.

## Verification

**Commands:**
- `uv run vaderlore-import-verdicts`, `uv run vaderlore-check`, `uv run pytest`, `uv run vaderlore-site`
