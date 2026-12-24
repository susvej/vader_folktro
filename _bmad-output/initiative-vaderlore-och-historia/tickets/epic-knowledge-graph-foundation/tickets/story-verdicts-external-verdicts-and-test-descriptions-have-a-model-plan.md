---
title: 'Verdicts, external verdicts and test descriptions have a model'
type: feature
ticket: '3'
created: '2026-12-24'
status: built
baseline_revision: '4ca530a0b9317d380c26e398ec8f50f2dcf7b5a0'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/research/similar-work/survey-table.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-KG-05, FR-TST-02, FR-TST-04, FR-TST-05, FR-TST-06, FR-TST-11; INV-1, INV-2

**Problem:** Sayings have verdict hooks but no verdict model, so a saying cannot carry our verdict, SMHI's and Kerstin's side by side, and tiers, Ordagrant/Testbart and testability class have nowhere to live.

**Approach:** Extend the 2.2 ontology and shapes with a verdict node, SKOS schemes for the four verdict values, the bases, the three tiers and the four testability classes, Ordagrant/Testbart literals and a minimal test-method node; give the red-sky seed sayings a testability class, a T2 external verdict and our own verdict with a condition; extend `vaderlore-check` tests.

## Boundaries & Constraints

**Always:** INV-1: a verdict states its basis, and an external verdict its source. INV-2: every external verdict carries source and licence. Every text literal carries a language tag. An external verdict's tier is confirmed by a person, never inferred from the URL.

**Never:** Do not change the 2.2 saying model beyond setting ranges on the existing hooks and adding the testability class, Ordagrant and Testbart. No statistical tests or derived results (epic 5), no test recipes or observation protocols beyond a minimal `:TestMethod` with a description (epic 4), no events (2.4), no site pages (2.5).

**Decisions (builder, 2026-12-24):**
- OQ-01: the fourth verdict value is labelled *Kan ej avgöras*. The scale is Stämmer / Stämmer delvis / Stämmer inte / Kan ej avgöras.
- Conditions are free Swedish text (@sv), zero or more literals per verdict; they may become a fixed list later.
- The sample's condition is "vid västliga vindar, på mellanbreddgrader" (supported by SMHI, NOAA and the Library of Congress in spike 1.1), not a season, so it stays sourced (INV-1).
- Tier confirmation is an optional spot-check (builder, 2026-12-24, after 2.3 was built): every tier records `:tierProposedBy` (may be Claude) or `:tierConfirmedBy` (a person), at least one. This relaxes FR-TST-02's "unconfirmed tier fails" rule.
- Our verdicts are attributed to an agent for the site ("Väderlore"); tier confirmations to the builder by first name ("Susanne").

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-TST-11 | Two verdicts | A saying with our verdict and an external verdict | Both returned with value, basis and attribution | No error expected |
| FR-TST-04 | Value outside scheme | A verdict whose value is not one of the four scheme values | Check fails, naming the verdict | Non-zero exit |
| FR-TST-02 | Unconfirmed tier | An external verdict with a tier but no confirming person | Check fails, naming the verdict | Non-zero exit |
| FR-TST-02 | Incomplete external verdict | External verdict missing source, tier reason, date accessed or cites-data flag | Check fails, naming the verdict | Non-zero exit |
| FR-TST-06 | Two classes | A saying with two testability classes (or none) | Check fails, naming the saying | Non-zero exit |
| FR-KG-05 | Incomplete verdict | A verdict missing value, basis, attribution or date | Check fails, naming the verdict | Non-zero exit |
| FR-KG-05 | Conditions | A verdict with zero, one and two conditions | All pass | No error expected |

</frozen-after-approval>

## Code Map

- `graph/ontology/vaderlore.ttl` -- add classes and properties; set ranges on `:hasTruthVerdict` (→ `:Verdict`), `:hasPossibleTestMethod` (→ `:TestMethod`), domain of `:supportedBy` (→ `:Verdict`). Keep everything else.
- `graph/shapes/shapes.ttl` -- add `shape:VerdictShape`, `shape:ExternalVerdictShape` (targets verdicts whose basis is external), testability-class property on `shape:SayingShape`.
- `src/vaderlore/check.py` -- no change expected: SHACL covers the new rules; the language-tag and unique-ID rules already apply. `counts()` may add verdicts.
- `graph/sayings/*.ttl`, `graph/agents/agents.ttl`, `graph/sources/` -- seed data.
- `tests/test_check.py`, `tests/fixtures/` -- the `valid` fixture must gain a testability class; add fixtures per matrix row. Reuse `run()`, `failing_nodes()`, `iri()`.
- Do not change `src/vaderlore/graph.py` beyond a helper `verdicts_of(graph, saying)` if the FR-TST-11 test needs one.

## Tasks & Acceptance

