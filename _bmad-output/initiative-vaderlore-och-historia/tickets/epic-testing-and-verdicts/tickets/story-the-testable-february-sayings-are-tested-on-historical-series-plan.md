---
title: 'The testable February sayings are tested on historical series'
type: feature
ticket: '8'
created: '2027-01-01'
status: in-review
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
- [x] `data/raw/`, `graph/datasets/hadcet-daily-min.ttl`, `data/README.md`, `series.py` -- HadCET daily minimum; Potsdam sunshine
- [x] `owntests_january.py`, `owntests.py`, tests -- new kinds, movable feast, February as a third run
- [x] `import_verdicts.py`, `site.py`, `testmethods.py`, `test_wording.toml` -- verdicts, pages, plain Swedish
- [x] Full pipeline, `uv run pytest`; earlier numbers unchanged

## Verification

`uv run pytest`; `uv run vaderlore-owntests`, `vaderlore-import-verdicts`, `vaderlore-check`, `vaderlore-site`.

## Implementation Notes

Built 2027-01-01 by the main session (no subagents, no review yet). Rules committed alone in `1d612d8e`, before any series was read for them.

- Today: 1 Stämmer, 0 Stämmer delvis, 3 Stämmer inte, 8 Kan ej avgöras. Historically: 5, 0, 4, 3.
- After the results, presentation only: a "share" verdict of Stämmer inte explains itself; plain Swedish wording.
- Caveats shown on the pages: day 17's long spring comes mostly from an early start; days 10, 15 and 25 are explained by persisting weather.
- Not deployed: the builder reads every February saying page first.
