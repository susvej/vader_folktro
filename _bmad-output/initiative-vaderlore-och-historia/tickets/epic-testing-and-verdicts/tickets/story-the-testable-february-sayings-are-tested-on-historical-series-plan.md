---
title: 'The testable February sayings are tested on historical series'
type: feature
ticket: '8'
created: '2027-01-01'
status: in-review
route: full
route_source: auto
risk: high
baseline_revision: 'e502dce6'
review: quick
review_source: pinned
lenses_ran: [quick]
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

## Review Triage Log

Quick review, one reviewer, 2027-01-01. All five findings verified against the code and patched.

| Finding | Verdict | Evidence | Route |
|---|---|---|---|
| `method_text`: rain threshold sentence on every test | medium | `a & b \| c` binds as `(a & b) \| c`, never empty; January TTL went from 8 to 18 occurrences | patch, with a test |
| 14 February, today: side note reports a "samband" | medium | the only clear variant is Potsdam with the limit moved to 31 March; a share test has no sign | patch: no side note for share tests |
| 10 February: plain wording omits that Potsdam stands in for Tyrol | low | `proxy`, `why` and summaries never said it | patch: one sentence |
| 1 February: column says 3–28 February | low | the outcome runs to 29 February in leap years | patch: wording |
| Potsdam dataset description lacks sunshine | low | `series.py` reads `SDK`; 24 February publishes it | patch: description |
