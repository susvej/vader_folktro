---
id: 8
type: story
title: "The testable February sayings are tested on historical series"
parent: "epic-testing-and-verdicts"
covers: [FR-TST-05, FR-TST-07, FR-TST-09, NFR-RIG-01, NFR-LIC-02]
okrs: []
invariants: [INV-1, INV-2]
context:
  - _bmad-output/initiative-vaderlore-och-historia/research/own-tests/tests-january.toml
  - src/vaderlore/test_wording.toml
  - graph/schedule/2027.ttl
after: [7]
refined: true
hitl: true
risk: high
---

# The testable February sayings are tested on historical series

## Description

The 28 sayings scheduled for February 2027 are sorted into testable or not, and the testable ones get our own test. The builder approves the sorting and the rules before anything is computed.

## Requirements

- **FR-TST-07 — Sorting:** The builder's test sheet shall list each of the 28 scheduled February sayings as testable or not, with the reason.
- **FR-TST-07 — Approval:** WHEN the test sheet is drafted, the builder shall approve its sayings and rules before any result is computed.
- **FR-TST-07 — Rules first:** IF the February rules are uncommitted, THEN the test run shall stop and write nothing.
- **FR-TST-07 — Same rules:** Each February test shall use the January thresholds, verdict rule and SMHI definitions unless the approved sheet says otherwise.
- **FR-TST-09 — Two verdicts:** Each tested saying page shall show today's verdict first and the historical verdict directly under it.
- **FR-TST-09 — Short series:** IF today's series has under 50 years, THEN the page shall give no verdict for today and say why.
- **FR-TST-05 — Testbart:** Each tested saying page shall show Ordagrant and Testbart, stating that sayings are not tested word for word.
- **FR-TST-05 — OM and DÅ:** Each tested saying page shall explain its test with tables whose columns are marked OM and DÅ.
- **FR-TST-05 — Counts:** Each result table shall give counts per group and the measured amount, in plain Swedish.
- **FR-TST-05 — Statistics apart:** The saying page shall leave intervals and p-values to the test page.
- **NFR-RIG-01 — Stand-ins:** WHERE data lack what a saying names, its page shall state the stand-in measure used.
- **NFR-RIG-01 — Wording matches:** IF a verdict differs from the one its Swedish summary was written for, THEN the site build shall stop.
- **NFR-LIC-02 — Foreign series:** WHERE a test uses a foreign series, its page shall show credit and licence.

## Invariants & Boundaries

- Binding invariants: `INV-1`, `INV-2`
- Must not change: numbers and verdicts of earlier tests; sayings not in the February schedule.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| Sorting | Test sheet | 28 sayings, each testable or not with a reason | Read the sheet |
| Rules first | Uncommitted rules | Run stops, nothing written | Automated test |
| Two verdicts | Tested page | Today first, history under it | Automated test |
| Short series | Under 50 years from 1961 | No verdict for today, reason shown | Automated test |
| Wording | Tested page | OM/DÅ tables with counts, no p-values | Builder reads the pages |
| Wording matches | Changed verdict | Build stops | Automated test |
| Earlier tests | Rerun | Same numbers and verdicts as before | Automated test |

Verify: Open one tested February saying page and read what was tested, how often it happened, and both verdicts.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/epic-testing-and-verdicts.md, section Requirements
- earlier story — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/tickets/story-the-testable-january-sayings-are-tested-on-historical-series-plan.md
- wording — src/vaderlore/test_wording.toml

## Notes

- Builds on: Story 4.7 (the January tests) and its wording.
- Assumption: only the 28 sayings in the 2027 schedule are in scope, as in January.
- Assumption: February's tests form their own correction families, one for today and one historical, as January's did.
- Assumption: Swedish summaries are worded by Claude after the results and marked as not reviewed by a person.
- Decision (2027-01-01): story approved by the builder.
- Decision (2027-01-01): find series for France, Spain and Poland; candidates in _bmad-output/initiative-vaderlore-och-historia/research/own-tests/foreign-series-search.md.
- Decision (2027-01-01): no Gemini unless it beats Claude alone, and then only after asking.
- Decision (2027-01-01): for Polish sayings the historical verdict uses Potsdam from 1893; the Polish series from 1966 is too recent.
- Check beyond the criteria (high risk): the builder reads every February saying page before it is deployed.
