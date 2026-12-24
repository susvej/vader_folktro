# Digest — round 1 (inline), D1–D3 broad pass

Accessed: 2026-12-23. Surface: harness web search (standard).

| # | Claim | Source | Publisher | Pub date | Confidence | Class |
|---|---|---|---|---|---|---|
| 1 | SSN/SOSA 2023 Edition is published as a joint W3C/OGC document; SOSA ontology IRI `http://www.w3.org/ns/sosa/`, version IRI `.../sosa/2023/`; SOSA is the lightweight core, SSN adds axioms; 2017 descriptions remain compatible. Indexed snapshots are 2026 Working Drafts that call themselves a Recommendation, so the formal status is muddled. | https://www.w3.org/TR/2026/WD-vocab-ssn-2023-20261007/ | W3C/OGC | 2026-10 | medium (status), high (namespaces) | version/compatibility |
| 2 | RDF Data Cube (QB) became a W3C Recommendation on 16 Jan 2014; it is built on the SDMX 2.0 information model and covers only publication of multi-dimensional data. | https://www.w3.org/TR/2014/REC-vocab-data-cube-20140116/ | W3C | 2014-01 | high | version |
| 3 | Met Office proof of concept published site-specific forecasts as a QB cube (time, location dimensions); warns that qb:Observation is not the same as an ISO 19156 O&M observation. | https://lists.w3.org/Archives/Public/public-gld-wg/2013May/att-0135/w3c-gld-qbucr-metoffice.html | W3C GLD WG / Met Office | 2013-05 | medium (old) | pattern |
| 4 | Lefort et al. built a "Linked Sensor Data Cube" combining SSN and QB on the Australian ACORN-SAT homogenised temperature dataset. | https://semantic-web-journal.net/system/files/swj1313.pdf | Semantic Web Journal | ~2016 | medium | pattern |
| 5 | DCAT 3 is a W3C Recommendation (22 Aug 2024); adds dataset series (`dcat:DatasetSeries`) and versioning; backward compatible with DCAT 2. | https://www.w3.org/TR/vocab-dcat-3/ | W3C | 2024-08 | high | version |
| 6 | WMO Codes Registry (codes.wmo.int) publishes WMO code tables as SKOS concepts at resolvable HTTP URIs; run by the Met Office for WMO; stable registers include wmdr (WIGOS metadata) and wis; has a SPARQL endpoint. | https://codes.wmo.int/ | WMO | live | high | landscape |
| 7 | CF standard names are published as SKOS concepts in NERC Vocabulary Server collection P07, resolvable at `vocab.nerc.ac.uk/standard_name/{name}/`; making SKOS the official source was proposed in 2024 but not confirmed. | https://cf-convention.github.io/Meetings/2020-workshop/CF_2020_standard_names_presentation.pdf ; https://zenodo.org/records/14217976 | CF community / NOC-BODC | 2020; 2024-09 | medium | landscape |
| 8 | SMHI metobs is a REST API (JSON/XML, CSV for corrected archive), no key, CC BY 4.0; no RDF. | https://opendata.smhi.se/apidocs/metobs | SMHI | live | high | landscape |

## Leads
- How do big open services (DWD, MET Norway Frost, NOAA, WMO WIS2, OGC EDR) serve data? Expect: files/APIs + JSON metadata, not RDF.
- WIS2 discovery metadata (WCMP2) — is it DCAT or GeoJSON?
- SOSA 2023 status: confirm on vocab-ssn-2023 latest page.
- Is there a SOSA ↔ QB or SOSA ObservationCollection pattern for aggregated / statistical results?
- QB integrity-constraint tooling (SHACL? SPARQL ASK).

## Looked for, not found
- A current weather-specific QB profile from a met service.
