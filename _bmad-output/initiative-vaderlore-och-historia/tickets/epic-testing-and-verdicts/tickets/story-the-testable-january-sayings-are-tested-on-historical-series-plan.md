---
title: 'The testable January sayings are tested on historical series'
type: feature
ticket: '7'
created: '2026-12-27'
status: draft
risk: high
review: ''
context:
  - _bmad-output/initiative-vaderlore-och-historia/research/own-tests/january-test-design.md
  - _bmad-output/initiative-vaderlore-och-historia/research/own-tests/test-proposal.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-TST-05, FR-TST-07, FR-TST-09, NFR-RIG-01, NFR-LIC-02, INV-1, INV-2

**Problem:** 17 January sayings are testable on daily series but have no test of ours.

**Approach:** Extend the 4.4 engine, importer and test pages; commit all definitions before computing; numbers in text filled by script.

## Boundaries & Constraints

**Always:** definitions committed before any result; every result shows its uncertainty.

**Never:** a second engine; a threshold changed after seeing a result; reviewer agents, push or merge unasked; publishing before the owner says so.

</frozen-after-approval>

## Open Questions

1. Thirds or above/below normal.
2. Primary result and multiple-test correction.
3. Foreign series.
4. Expert: on 2026-12-27 the owner said the February-March method sheet is being assessed now. Wait for the reply before fixing January definitions?
5. Token-cost options per part.

## Code Map

- `src/vaderlore/owntests.py` -- engine: only above/below and any_rain, one series per test, one sign and one outcome window. Needed: thirds, fixed thresholds (0 °C), temperature with precipitation, no-sign test (19 Jan), several events per year (new moon).
- `src/vaderlore/series.py` -- strict parsers; add HadCET, HadEWP, DWD
- `graph/datasets/*.ttl`, `data/raw/`, `data/README.md` -- one description, checksum and credit per new series
- `graph/results/own-tests.ttl` -- 4.4 corrected p: February <0.000001, Sjusovare 0.0057, Anders 0.029, kall vinter 1.0

## Data checked 2026-12-27

- HadCET daily mean: 1772-01-01 on; OGL 3.0 (catalogue.ceda.ac.uk/uuid/31819552d6764b58871507bc20f6b198); https://hadleyserver.metoffice.gov.uk/hadobs/hadcet/data/meantemp_daily_totals.txt
- HadEWP daily: 1931-01-01 on; Open Government Licence; https://www.metoffice.gov.uk/hadobs/hadukp/data/daily/HadEWP_daily_totals.txt
- DWD CDC daily kl: CC BY 4.0 (CDC Terms_of_use.pdf); station list read in part. Potsdam 03987 from 1893, current; Berlin-Dahlem 1876-1962; Aachen 1891-2011; list gives Mannheim 1781, Dresden 1828, Darmstadt 1862 (end and gaps not checked)
