# Digest — round 2 (inline + one web-fetch helper), leads from round 1

Accessed: 2026-12-23.

| # | Claim | Source | Publisher | Pub date | Confidence | Class |
|---|---|---|---|---|---|---|
| 9 | `vocab-ssn-2023` latest is "W3C Working Draft 04 December 2026" on the Recommendation track (joint W3C/OGC, OGC 25-022); the "Latest Recommendation" is still the 2017 REC. Section 1.2 wrongly says "is a W3C Recommendation". Treat 2023 as draft. Overturns the "2023 is current recommendation" reading in claim 1. | https://www.w3.org/TR/vocab-ssn-2023/ (fetched) | W3C/OGC | 2026-12 | high | version |
| 10 | 2023 draft adds `sosa:ObservationCollection` ("set of Observations or ObservationCollections; collections may be nested"; "broadly corresponds with the class dcat:Dataset"); collection-level property values "summarize the values of the matching properties of the member observations"; "The results of collections of observations are often packaged in a 'data cube'." | https://www.w3.org/TR/vocab-ssn-2023/ | W3C/OGC | 2026-12 | high (verbatim) | pattern |
| 11 | SSN/SOSA 2017 is "W3C Recommendation 19 October 2017" (OGC 16-079). Procedure is "a workflow, protocol, plan, algorithm, or computational method specifying how to make an Observation" (verbatim, section 3). Observation = act of carrying out a Procedure "to estimate or calculate a value of a property of a FeatureOfInterest" (tool summary, not verbatim). | https://www.w3.org/TR/vocab-ssn/ (fetched) | W3C/OGC | 2017-10 | high (Procedure), medium (Observation wording) | version / pattern |
| 12 | WIS2 discovery metadata (WCMP2) is GeoJSON on OGC API – Records, not DCAT; SMHI has a WIS2 record (`urn:wmo:md:se-smhi:core.surface-based-observations.synop`). | https://wmo-im.github.io/wcmp2/standard/wcmp2-DRAFT.html ; https://wis2-gdc.weather.gc.ca/collections/wis2-discovery-metadata | WMO; ECCC | draft / live | medium (WCMP2 doc is draft) | landscape |
| 13 | MET Norway Frost: REST/JSON API over the observation archive (daily/monthly/yearly aggregates), client ID required; no RDF. | https://frost.met.no/howto.html | MET Norway | live | medium | landscape |
| 14 | DWD CDC: files (semicolon CSV in zip) per resolution, including `multi_annual` means; a DESCRIPTION PDF per dataset with a WMO-style dataset ID (`urn:wmo:md:de-dwd-cdc:…`); no RDF. | https://opendata.dwd.de/climate_environment/CDC/Readme_intro_CDC_ftp.txt | DWD | live | high | landscape |
| 15 | OGC API – EDR 1.2 (19-086r9, 2026) + CoverageJSON (OGC Community Standard 1.0, 21-069r2) are the current OGC route for serving weather data subsets as JSON. | https://docs.ogc.org/is/19-086r9/19-086r9.html ; https://docs.ogc.org/cs/21-069r2/21-069r2.html | OGC | 2026; 2023 | high | landscape |
| 16 | SMHI's catalogue metadata is ISO 19115/19139 XML (INSPIRE), not DCAT-AP-SE; DCAT-AP-SE is the Swedish DCAT profile used by dataportal.se. | https://opendata-catalog.smhi.se/md/0f0138d0-30cd-11ec-8216-93597db8ce1c ; https://diggsweden.github.io/DCAT-AP-SE/en | SMHI; Digg | live; 2020 | medium | landscape |
| 17 | DCAT-AP HVD: meteorological data is one of six HVD categories under EU Implementing Regulation 2023/138; HVD metadata must cite its ELI in `dcatap:applicableLegislation`. | https://interoperable-europe.ec.europa.eu/collection/semic-support-centre/solution/dcat-ap-hvd | EC / SEMIC | live | high | landscape |
| 18 | QB integrity constraints are SPARQL ASK queries in the spec; the original W3C GLD validators "are no longer maintained"; a TopBraid SHACL rendering (`datacube.shapes.ttl`) exists; no Python/rdflib QB validator found (NoSPA is Java, Swirrl's is Clojure). | https://www.w3.org/2011/gld/validator/qb ; https://github.com/yyz1989/NoSPA-RDF-Data-Cube-Validator | W3C; GitHub | 2014–; | medium | tooling |
| 19 | QB in practice uses the SDMX-RDF component vocabularies at purl.org/linked-data/sdmx/2009/ (e.g. `sdmx-dimension:refPeriod`, `sdmx-attribute:unitMeasure`), which are not W3C-maintained; a W3C "dx-qb" repo exists for later work. | https://www.w3.org/TR/vocab-data-cube/ ; https://w3c.github.io/dx-qb/ | W3C | 2014; n.d. | medium | maturity |
| 20 | CF `air_temperature` is NVS P07 term CFSN0023, defined as the bulk air temperature (not surface/skin); resolvable at `https://vocab.nerc.ac.uk/standard_name/air_temperature/`. | https://vocab.nerc.ac.uk/collection/P07/current/CFSN0025 (neighbour) ; search snippet | NOC/BODC | live | medium (canonical page not opened) | identifier |
| 21 | QUDT `unit:DEG_C` = http://qudt.org/vocab/unit/DEG_C (UCUM "Cel"); SSN examples use `qudt:QuantityValue` + `qudt:hasUnit` as `sosa:hasResult`. | https://qudt.org/vocab/unit/DEG_C | QUDT.org | live | high | identifier |

## Leads not followed (out of scope / budget)
- dataportal.se RDF export for SMHI (does SMHI publish DCAT-AP-SE at all?).
- QB4ST, SDMX 3 → RDF.

## Looked for, not found
- Any national met service publishing observations or climatologies as RDF today (only research prototypes: Met Office 2013 PoC, ACORN-SAT cube).
- A Python QB validator.
