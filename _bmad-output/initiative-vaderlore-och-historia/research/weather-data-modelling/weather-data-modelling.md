---
title: 'Technical research: vocabularies for weather observations and derived results'
type: 'technical'
topic: 'Vocabularies for weather observations and derived statistical results in a small RDF graph'
decision: 'Confirm or replace A-05 (hybrid pattern) and choose vocabularies for FR-KG-11 / FR-DAT-01'
source: 'native run (inline), ticket spike-should-weather-measurements-live-in-the-graph-or-beside-it'
status: complete
shape: select
preset: 'standard'
validation: 'normal'
created: '2026-12-23'
updated: '2026-12-23'
claims_verified: 6
claims_unverified: 4
---

# Technical research: vocabularies for weather observations and derived results

**Decision this research serves:** Should A-05 be confirmed or replaced? A-05 is the hybrid pattern: raw series stay as files described with DCAT, and the graph holds only derived results. Which vocabularies should FR-KG-11 and FR-DAT-01 use? Downstream: ticket 2.2 (namespace and file layout) and ticket 5.1 (series to derived results).

## Executive summary

**Confirm A-05, with two refinements.** Describe results with the core terms of the **SOSA 2017 Recommendation**. Record provenance with **PROV-O**. Describe files with **DCAT 3**. Name the measured quantity with **CF standard names** (as NVS IRIs), and give units with **QUDT**. Drop **RDF Data Cube** for P1. It is the runner-up, and it wins only if the site later has to publish whole tables as linked data. Drop the **WMO Codes Registry** and the full **SSN** axioms too.

What drives this:

1. **No open weather service keeps observations in RDF.** SMHI, DWD and MET Norway serve files or JSON APIs [11][12][13]. WMO WIS2 catalogues them with GeoJSON records, not DCAT [14]. OGC's current serving route is EDR plus CoverageJSON [15][16]. The only RDF weather cubes found are research prototypes: the Met Office proof of concept from 2013 and the ACORN-SAT Linked Sensor Data Cube [4][5]. Keeping raw series as files matches how the field actually works, which is A-05 part 1.
2. **SOSA's Procedure explicitly covers "algorithm, or computational method"** [1]. So a script that computes a mean is a legitimate SOSA procedure, and the computed value is a legitimate SOSA observation. That puts the derived result, the script and the PROV link to the verdict in one small pattern.
3. **The Data Cube costs more than it gives at this size.** It needs a data structure definition and the SDMX-RDF component vocabularies, which are not maintained by W3C [3]. Its validators "are no longer maintained", and no Python validator exists [17][18]. It earns that overhead only for large, regular tables. Under A-05, those tables stay as files anyway.

**Biggest caveat:** a minimal *local* vocabulary scored almost as high as SOSA (4.15 against 4.25 in the matrix below). SOSA wins mainly on interoperability. That is a real but modest benefit for a one-person project. The hedge is cheap: the result shape is the same either way, so moving between the two later is a find-and-replace.

**Refinements to A-05:**

- **R1. Bulk derived tables are files too.** Examples are all 366 calendar-day means, or full test output. Describe each with DCAT plus `prov:wasDerivedFrom`, exactly as for raw series. The graph holds only the derived results that a verdict cites or the site shows. This keeps the graph small, which serves the one-person constraint.
- **R2. A few local terms fill the gaps.** DCAT has no "date downloaded" property, and SOSA has no "calendar day" or "sample size". Declare these few local terms, such as `:downloadedOn`, `:calendarDay`, `:sampleSize` and `:supportedBy`, under the project namespace in ticket 2.2. Do not reach for a further vocabulary.

## D1 — How open weather databases model and serve data

| Service | How it serves data | Metadata | RDF? |
|---|---|---|---|
| SMHI metobs | REST, JSON/XML; CSV for the corrected archive; no key; CC BY 4.0 [11] | ISO 19115/19139 XML (INSPIRE) [21]; a WIS2 record [14] | No |
| DWD CDC | Zipped semicolon-CSV files per resolution, including `multi_annual` means [12] | One DESCRIPTION PDF per dataset, with a WMO-style ID `urn:wmo:md:de-dwd-cdc:…` [12] | No |
| MET Norway Frost | REST/JSON; daily, monthly and yearly aggregates; client ID needed [13] | API docs | No |
| WMO WIS2 | Data stays with each centre | WCMP2 = GeoJSON on OGC API – Records (the spec is still a draft) [14] | No |
| OGC route | EDR 1.2 queries returning CoverageJSON [15][16] | OGC API collections | No |
| Research prototypes | Met Office forecasts as a QB cube (2013) [4]; ACORN-SAT as SSN + QB [5] | In-graph | Yes |

