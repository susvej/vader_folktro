---
title: 'Summary and decision: should weather measurements live in the graph or beside it?'
ticket: spike-should-weather-measurements-live-in-the-graph-or-beside-it (2.1)
covers: [RT-07]
decides: [A-05]
feeds: ['2.2', '5.1']
status: signed-off
date: '2026-12-23'
---

# Summary and decision: spike 2.1 (RT-07)

Full report with sources: [weather-data-modelling.md](weather-data-modelling.md). Claims ledger: [claims.md](claims.md).

## Decision

**A-05 is confirmed, with two refinements.**

- **Raw series stay outside the graph, as files.** Each is described with **DCAT 3**: publisher, licence, access URL, date downloaded, and "processed by" provenance through **PROV-O**. This is how every open weather service examined works. SMHI, DWD and MET Norway serve files or JSON, and WMO WIS2 catalogues with GeoJSON. No met service was found keeping observations in RDF.
- **The graph stores derived results.** Each result is a `sosa:Observation` (SOSA 2017 core). Its `sosa:usedProcedure` is the script's method, and its `prov:wasGeneratedBy` is a run that records the script version and git commit. Its `prov:wasDerivedFrom` is the DCAT dataset, and a verdict points to it with `:supportedBy`.
- **R1. Bulk derived tables are also files, not triples.** Examples are all 366 calendar-day means, or full test output. They get the same DCAT + PROV description as raw series. Only the results a verdict cites or the site shows go into the graph.
- **R2. Four local terms fill the gaps** the standards leave: `:downloadedOn`, `:calendarDay`, `:sampleSize` and `:supportedBy`. They are declared in ticket 2.2.

## Vocabularies chosen

| Vocabulary | Used for |
|---|---|
| SOSA 2017 core (W3C Recommendation) | The shape of each derived result |
| PROV-O | Script, run, and "derived from" (already decided in FR-KG-09) |
| DCAT 3 | Raw series files and bulk derived files |
| CF standard names (NVS P07 IRIs) | What was measured, e.g. `air_temperature` |
| QUDT units | Units, e.g. `unit:DEG_C` |
| OWL-Time | The period a result covers |

Worked example: [examples/a-sosa-prov-dcat.ttl](examples/a-sosa-prov-dcat.ttl). It shows the Uppsala mean temperature for 2 February, 1722–2025. The value is illustrative, and the file parses with rdflib.

## Why the others were dropped

- **RDF Data Cube (runner-up):** [examples/b-rdf-data-cube.ttl](examples/b-rdf-data-cube.ttl). It is about three times cheaper per value (7 triples against 23). It pays off only for large, regular tables in the graph, and under R1 those stay in files. It also brings a structure definition, SDMX-RDF dependencies not maintained by W3C, and validators that are no longer maintained (none in Python). It fits mixed test statistics poorly. **Switch to it if** P2 must publish whole per-date tables as linked data or exchange them as SDMX.
- **Full SSN axioms:** they need an OWL reasoner and model sensors and systems, which derived results don't need.
- **SOSA 2023 additions** (`ObservationCollection`): still a W3C Working Draft (4 Dec 2026). Re-check from 2027-01-01, and adopt once it is a Recommendation.
- **WMO Codes Registry:** its code tables cover messages (BUFR/GRIB), WIGOS station metadata and WIS. A calendar-day mean or a test statistic needs none of these. Revisit if WIGOS station IDs are wanted.
- **DCAT-AP-SE / DCAT-AP HVD:** profiles for publishing to dataportal.se or data.europa.eu, which P1 does not do.
- **Local terms only:** scored almost level with SOSA (4.15 against 4.25), but it gives up interoperability for no saving. The result shape is the same, so switching later is cheap.

## Note for ticket 5.1

5.1 says "write per-date derived results into the graph". Under R1, that means **the per-date results that verdicts or pages use**, not all 366 days for every series. The full table becomes a DCAT-described derived file. 5.1's own verification case, the 2 February mean, is unaffected. I added a reference to this summary in 5.1. Its requirement text is unchanged, so you can decide whether to reword it.

## Open items, none of them blocking

- DCAT 3 and `spdx:checksum`: if DCAT 3 has it, replace `:sha256` (ticket 2.2).
- Open the canonical NVS page for `air_temperature` when coding 5.1.
- The illustrative −4.2 °C is replaced by the pipeline's real value in 5.1.

## Sign-off

Owner sign-off (A-05 confirmed with R1 and R2; SOSA 2017 + PROV-O + DCAT 3 + CF + QUDT; Data Cube is the named fallback):

`Signed off: Susanne (in chat)   Date: 2026-12-23`
