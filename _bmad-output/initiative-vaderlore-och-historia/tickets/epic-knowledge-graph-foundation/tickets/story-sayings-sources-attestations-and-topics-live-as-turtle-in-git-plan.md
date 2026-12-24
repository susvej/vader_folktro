---
title: 'Sayings, sources, attestations and topics live as Turtle in git and pass a build check'
type: feature
ticket: '2'
created: '2026-12-24'
status: built
baseline_revision: '78373271566cc4174f4c66edae67d608d49a811b'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/research/weather-data-modelling/summary.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-KG-01, FR-KG-02, FR-KG-03, FR-KG-04, FR-KG-06, FR-KG-09, NFR-LANG-02, NFR-DUR-01; INV-2, INV-6

**Problem:** The repository has no graph, model or check yet, so no content can be added and nothing downstream (verdicts 2.3, events 2.4, the site 2.5, history events 6.2) can start.

**Approach:** Add the sayings ontology, a SKOS topic scheme, a seed saying pair in Swedish and English with one attestation each, and a build check that validates the Turtle files (SHACL shapes plus a few scripted rules) and fails naming the offending node.

## Boundaries & Constraints

**Always:** INV-2: every saying, attestation and source carries a source and a licence. INV-6: the Turtle/TriG files in git are the only content store. Every text literal carries a language tag. IRIs use the placeholder base `https://example.org/vaderlore/` (OQ-09) from one place, so the base can be swapped before 2.5 deploys. Declare the four local terms from spike 2.1 R2 (`:downloadedOn`, `:calendarDay`, `:sampleSize`, `:supportedBy`) in the ontology.

**Never:** No triple store or SPARQL endpoint. No `:derivedFrom` (epic-later-ideas). No verdict nodes or verdict scale (2.3). No event class, dates or climate periods (2.4). No site build or HTML (2.5). No seed text copied from a modern site; quotes only from the public-domain sources the plan names.

**Decisions (builder, 2026-12-24):** Toolchain is Python 3.12 with uv, rdflib, pySHACL and pytest; the 2.5 site build will also be Python. The seed pair is the red-sky saying of Matthew 16:2–3: English from the King James Bible (1611), Swedish from Bibeln 1917, both public domain, with the wording checked against an online copy at implementation. **Modelling gate:** implementation stops after phase A (ontology, shapes, topics and the red-sky sample data) so the builder can approve the modelling; phase B (loader, check script, tests, README) starts only after that approval.

**Modelling review (builder, 2026-12-24), phase A approved with these changes:**
- `:hasTopic` is one-to-many: every saying has at least one topic. For now each topic is a short English text literal (@en), not a SKOS concept, and sayings and events share a topic by the same text. Once the content is in, the topics are reviewed and turned into a controlled list (enum). Until then the SKOS scheme and Wikidata alignment of FR-KG-04 are deferred.
- The King James attestation keeps 1611, the date of the work; `:hasEdition` says the text is the later standard spelling.
- Translations record who made them (`:translatedBy`, required when `:swedishText` is present) and optionally who checked them (`:translationCheckedBy`).
- A saying's `:hasText` may join the quoted parts of a verse with "…"; the verbatim wording stays on the attestation.
- `:hasID` is typed `xsd:token`; the language-tag rule skips `graph/shapes/`; provenance is stated twice where no reasoner would infer it; `:attests` requires a `:Saying` until 2.4.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-KG-03 | Symmetric variants | Swedish saying asserted `:variantOf` the English one only | Variants of the English saying include the Swedish one | No error expected |
| FR-KG-02 | Duplicate ID | Two sayings with the same `:hasID` | Check fails, naming both nodes | Non-zero exit |
| NFR-LANG-02 | Missing tag | An `rdfs:label` (any text literal) with no language tag | Check fails, naming the node | Non-zero exit |
| FR-KG-09 | Missing licence | An attestation with no `dct:license` | Check fails, naming the attestation | Non-zero exit |
| FR-KG-04 | Topics | A saying with two English topic texts; a saying with none | First passes; second fails, naming the saying | Non-zero exit |
| FR-KG-06 | Incomplete attestation | Attestation missing locator, date, original or (for non-sv original) Swedish translation | Check fails, naming the node | Non-zero exit |

</frozen-after-approval>

## Code Map

The repository has no code. New files only; nothing to reuse except the prefix set in `_bmad-output/initiative-vaderlore-och-historia/research/weather-data-modelling/examples/a-sosa-prov-dcat.ttl` (keep the same base and prefixes).

## Tasks & Acceptance