**Execution:**
- [x] `graph/ontology/vaderlore.ttl` -- `:Verdict` (prov:Entity); `:hasVerdictValue`, `:hasBasis`, `:hasCondition` (0..n, langString @sv), `dct:date`, `prov:wasAttributedTo`; external-verdict properties `:hasSource` reuse or `:verdictSource` → `:Source`, `:hasTier`, `:tierReason` @sv/@en, `:tierConfirmedBy` → prov:Agent, `:accessedOn`, `:citesData` (xsd:boolean); on `:Saying`: `:hasTestabilityClass`, `:literalClaim` (Ordagrant), `:testableClaim` (Testbart); `:TestMethod` with `:hasDescription` -- FR-KG-05, FR-TST-02/05/06
- [x] `graph/schemes/verdicts.ttl` -- SKOS schemes: verdict values (4), bases (own test, external source, observation), tiers (T1–T3 with definitions from the brief), testability classes (4); sv prefLabel, en label -- FR-TST-04/06, FR-TST-02
- [x] `graph/shapes/shapes.ttl` -- verdict completeness; value `sh:in` the four values; basis external ⇒ source, tier, tier reason, confirmer, accessed date, cites-data; saying has exactly one testability class `sh:in` the four -- matrix rows
- [x] `graph/sources/loc-everyday-mysteries-red-sky.ttl`, `graph/sayings/*.ttl`, `graph/agents/agents.ttl` -- the LoC page (survey row E5) as a `:Source`; on the English saying a T2 external verdict (Stämmer delvis, condition, confirmed by the builder 2026-12-23 per survey-table.md); on both sayings our verdict with a condition and basis external source; testability class on both -- verify case
- [x] `tests/test_check.py`, `tests/fixtures/` -- one test per matrix row; real-graph query returns both verdicts with basis and attribution -- matrix coverage
- [x] `README.md` -- a short "Adding a verdict" section -- usability

**Acceptance Criteria:**
- Verify case: WHEN the real graph is queried for the red-sky sayings' verdicts, it shall return a T2 external verdict and our verdict with a condition, each with basis and attribution, and `uv run vaderlore-check` shall pass.

## Design Notes

- A verdict with basis external-source needs either the external fields (source, tier, tier reason, confirmer, accessed, cites-data) or `prov:wasDerivedFrom` a `:Verdict` that has them; our verdicts derive from the external verdict (review pass 1).
- One `:Verdict` class; "external" is a basis value, not a subclass, so the shape for external verdicts targets verdicts with `:hasBasis basis:external-source` (SHACL `sh:targetSubjectsOf` plus `sh:or`, or a SPARQL-free `sh:node` on a qualified condition).
- An external verdict's source is a `:Source` (web page), reusing the 2.2 source shape: title, `dct:source` URL, licence, `prov:wasAttributedTo` its publisher. A page without an open licence gets a rightsstatements.org IRI (`http://rightsstatements.org/vocab/CNE/1.0/` when not evaluated); we only link and paraphrase (NFR-LIC-02).
- Testability class for red sky: 2, testable by observation (survey summary: no one has data on it; prior work is assertion only).

## Plan Change Log

- **2026-12-24, review pass 1.** Trigger: our verdicts copied the LoC verdict's source and tier fields (coordinator's own finding plus review finding 3). Amended Design Notes: a verdict with basis external-source needs either the external fields or `prov:wasDerivedFrom` a `:Verdict` that has them; our verdicts derive from the external verdict and carry no tier fields. Known-bad state avoided: two copies of one tier assessment kept in step by hand. Applied as a patch rather than a revert, because the rest of the implementation was sound. KEEP: the four SKOS schemes, the per-field failure messages, the fixture-per-row test pattern.

## Review Triage Log

**Pass 1 (quick lens), 2026-12-24:** 5 findings plus 1 coordinator finding: 0 high, 4 medium, 1 low, 0 false.

| # | Finding | Verdict | Route | Evidence / action |
|---|---------|---------|-------|-------------------|
| 1 | Any prov:Agent (even agent:claude) can confirm a tier | medium | patch | `sh:class prov:Agent` only; require prov:Person, type agent:susanne a prov:Person, add a test |
| 2 | Seeds carry Testbart/Ordagrant though nothing tested them | medium | patch | FR-TST-05: Testbart is "the claim we actually checked"; our verdicts rest on an assertion with `:citesData false`; delete from the real sayings |
| 3 | Our two verdicts link to the external verdict inconsistently and copy its tier fields | medium | patch | Same root cause as the coordinator finding: the external-field rule applied to our verdicts. Rule changed to fields OR derived-from verdict |
| 4 | Seed condition holds two conditions in one literal | low | patch | Model and README say one literal per condition; split |
| 5 | Unconfirmed-tier tests only delete the triple | medium | patch | Grouped with 1: the new non-person confirmer test covers it |
| C | Our verdicts duplicate LoC tier fields | medium | patch | Grouped with 3 |

## Verification

**Commands:**
- `uv run pytest -q` -- expected: all tests pass
- `uv run vaderlore-check` -- expected: exit 0, OK line now counting verdicts
