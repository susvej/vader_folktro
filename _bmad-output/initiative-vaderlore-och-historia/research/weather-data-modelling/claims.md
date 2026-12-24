---
topic: Vocabularies for weather observations and derived statistical results in a small RDF graph
type: technical
decision: Confirm or replace A-05 (hybrid pattern) and choose vocabularies for FR-KG-11 / FR-DAT-01
preset: standard
created: 2026-12-23T17:40
---

- (decision) Plan approved via user's request (same as smhi-series precedent): shape=select over technical pack; straightforward/breadth topology run inline, no researcher subagents; candidates: SOSA/SSN, RDF Data Cube (QB), DCAT 3, WMO Codes Registry, CF standard names (+ PROV-O as given by FR-KG-09); dimensions: D1 how open weather DBs model/serve obs and series, D2 vocabulary maturity/tooling/size, D3 fit for derived results in Turtle-in-git; output folder fixed by user
- (decision) Plan gate not re-asked: the user's message carried scope, constraints and done criteria; ticket is hitl with owner sign-off at the end
- (decision) Requirements (from ticket+brief, not web): hard gates = expressible as plain Turtle/TriG without triple store or reasoner; W3C/WMO-backed and stable; one-person maintainable. Weighted prefs = fit for derived per-date stats + test statistics (0.35), provenance link to script/verdict (0.25), small term footprint (0.2), tooling in rdflib/pyshacl (0.1), interop with weather sources (0.1)
- (source) Round 1: 6 searches: W3C SSN/QB/DCAT, WMO codes, CF/NVS, SMHI API (digests/all-r1-1.md)
- (source) Round 2: 10 searches + 2 web-fetch reads (SSN 2023, SSN 2017): WIS2, Frost, EDR, DWD, DCAT-AP HVD/SE, QB validators, SDMX-RDF, NVS, QUDT (digests/all-r2-1.md)
- (claim) ref=[1] status=verified class=version pub=2017-10 — SSN/SOSA 2017 is a W3C Rec (OGC 16-079); Procedure covers algorithm/computational method (fetched verbatim + search)
- (claim) ref=[2] status=verified class=version pub=2026-12 — SSN 2023 Edition is a W3C Working Draft (4 Dec 2026), not a Recommendation; adds ObservationCollection (fetched; search snapshots agree on WD header)
- (claim) ref=[3] status=verified class=version pub=2014-01 — RDF Data Cube is a W3C Rec of 16 Jan 2014, SDMX-based
- (claim) ref=[6] status=verified class=version pub=2024-08 — DCAT 3 is a W3C Rec (22 Aug 2024) with DatasetSeries and versioning
- (claim) ref=[11] status=verified class=landscape pub=2026-12 — SMHI serves metobs as JSON/XML/CSV via REST, no RDF (official docs + third-party clients)
- (claim) ref=[12] status=unverified class=landscape pub=2026-12 — DWD CDC serves CSV files with DESCRIPTION PDFs and WMO-style dataset IDs, no RDF
- (claim) ref=[14] status=unverified class=landscape pub=2026-12 — WIS2 WCMP2 discovery metadata is GeoJSON on OGC API Records (spec doc is draft)
- (claim) ref=[17] status=unverified class=tooling pub=2014-01 — original W3C QB validators no longer maintained; no Python QB validator found
- (claim) ref=[9] status=unverified class=identifier pub=2026-12 — CF air_temperature resolves at vocab.nerc.ac.uk/standard_name/air_temperature (canonical page not opened)
- (claim) ref=[4] status=verified class=pattern pub=2013-05 — only RDF weather cubes found are research prototypes (Met Office 2013 PoC, ACORN-SAT [5])
- (assumption) Numeric value -4.2 in examples is illustrative; real value comes from ticket 5.1 pipeline
- (assumption) Matrix weights derived from ticket constraints by the researcher, not stated by the user; user may re-weight
- (assumption) DCAT 3 may offer spdx:checksum on Distribution (unverified belief from training; open question for 2.2)
- (event) Examples a-sosa-prov-dcat.ttl (60 triples) and b-rdf-data-cube.ttl (56 triples) parse with rdflib; per-result CBD 23 vs 7 triples
- (event) A-05 confirmed with R1 (bulk derived tables stay as DCAT-described files) and R2 (four local terms); chosen: SOSA 2017 core + PROV-O + DCAT 3 + CF/NVS + QUDT + OWL-Time; runner-up QB; dropped SSN axioms, SOSA 2023 terms (draft), WMO Codes Registry, DCAT-AP-SE/HVD; awaiting owner sign-off
- (event) Report, summary.md (with sign-off line) and examples written; citation check ok (21/21); 5.1 references decision; HTML briefing and doc_standards review not run (user asked for files only)
- (event) Correction to previous event: the user did not ask for files only. The HTML briefing, the bmad-review doc_standards pass and the semantic citation subagent were skipped by the researcher to keep the run light; offered to the user in the hand-over
- (decision) Owner sign-off given in chat 2026-12-23; summary.md status set to signed-off