**Execution — phase A (stop here for the builder's modelling review):**
- [x] `pyproject.toml`, `.gitignore` -- uv project, Python 3.12, deps rdflib, pyshacl; dev dep pytest -- the toolchain for the check and later the site build
- [x] `graph/ontology/vaderlore.ttl` -- classes `:Saying`, `:Source`, `:Attestation`; properties `:hasID`, `:hasPrimarySource`, `:hasTopic`, `:hasTruthVerdict`, `:hasTruthComment`, `:hasPossibleTestMethod`, `:variantOf` (`owl:SymmetricProperty`), `:hasTitle` and bibliographic datatype properties, attestation properties, R2 terms -- FR-KG-02/03/06
- [x] `graph/shapes/shapes.ttl` -- SHACL: saying has one `:hasID` and a primary source; attestation complete; licence and PROV on saying/attestation/source -- FR-KG-02/06/09
- [x] ~~`graph/topics/topics.ttl`~~ -- removed at the modelling review: topics are English text on each saying for now; `graph/agents/agents.ttl` holds translator agents -- FR-KG-04
- [x] `graph/sources/*.ttl`, `graph/sayings/*.ttl` -- the seed pair with one attestation each -- verify case

**Execution — phase B (after the builder approves phase A):**

- [x] `src/vaderlore/graph.py` -- load all `graph/**/*.ttl` into one graph; `variants_of(iri)` honouring symmetry -- FR-KG-01/03
- [x] `src/vaderlore/check.py` -- `uv run vaderlore-check`: SHACL plus scripted rules (unique `:hasID` across the graph; every literal of type string/langString has a language tag); prints each failing node, exits 1 -- NFR-LANG-02, FR-KG-02/09
- [x] `tests/test_check.py`, `tests/fixtures/` -- one test per I/O matrix row, using small fixture graphs, plus a test that the real `graph/` passes -- matrix coverage
- [x] `README.md` -- how to add content and run the check; every content change is a commit -- NFR-DUR-01

**Acceptance Criteria:**
- FR-KG-01: The repository shall hold content only under `graph/` as Turtle files.
- Verify case: WHEN the check runs on the committed graph, it shall pass; WHEN one licence triple of the English attestation is removed, it shall fail and name that attestation.

## Design Notes

- Licence: `dct:license <IRI>`; source: `dct:source` or `:hasPrimarySource`; provenance: `prov:wasDerivedFrom` / `prov:wasAttributedTo` to the source. Public-domain sources use `https://creativecommons.org/publicdomain/mark/1.0/`.
- Attestation shape: `:attests` the saying, `:hasSource`, `:locator` (page or verse), `:attestedDate` (`xsd:gYear`), `:originalText` (tagged), `:swedishText` @sv required only when the original is not @sv.
- The language-tag rule is scripted, not SHACL, so it covers every literal in every file without listing properties. Typed non-string literals (dates, integers, IRIs) are exempt.
- Symmetry is computed in `variants_of` (both directions), with no reasoner.

## Verification

**Commands:**
- `uv run pytest -q` -- expected: all tests pass
- `uv run vaderlore-check` -- expected: exit 0, "OK" with node counts

## Review Triage Log

**Pass 1 (quick lens), 2026-12-24:** 12 findings: 0 high, 4 medium, 4 low, 3 false, 1 deferred.

| # | Finding | Verdict | Route | Evidence / action |
|---|---------|---------|-------|-------------------|
| 1 | KJV wording "lowering" probably modernised from "lowring" | false | reject | Gutenberg #10 (pg10.txt, fetched 2026-12-24) reads "for the sky is red and lowering" at 16:3; the text is verbatim |
| 2 | Saying `prov:wasDerivedFrom` accepts any IRI, so no attestation is required | medium | patch | Shape has only `sh:nodeKind sh:IRI`; add `sh:class :Attestation` |
| 3 | Language-tag rule exempts any non-xsd:string datatype | medium | patch | `o.datatype in (None, XSD.string)` lets `^^xsd:normalizedString` pass; switch to an allowlist |
| 4 | Base IRI not in one place: `variants_of`, tests default to placeholder | medium | patch | `load()` rebases but `variants_of` defaults to `PLACEHOLDER_BASE`; default to `configured_base()` |
| 5 | Non-.ttl files under graph/ skipped silently | medium | patch | `rglob("*.ttl")` only; check must fail on other files |
| 6 | Shapes exclusion compares unresolved paths | low | patch | `shapes_dir in path.parents` without `resolve()` |
| 7 | Duplicate-ID message wrong when one node repeats a slug | low | patch | grouped as a list, not a set; SHACL maxCount also catches it |
| 8 | Empty shapes pass in `check()`/`check_graph()` | low | patch | guard only in `main()` |
| 9 | Story file 2.2 still lists the SKOS/Wikidata topic requirements | false | reject | Not a code defect; the build never writes ticket files. The builder's change is in the frozen decisions and deferred-work.md; the ticket text is for the product owner to update |
| 10 | Public Domain Mark on the KJV attestation also covers Claude's new Swedish translation | medium | defer | Real: PDM labels existing public-domain works, not new text. Needs a builder decision on how to license translations (model change); deferred and raised at presentation |
| 11 | `owl:versionInfo` still says draft for review | low | patch | trivial wording fix |
| 12 | `uv.lock` missing from the diff | false | reject | Excluded from the review diff on purpose as generated; it is committed with the change |