**Finding:** the field keeps series as files or APIs, and describes them with catalogue metadata: ISO, GeoJSON or DCAT-AP in the EU. That matches A-05 part 1. No met service puts observations into a graph. Aggregates such as normals are published as more files (DWD `multi_annual`) [12]. That supports refinement R1. In the EU, DCAT-AP HVD makes meteorological data a "high-value" category [19], and DCAT-AP-SE is the Swedish portal profile [20]. Both matter to publishers that feed portals, which P1 does not do.

## D2 — The vocabularies: fit, maturity, tooling, size

| Vocabulary | Role here | Maturity (status, verified) | Tooling for Turtle-in-git | Size used | Fit for derived results | Verdict |
|---|---|---|---|---|---|---|
| **SOSA (2017 core)** | Shape of each derived result | W3C Rec + OGC 16-079, 19 Oct 2017 [1]. The 2023 edition is still a **Working Draft** (4 Dec 2026) [2] | Plain RDFS; rdflib parses it; constraints are SHACL we write; no reasoner needed | About 9 terms | Good. Procedure = "algorithm, or computational method" [1]; one result node per observation | **Keep** |
| SSN (full axioms) | Sensor and system detail | Same as above | Needs OWL reasoning to pay off | Large | Nothing a derived result needs | Drop |
| SOSA 2023 additions (`ObservationCollection`, `StatisticalSample`) | Grouping results | Draft [2] | Same as SOSA | Small | `ObservationCollection` "broadly corresponds with dcat:Dataset", and its values summarise its members [2] | **Wait.** Revisit when it becomes a Recommendation |
| **RDF Data Cube (QB)** | Tables of per-date values | W3C Rec, 16 Jan 2014 [3]; not revised since | Integrity constraints are SPARQL ASK; the validators are "no longer maintained" [17]; NoSPA is Java [18]; no Python validator | Data structure definition plus SDMX-RDF components (purl.org, not W3C) | Good for regular tables; poor for mixed test statistics | **Runner-up**, dropped for P1 |
| **DCAT 3** | Raw and bulk-derived files | W3C Rec, 22 Aug 2024; adds `DatasetSeries` and versioning [6] | Plain RDF; DCAT-AP shapes exist | About 8 terms | Not for values; for files | **Keep** (A-05 part 1) |
| DCAT-AP-SE / DCAT-AP HVD | Profiles for publishing to portals | DCAT-AP-SE 2.0 (2020), 3.x in progress [20]; HVD under EU Regulation 2023/138 [19] | SHACL shapes from SEMIC and Digg | Profile | Only for publishing to dataportal.se or data.europa.eu | Drop for P1 |
| **CF standard names (NVS P07)** | IRI for the observed property | Community standard; SKOS on NVS; making SKOS the official CF source is only proposed [8] | Resolvable IRIs, e.g. `vocab.nerc.ac.uk/standard_name/air_temperature/` [9] | One IRI per quantity | `air_temperature` = bulk air temperature (not skin temperature) [9] | **Keep** (as identifiers only) |
| WMO Codes Registry | Code tables (BUFR/GRIB, WIGOS, WIS) | Live, run by the Met Office for WMO; SKOS; SPARQL [7] | Resolvable IRIs | Large | Nothing a calendar-day mean or test statistic needs | Drop. Revisit if WIGOS station IDs are wanted |
| QUDT units | Unit of a value | Live; `unit:DEG_C` (UCUM "Cel") [10] | Resolvable IRIs; used in SSN examples [10] | One IRI per unit | Direct | **Keep** |
| PROV-O | Script, run, "derived from" | W3C Rec (2013); already decided in FR-KG-09 | rdflib | About 8 terms | Direct; `sosa:Procedure` doubles as `prov:Plan` | **Keep** (already decided) |

## D3 — Fit for a small graph of derived results (Turtle in git)

Both finalists were written out for the same result: the Uppsala mean temperature for 2 February, over 1722–2025. The value −4.2 °C is illustrative only, not computed. Both files parse with rdflib. The table compares them; the counts were measured on the files.

