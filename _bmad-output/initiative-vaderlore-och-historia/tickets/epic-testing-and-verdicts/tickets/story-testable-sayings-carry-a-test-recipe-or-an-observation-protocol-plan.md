---
title: 'Testable sayings carry a test recipe or an observation protocol'
type: feature
ticket: '2'
created: '2026-12-27'
status: built
baseline_revision: '76d0d9f9d6ecffe9492204fd372de84fb0ebc9a1'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-TST-06, FR-TST-08, INV-1

**Problem:** 6,949 sayings are testable on historical data (class 1) and 4,956 by observation (class 2), but none says how to test it.

**Approach:** A small set of Swedish templates. Each saying is sorted into closed categories, and a script fills the templates and links each saying to its recipe or protocol. No text is written saying by saying. A saying that no test can be formed for is reclassified as not testable (owner, 2026-12-27). Tools (owner, 2026-12-27): Gemini sorts, scripts fill and check, Claude writes the templates and checks samples.

## Boundaries & Constraints

**Always:** INV-1 (a saying keeps its source; a method is added beside it, nothing is rewritten). Recipes name data and method. Protocols state season feasibility and whether children can carry them out. Public text is Swedish. Generated files are rebuilt by script, byte for byte the same from the same inputs.

**Never:** Recording scout results; per-saying question lists (brief section 6). Running any test (story 4.4). Editing saying files by hand, or changing a class for any other reason than that no test can be formed. Free text from a model on a public page.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-TST-08 | Recipe | Class-1 saying, no own-test verdict | Page shows data and method, with its date, month, season or feast | Check fails if missing |
| FR-TST-06 | Protocol | Class-2 saying | Page shows protocol, season, age | Check fails if missing |
| FR-TST-08 | Red sky | The red-sky saying | States that summer sunsets are too late for children | No error expected |
| FR-TST-08 | No data here | Outcome is wind, thunder, snow or harvest | Recipe says which data is needed and that this project does not hold it | No error expected |
| FR-TST-08 | Unsortable | No sign or outcome can be read from the saying | Reclassified as not testable, with a reason; no recipe or protocol | Listed in the report |

</frozen-after-approval>

## Code Map

- `src/vaderlore/import_sayings.py:458,1509` `read_not_testable` -- reads `digests/not-testable-*.jsonl` and overrides the class on import; reuse, no change
- `graph/ontology/vaderlore.ttl:111,454` -- `:hasPossibleTestMethod`, `:TestMethod`, `:hasDescription` exist; add `:TestRecipe`, `:ObservationProtocol`, `:hasSeasonFeasibility`, `:hasChildFeasibility`, `:usesDataset`
- `graph/shapes/shapes.ttl:130,541` -- `TestMethodShape`; extend
- `graph/datasets/` -- Stockholm and Uppsala daily temperature, Uppsala precipitation; nothing else is held
- `graph/variants/motifs.ttl` -- links sayings from a separate generated file; same pattern here
- `src/vaderlore/outcomes.py`, `check.py:347` `outcome_problems` -- model for a generator and for a check that only applies when the ontology declares the property
- `src/vaderlore/site.py:815` -- section "Hur det kan testas" already renders descriptions
- `research/content-volume/unique-sayings.jsonl` (under the initiative folder) -- `precision`, `day`, `month`, `season`, `feast` per `unique_id`; the saying file's header comment carries the `unique_id`
- `research/content-volume/scripts/group_undated.py` -- Gemini call, batching and key handling to reuse (`gemini-3.8-flash`)

## Tasks & Acceptance

**Execution:**
- [x] `tools/testmethods/classify.py` -- send class-1 and class-2 sayings to Gemini in batches; it returns only closed codes (class 1: sign, outcome; class 2: protocol type, season of the sign); resumable; pilot of 200 first; writes `research/testing/method-codes.jsonl`
- [x] `tools/testmethods/sample.py` -- 100 stratified rows for Claude to check before the full run and after it; record the result
- [x] `research/content-volume/digests/not-testable-2.jsonl` (under the initiative folder) -- `unique_id` and reason for each saying with no possible test; Claude reads every proposal if there are 300 or fewer, else 100 of them
- [x] `graph/sayings/` -- rebuild with `vaderlore-import`, first confirming that a run without the new file changes nothing; then `vaderlore-outcomes`
- [x] `src/vaderlore/testmethods.py`, `pyproject.toml` -- templates (about 9 outcome recipes, about 15 protocol types, Swedish) and `vaderlore-testmethods`, writing `graph/outcomes/test-methods.ttl` and a report
- [x] `graph/ontology/vaderlore.ttl`, `graph/shapes/shapes.ttl` -- new terms
- [x] `src/vaderlore/check.py` -- missing recipe or protocol fails
- [x] `src/vaderlore/site.py` -- show data, season and age lines
- [x] `tests/test_testmethods.py` -- the matrix rows, including the negative test for class 2

