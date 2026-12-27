---
title: 'A handful of sayings are tested on historical series, with method and provenance'
type: feature
ticket: '4'
created: '2026-12-27'
status: in-review
baseline_revision: '4b4cdec5dbb5aaca6eb891bbadffa7aca89701b8'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/research/own-tests/test-proposal.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-TST-05, FR-TST-07, FR-TST-09, NFR-RIG-01, INV-1, INV-2

**Problem:** Our verdicts rest only on others' work, often without data. We hold daily series that can test some sayings ourselves.

**Approach:** Fix each claim and rule in a committed definitions file, then let a script compute results from the raw series, record them with provenance, and publish them as own-test verdicts.

**Decided (owner, 2026-12-27):** four tests, A to D in the proposal. The January tests are a story of their own, after this one. "Går sjusovaredan in med regn …" is about the same day, so test B is on the seven-week saying.

## Boundaries & Constraints

**Always:** INV-1, INV-2. Definitions are committed before any result is computed. Every result shows its uncertainty. Sayings are not tested word for word.

**Never:** a threshold changed after seeing a result (if unavoidable: logged and shown on the page); a verdict without a series; the January tests; "held better then than now" as a story of its own; push or merge unasked; reviewer agents unasked.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-TST-05 | Run tests | Committed definitions | Testbart precedes results in git history | Uncommitted definitions: refuse to run |
| FR-TST-07 | Missing days | A year's window is incomplete | Year left out, count reported | No filling in |
| FR-TST-07 | No series | Definition needs data we lack | Recipe stays, no verdict | N/A |
| NFR-RIG-01 | Wide interval | Too few years to decide | "Kan ej avgöras" | N/A |

</frozen-after-approval>

## Code Map

- `src/vaderlore/series.py` -- strict parsers for the three raw series; reuse
- `src/vaderlore/pipeline.py` -- run/script provenance (git commit, checksums); reuse, keep calendar-day output unchanged
- `graph/shapes/shapes.ttl` -- verdict shapes (`basis:own-test` exists, ~l.350), derived-result shape (~l.900)
- `src/vaderlore/import_verdicts.py` -- generates `graph/verdicts/`; our verdict is hard-wired to `basis:external-source`
- `_bmad-output/initiative-vaderlore-och-historia/research/similar-work/` -- `verdicts-mapped.jsonl`, `widespread-untrue.jsonl`
- `src/vaderlore/site.py` -- verdict section and `widespread_basis` (`NO_OWN_TEST`)
- `src/vaderlore/testmethods.py` -- rerun so tested sayings lose their recipe

## Tasks & Acceptance

**Execution:**
- [x] `research/own-tests/tests.toml` (under the initiative folder) -- definitions for the chosen tests; commit alone, first
- [x] `src/vaderlore/owntests.py`, `tests/test_owntests.py`, `pyproject.toml` -- engine (stdlib), tested on invented data with known answers before touching real series
- [x] `graph/results/own-tests.ttl`, `data/derived/own-tests/*.csv`, `graph/shapes/shapes.ttl`, ontology -- per-year table and summary per test, with dataset version and script commit
- [x] `src/vaderlore/import_verdicts.py`, jsonl records -- our verdict with `basis:own-test`, derived from the result, still citing external verdicts; other variants in the same motif whose verdict now conflicts are revised to match
- [x] `gar-sjusovaredan-in-med-regn-gar-62d641` (same day, not seven weeks; owner 2026-12-27) -- via importer inputs: remove it from the seven-weeks motif, remove the Yr and TV 2 verdicts that judge the seven-week rule, give it a recipe that fits the same day
- [x] `src/vaderlore/site.py`, `site.css` -- test page (claim, method, data, period, result, interval, credit, script version), linked from saying pages
- [x] `research/own-tests/method-february-march.md` -- expert sheet for test A: claim, every choice and why, formulas, numbers, weaknesses
- [x] `widespread-untrue.jsonl` -- add `feb-mild-kall-var` if A is "Stämmer inte"; rerun `vaderlore-testmethods`

**Acceptance Criteria:**
- FR-TST-07: WHEN a test has a verdict, its page shall show method, data, period, result and links to the derived table, dataset version and script commit.
- FR-TST-05: WHEN a tested saying page is built, it shall show Ordagrant and Testbart.
- FR-TST-09: WHERE the two periods differ by the fixed rule, the verdict shall carry that condition.
- NFR-RIG-01: WHEN a result is shown, it shall show years, rates, difference, 95 % interval and the number of tests run.

## Design Notes

Fixed rules (approving this plan fixes them):
- **Normal:** mean of the 30 surrounding years (15 before, 15 after, the year itself left out; at series ends the nearest 30). "Warm/cold/wet" = above/below it.
- **A:** X = February mean above normal; Y = March mean below normal. Uppsala, urban-corrected, all years.
- **B** (on `som-vadret-ar-sjusofvaredagen-blir-det-eb1b41`, "Var det regn sjusovaredan, blev det regn sju veckor"): X = ≥0.1 mm on 27 July; Y = rain days 28 July–14 Sept above normal.
- **C:** X = 30 November below normal; Y = 24–26 December mean above normal.
- **D:** X = Dec–Feb below normal; Y = June–Aug above normal.
- **Measure:** d = P(Y|X) − P(Y|not X); Fisher exact test; Newcombe 95 % interval. Holm correction over all chosen tests together.
- **Verdict:** Stämmer: d ≥ +10 points and corrected p < 0.05. Delvis: corrected p < 0.05 with d below 10, or p < 0.05 only before correction. Inte: otherwise, if the interval's top is below +15 points, or d is significantly negative. Else: kan ej avgöras.
- **Shown, never deciding:** Stockholm (A, C, D), original Julian date (B, C), rain amount (B), March–May (A).
- **Periods:** up to 1900 against 1961 on; a condition only if the difference in d passes its own corrected test.

Expected precision: the interval is about ±11 points with 300 years and ±15 with 190, so B may end "kan ej avgöras".

The sayings behind A speak of spring frost; the owner's claim says March. The page says so.

## Verification

**Commands:**
- `uv run pytest` -- expected: pass
- `uv run vaderlore-owntests` then `uv run vaderlore-check` and `uv run vaderlore-site` -- expected: no violations

**Manual checks (if no CLI):**
- Test A page and the seven-weeks Sjusovare page show Testbart, method, result with interval, provenance.

## Review Triage Log

| Finding | Verdict | Evidence | Route |
|---|---|---|---|
| Period rows show 0 years left out | medium | run_tests passed 0 to summarise for both periods | patch |
| Widespread block shows a sources heading with no sources | low | the February test verdict has no external verdict; heading was unconditional | patch |
| reviewed_by on a tested saying is dropped | low | apply_own_tests replaces the ours record; no such approval exists today | defer |
| when-in-february-it-is-mild keeps stammer-delvis | false | its testable claim is frost damage to early growth, which the test does not test; owner was told before asking for the merge | rejected |
| February verdict cites no external verdict | false | that saying has none of its own; external verdicts are kept where they exist | rejected |
