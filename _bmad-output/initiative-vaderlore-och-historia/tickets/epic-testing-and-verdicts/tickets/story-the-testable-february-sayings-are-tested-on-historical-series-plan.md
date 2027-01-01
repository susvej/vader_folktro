---
title: 'The testable February sayings are tested on historical series'
type: feature
ticket: '8'
created: '2027-01-01'
status: in-progress
route: full
route_source: auto
risk: high
context:
  - _bmad-output/initiative-vaderlore-och-historia/research/own-tests/february-test-sheet.md
---

<frozen-after-approval reason="human-owned intent">

## Intent

**Traces:** FR-TST-05, FR-TST-07, FR-TST-09, NFR-RIG-01, NFR-LIC-02, INV-1, INV-2

**Approved (owner, 2027-01-01):** the test sheet, its 12 testable and 16 not testable sayings, and every rule.

**Never:** a threshold or rule changed after seeing a result; a change to earlier tests' numbers or verdicts; merge or push unasked.

</frozen-after-approval>

## Tasks & Acceptance

- [x] `research/own-tests/february-test-sheet.md`, `tests-february.toml` -- commit first, before any series is read
- [ ] `data/raw/`, `graph/datasets/hadcet-daily-min.ttl`, `data/README.md`, `series.py` -- HadCET daily minimum; Potsdam sunshine
- [ ] `owntests_january.py`, `owntests.py`, tests -- new kinds, movable feast, February as a third run
- [ ] `import_verdicts.py`, `site.py`, `testmethods.py`, `test_wording.toml` -- verdicts, pages, plain Swedish
- [ ] Full pipeline, `uv run pytest`; earlier numbers unchanged

## Verification

`uv run pytest`; `uv run vaderlore-owntests`, `vaderlore-import-verdicts`, `vaderlore-check`, `vaderlore-site`.