**Acceptance Criteria:**
- FR-TST-06: WHEN a class-2 saying has no protocol, the check shall fail.
- FR-TST-08: WHEN a class-1 saying without an own-test verdict has no recipe, the check shall fail.
- FR-TST-08: WHEN a saying page has a protocol, it shall show season and age.
- FR-TST-06: WHEN no test can be formed for a saying, its page shall show it as not testable and show no recipe or protocol.
- The system shall pass the sample check only if at least 90 of 100 rows got the right template.

## Implementation Notes

- 2026-12-27: implemented without a coding subagent, to keep Claude usage low.
- Gemini coded 11,905 sayings (712,179 tokens in, 298,391 out). Added the sign `any_weather` after the pilot.
- Sample of codes: about 57 of 60 right in the pilot, about 47 of 50 after the full run.
- First "none" list (954): about 90-94 of 100 right, at the limit. Added `classify.py --recheck`, a second stricter pass, which moved 345 back to testable. New sample of the 609 left: about 92-95 of 100 right. Predictions only about people (war, death, luck) count as not testable.
- 609 reclassified (418 class 1, 191 class 2). Result: 6,531 recipes, 4,765 protocols, 2,244 distinct methods (more than the few hundred expected, because of the dates).
- The list of reclassified sayings with reasons is `digests/not-testable-2.jsonl`; it serves as the report.
- After the full test run (491 passed) the date-only recipe wording was changed (harvest and nature read as nonsense per date). Rerun after that: vaderlore-check OK, test_testmethods.py and test_check.py 149 passed.

## Plan Change Log

## Review Triage Log

Quick review, 2026-12-27: 11 findings; high 0, medium 3, low 8, false 0, maybe-false 0.

| Finding | Verdict | Route | Evidence / action |
|---|---|---|---|
| Season line contradicts the children line | medium | patch | Seen in `protocol()`; children text now follows summer and spring for evening and morning sky |
| `stars_lights` text wrong for rainbow and lightning | low | patch | Codes include both; text rewritten |
| `other` protocol states no age | low | patch | Now "only with an adult"; the season stays unknown when the sign is |
| Month or season not used as anchor | medium | patch | `anchor()` now reads both whatever the precision. The free-text feast is not used: it is often not Swedish |
| Date-only harvest data line wrong | low | patch | Own data text for what the saying describes |
| Date-only season recipe compares with weeks around | low | patch | Counts how often it came true instead |
| Class change never recoded | low | patch | Done keyed by id and class |
| Not-testable list not rebuilt by script | low | patch | `classify.py --not-testable`, same 609 |
| 100-row check not done as specified | medium | patch | 50 recipes and 50 protocols read as filled texts: about 95 right |
| Own-test case skips the wrong-method check | low | patch | Check changed, test added |
| Matthew red sky: only the evening half has a protocol | low | defer | One code per saying; deferred-work.md |

## Design Notes

Measured 2026-12-27:

| | Class 1 | Class 2 |
|---|---|---|
| Sayings | 6,949 | 4,956 |
| In a prediction motif (motifs) | 4,226 (1,091) | 3,073 (875) |
| No outcome keyword | 2,189 | 1,237 |

Motifs cover only about 60 %, so each saying is coded itself; the cost is small. Recipe text = anchor (from source fields, exact) × sign × outcome (from Gemini). A reclassification needs a code for "no test possible" from Gemini, which gets the saying's gloss as well as its text. It only proposes; Claude decides on what it reads. Proposals are kept only if at least 90 % of those read are right; otherwise the owner is asked again. Saying files whose source the importer does not write (the two red-sky files) are never reclassified.

One `:TestMethod` node per distinct combination, expected a few hundred. Protocol season comes from the sign's season (cuckoo is spring), overriding the type's default.

## Verification

**Commands:**
- `uv run pytest -q` -- expected: all pass
- `uv run vaderlore-testmethods; uv run vaderlore-check` -- expected: no problems

**Manual checks:**
- Red-sky page and one recipe page: data, method, season, age read correctly.