| | A: SOSA + PROV + DCAT ([examples/a-sosa-prov-dcat.ttl](examples/a-sosa-prov-dcat.ttl)) | B: Data Cube ([examples/b-rdf-data-cube.ttl](examples/b-rdf-data-cube.ttl)) |
|---|---|---|
| Whole file | 60 triples, 39 distinct predicates (includes the DCAT, script and run nodes) | 56 triples, 25 predicates (includes the one-off data structure definition; reuses A's DCAT, script and run nodes) |
| Cost of one more result | **23 triples** (concise bounded description) | **7 triples** |
| One-off overhead | None beyond the procedure and run nodes | Data structure definition, about 20 triples, plus the SDMX-RDF dependency |
| Test statistics (statistic, p-value, n, test name) | Same shape: the procedure = the test, the result = a node holding the values | Needs a second data structure definition per test type, or the measure-dimension pattern |
| Link to the verdict and the script | Direct: `prov:wasGeneratedBy` and `sosa:usedProcedure` on each result | At dataset level; observations inherit it implicitly |
| Validation | SHACL shapes we write; pyshacl | QB integrity constraints; no maintained Python tool [17][18] |

**Reading:** QB is about three times cheaper per value. It would win for a graph holding thousands of regular values. Refinement R1 keeps those values in files. What stays in the graph are the few dozen to few hundred results that verdicts cite, and they are mixed: means, anomalies, test statistics. For mixed results that each carry their own provenance, A is simpler to write, read and validate.

**Weighted matrix.** Weights come from the ticket's constraints and were logged before the research ran. Scores are 1–5.

| Criterion (weight) | SOSA + PROV | Data Cube + PROV | Local terms + PROV |
|---|---|---|---|
| Fit for mixed derived results (0.35) | 4 | 3 | 5 |
| Provenance to script and verdict (0.25) | 5 | 4 | 4 |
| Small footprint for one maintainer (0.20) | 4 | 2 | 5 |
| Tooling: rdflib, pyshacl (0.10) | 4 | 2 | 3 |
| Interoperability with weather and standards work (0.10) | 4 | 3 | 1 |
| **Weighted total** | **4.25** | **2.95** | **4.15** |

The hard gates are plain Turtle with no store or reasoner, a stable W3C/WMO backing, and one-person upkeep. All three pass the first and third. On stability, the local option has no backing, and SOSA passes only if we stay on the 2017 terms.

## Cross-dimension insights

- **The field's practice and the vocabulary costs point the same way.** Met services keep bulk data in files (D1). Data Cube's cost is justified only for bulk data in the graph (D3). So A-05 plus R1 removes the one case where Data Cube would have won.
- **SOSA 2023 would close the last gap, but not yet.** `ObservationCollection` would let a set of calendar-day means be one graph node that maps to `dcat:Dataset` [2]. That draft term is the bridge between A-05's two halves, and adopting it is a one-line change once the edition is a Recommendation.

## Recommendations

1. **Confirm A-05 with R1 and R2.** This feeds ticket 5.1 and the brief's FR-KG-11, and A-05 is now closed. Confidence: high. It rests on primary specifications and official service documentation.
2. **Ticket 2.2:** lay out folders for `dataset/`, `procedure/`, `run/`, `result/` and `place/`, as in example A. Declare the four local terms in one small `vocab.ttl`. Confidence: medium. This is a design choice, not a finding.
3. **Ticket 5.1:** the pipeline writes one SOSA observation per cited result. It writes one PROV activity per run, carrying the script's version and git commit. Bulk outputs become `dcat:Distribution` files. Confidence: high.
4. **Write SHACL shapes for the result pattern** as part of ticket 5.1, and check them with pyshacl in CI. Confidence: medium.
5. **Keep Data Cube as the named fallback.** Switch if P2 must publish whole per-date tables as linked data or exchange them as SDMX. Confidence: medium.

## Open questions

- Does DCAT 3 already offer a checksum property on `dcat:Distribution` (`spdx:checksum`)? If it does, drop `:sha256`. Resolve this in ticket 2.2 by reading DCAT 3 §6.
- Does SMHI publish DCAT-AP-SE records on dataportal.se? This is not needed for P1. Check if the project ever publishes to the portal.
- When does SSN/SOSA 2023 become a Recommendation? Re-check the status of [2] in six months.
- The canonical NVS page for `air_temperature` was not opened. Only a neighbouring entry and a search snippet were seen [9]. Open it when coding ticket 5.1.

## Source appendix

| n | Supports | Publisher | Pub date | Accessed | Confidence |
|---|---|---|---|---|---|
| [1] | SOSA 2017 status; Procedure = "algorithm, or computational method" | [W3C/OGC: SSN 2017](https://www.w3.org/TR/vocab-ssn/) | 2017-10 | 2026-12-23 | high |
| [2] | SOSA 2023 is a Working Draft; ObservationCollection | [W3C/OGC: SSN 2023 Edition](https://www.w3.org/TR/vocab-ssn-2023/) | 2026-12 | 2026-12-23 | high |
| [3] | QB Recommendation 2014; SDMX basis | [W3C: RDF Data Cube](https://www.w3.org/TR/vocab-data-cube/) | 2014-01 | 2026-12-23 | high |
| [4] | Met Office QB forecast proof of concept | [W3C GLD WG: Met Office case study](https://lists.w3.org/Archives/Public/public-gld-wg/2013May/att-0135/w3c-gld-qbucr-metoffice.html) | 2013-05 | 2026-12-23 | medium |
| [5] | ACORN-SAT SSN + QB cube | [Semantic Web Journal: Lefort et al.](https://semantic-web-journal.net/system/files/swj1313.pdf) | ~2016 | 2026-12-23 | medium |
| [6] | DCAT 3 Recommendation; DatasetSeries | [W3C: DCAT 3](https://www.w3.org/TR/vocab-dcat-3/) | 2024-08 | 2026-12-23 | high |
| [7] | WMO Codes Registry: SKOS, registers | [WMO: codes.wmo.int](https://codes.wmo.int/) | live | 2026-12-23 | high |
| [8] | CF names as SKOS in NVS P07 | [CF community: 2020 workshop](https://cf-convention.github.io/Meetings/2020-workshop/CF_2020_standard_names_presentation.pdf) | 2020 | 2026-12-23 | medium |
| [9] | `air_temperature` IRI and definition | [NOC/BODC: NVS P07](https://vocab.nerc.ac.uk/collection/P07/current/CFSN0025) | live | 2026-12-23 | medium |
| [10] | QUDT `unit:DEG_C` | [QUDT.org](https://qudt.org/vocab/unit/DEG_C) | live | 2026-12-23 | high |
| [11] | SMHI metobs API | [SMHI: metobs API docs](https://opendata.smhi.se/apidocs/metobs) | live | 2026-12-23 | high |
| [12] | DWD CDC files and metadata | [DWD: CDC readme](https://opendata.dwd.de/climate_environment/CDC/Readme_intro_CDC_ftp.txt) | live | 2026-12-23 | high |
| [13] | MET Norway Frost API | [MET Norway: Frost how-to](https://frost.met.no/howto.html) | live | 2026-12-23 | medium |
| [14] | WIS2 WCMP2 = GeoJSON / OGC API – Records; SMHI WIS2 record | [WMO: WCMP2 draft](https://wmo-im.github.io/wcmp2/standard/wcmp2-DRAFT.html) | draft | 2026-12-23 | medium |
| [15] | OGC API – EDR 1.2 | [OGC: 19-086r9](https://docs.ogc.org/is/19-086r9/19-086r9.html) | 2026 | 2026-12-23 | high |
| [16] | CoverageJSON 1.0 | [OGC: 21-069r2](https://docs.ogc.org/cs/21-069r2/21-069r2.html) | 2023 | 2026-12-23 | high |
| [17] | QB validators no longer maintained; SHACL shapes file | [W3C: GLD validator](https://www.w3.org/2011/gld/validator/qb) | 2014– | 2026-12-23 | medium |
| [18] | NoSPA QB validator (Java) | [GitHub: NoSPA](https://github.com/yyz1989/NoSPA-RDF-Data-Cube-Validator) | n.d. | 2026-12-23 | medium |
| [19] | DCAT-AP HVD; meteorological category | [EC/SEMIC: DCAT-AP HVD](https://interoperable-europe.ec.europa.eu/collection/semic-support-centre/solution/dcat-ap-hvd) | live | 2026-12-23 | high |
| [20] | DCAT-AP-SE profile | [Digg: DCAT-AP-SE](https://diggsweden.github.io/DCAT-AP-SE/en) | 2020 | 2026-12-23 | medium |
| [21] | SMHI catalogue metadata is ISO XML | [SMHI: open data catalogue record](https://opendata-catalog.smhi.se/md/0f0138d0-30cd-11ec-8216-93597db8ce1c) | live | 2026-12-23 | medium |

## Staleness map

The re-check dates below were computed by `recon_kit staleness`. The windows are: versions 1 month, tooling and identifiers 6 months, landscape 12 months, patterns 24 months.

| Claim | Class | Re-check |
|---|---|---|
| [2] SSN 2023 is still a Working Draft | version | 2027-01-01 |
| [1] [3] [6] Status of SOSA 2017, QB and DCAT 3 | version | 2027-01-01 |
| [17] No maintained Python validator for QB | tooling | 2027-06-01 |
| [9] IRI for CF `air_temperature` | identifier | 2027-06-01 |
| [11] [12] [14] Met services serve files and JSON, not RDF | landscape | 2027-12-01 |
| [4] Only research prototypes use RDF weather cubes | pattern | 2028-12-01 |

The earliest re-check is **2027-01-01**: the status of SSN 2023. That is the one change that would alter a recommendation, because adopting `ObservationCollection` depends on it. Like any selection report, this one should be refreshed within two quarters before anyone acts on the runner-up.
