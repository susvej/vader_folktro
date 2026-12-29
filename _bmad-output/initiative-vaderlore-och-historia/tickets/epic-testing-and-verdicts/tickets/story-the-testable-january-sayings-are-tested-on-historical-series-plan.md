---
title: 'The testable January sayings are tested on historical series'
type: feature
ticket: '7'
created: '2026-12-27'
status: built
baseline_revision: '16d98b50bffdc5a6184a0717ee8c4efb6d02ddbc'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/research/own-tests/january-test-design.md
  - _bmad-output/initiative-vaderlore-och-historia/research/own-tests/test-proposal.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-TST-05, FR-TST-07, FR-TST-09, NFR-RIG-01, NFR-LIC-02, INV-1, INV-2

**Problem:** 17 January sayings are testable on daily series but have no test of ours.

**Approach:** Extend the 4.4 engine, importer and test pages; commit all definitions before computing; fill numbers in text by script.

**Decided (owner, 2026-12-28):** thirds for warm/cold/wet/dry (physical limits where the saying names frost, snow or rain; 4.4 unchanged). Two verdicts per saying (see below). The January tests are corrected apart from 4.4; the four 4.4 verdicts do not change. Foreign series: HadCET, HadEWP, DWD Potsdam. The expert has said GO on the method. Who does what: scripts for data, statistics and numbers; Claude for claims; Sonnet for code; templates plus a few Claude sentences for Swedish.

**Two verdicts (owner, 2026-12-29):** every saying gets two verdicts, both at today's date.
- *Today:* Sweden, 1961 on. It tops the page. Given only with at least 50 years of data.
- *Historically:* all years of the series, where the saying was said: Sweden for Swedish sayings, Potsdam for German, HadCET/HadEWP for English. The Latin Petri stol has no country of its own and uses Sweden (the room's reading).
- Each of the two is its own Holm family of 17. "Held then, not now" (or the reverse) is said only when the period comparison passes its own test.
- The history line is shown directly under today's verdict, also when today's is "Kan ej avgöras".

- Lists and badges show today's verdict.
- Frost days: 13 and 18 use Stockholm from 1941 for both verdicts, with the Uppsala daily-mean version from 1722 shown beside the historical one. Day 25 (German) uses Potsdam daily minimum and maximum for "historically", with the same frost and thaw definitions.

**Frost rules (owner, 2026-12-28):** for days 13, 18 and 25 real frost decides: Stockholm daily minimum and maximum from 1941, with SMHI's definitions. The Uppsala daily-mean version from 1722 is only shown. Changed 2026-12-29: day 25 uses Potsdam for its historical verdict.

**Linked texts (owner, 2026-12-28):** days 15, 16 and 17 stay on their dates; their texts are written as one series on the belief that a mild winter gets paid back, with a summary on day 17, worded after the results.

## Boundaries & Constraints

**Always:** INV-1, INV-2. Definitions are committed before any result is computed. Every result shows its uncertainty. Sayings are not tested word for word.

**Never:** a second engine; a threshold or rule changed after seeing a result (if unavoidable: logged and shown on the page); harvest sayings or the other 14; reviewer agents, push or merge unasked.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-TST-05 | Run | Uncommitted definitions | Refuse to run | Nothing written |
| FR-TST-07 | Missing days | Incomplete window | Year left out and counted | No filling in |
| FR-TST-09 | Short period | Under 50 years up to 1900 or from 1961 | No period comparison, said on the page | N/A |
| FR-TST-09 | Short modern series | Under 50 years from 1961 | No verdict for today, said on the page | N/A |
| NFR-RIG-01 | Wide interval | Too few years | "Kan ej avgöras" | N/A |
| INV-2 | Changed raw file | Checksum differs | Refuse to run | Nothing written |

</frozen-after-approval>

## Code Map

- `src/vaderlore/owntests.py` -- only above/below and any_rain, one series and one window each. Holm runs over one file (l.305). `PARSERS` l.52
- `src/vaderlore/series.py` -- strict parsers; add three
- `src/vaderlore/import_verdicts.py` -- `apply_own_tests` l.500 already replaces our verdict and keeps external ones
- `src/vaderlore/site.py` -- `test_page` l.650, `test_results` l.585; period rows may now be absent
- `src/vaderlore/testmethods.py` -- rerun so tested sayings lose their recipe
- `graph/datasets/`, `data/raw/`, `data/README.md`, `graph/shapes/shapes.ttl`
- Sources: HadCET daily mean, 1772-, OGL 3.0 (catalogue.ceda.ac.uk/uuid/31819552d6764b58871507bc20f6b198), https://hadleyserver.metoffice.gov.uk/hadobs/hadcet/data/meantemp_daily_totals.txt ; HadEWP daily, 1931-, OGL, https://www.metoffice.gov.uk/hadobs/hadukp/data/daily/HadEWP_daily_totals.txt ; DWD station 03987 Potsdam, 1893-, CC BY 4.0, under opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/historical/

## Tasks & Acceptance

**Execution:**
- [x] `research/own-tests/tests-january.toml` (under the initiative folder) -- the 17 definitions from Design Notes; commit alone, first
- [x] `data/raw/`, `graph/datasets/`, `src/vaderlore/series.py`, `data/README.md` -- SMHI Stockholm minimum and maximum (parameters 19 and 20, stations 98210 and 98230, joined; 1941-; look for 1859-1940), and three foreign series with description, checksum, credit
- [x] `src/vaderlore/owntests.py`, `tests/test_owntests.py` -- thirds, fixed limits, temperature+precipitation conditions, last-frost date, new moons, no-sign test, two verdicts per saying, one Holm family for each of the two; tested on invented data before real series
- [x] `graph/results/own-tests.ttl`, `data/derived/own-tests/`, shapes -- results; 4.4 numbers identical
- [x] `src/vaderlore/import_verdicts.py`, jsonl records -- our two verdicts; list motif variants whose verdict now conflicts and revise them
- [x] `src/vaderlore/site.py` -- pages for the new kinds, today's verdict on top and history directly under it; the linked texts for days 15-17; rerun testmethods

**Acceptance Criteria:**
- FR-TST-07: WHEN a tested January saying page is built, it shall link to method, data, period, result, dataset version and script commit.
- FR-TST-05: WHEN that page is built, it shall show Ordagrant and Testbart.
- NFR-LIC-02: WHEN a test uses a foreign series, its page shall show credit and licence.
- FR-TST-09: WHEN a tested January saying page is built, it shall show today's verdict first and the historical verdict directly under it.
- FR-TST-07: WHEN the rules are run, the four 4.4 verdicts and numbers shall be unchanged.

## Design Notes

**Shared:** hi/lo = top/bottom third of the 30 surrounding years (strictly beyond the 20th/10th value). T = mean temperature, R = precipitation, rain = R ≥0.1 mm, snow = R on days with T <0. Measure, alpha, minimum effect and verdict rule as in 4.4. Periods: up to 1900 against 1961 on.

**Official definitions (owner, 2026-12-28):** where a saying names something SMHI defines, use that. Spring: the first of 7 days in a row with T >0, at the earliest 15 February. Frost day: daily minimum -0.1 °C or colder. Ice day: daily maximum -0.1 °C or colder. Thaw: maximum 0.0 or warmer. In the daily-mean variants, mean below or above 0 stands in.

**Variants, shown only:** original date (+11 days) for fixed-day sayings; those listed below. The origin series (de: Potsdam; en: HadCET/HadEWP) is no longer a variant: it decides the historical verdict. Period comparisons are made within one series, never between countries.

| Day | If | Then | Extra variants |
|---|---|---|---|
| 1 | rain 1 and 2 Jan | R Aug–Sep hi | |
| 2 | rain 2 Jan | R Sep hi | dry → lo |
| 4 | T 4 Jan hi | T Nov hi | cold → lo; rain → R hi |
| 6 | snow 1 Dec–5 Jan hi | snow 6 Jan–31 Mar hi | |
| 8 | T 8 Jan hi | T May–Jun hi | cold → lo; rain → R hi |
| 11 | T on January's first new moon hi | mean T of the next three new-moon days hi | cold → lo; rain → rain on at least 2 of 3 |
| 13 | ice day every day 13 Jan–1 Feb | last spring frost day late (hi) | daily mean, Uppsala |
| 15 | T 15 Jan hi | T Feb–Mar lo | |
| 16 | T Jan hi | spring (SMHI) starts late (hi) | |
| 17 | T Jan hi | lowest daily T 1 Feb–31 Mar lo | |
| 18 | frost day on 18 Jan | ice days in the next 40 days hi | 22 Feb; daily mean, Uppsala |
| 19 | every year: no rain 19 Jan | share compared with 16–18 and 20–22 Jan; exact binomial test | |
| 22 | T 22 Jan lo | T 10 Aug hi | |
| 25 | frost day on 17 Jan | thaw on 25 Jan | daily mean, Uppsala |
| 26 | T 26 Jan lo | T Jun–Aug hi | T hi and rain → summer T lo and R lo |
| 28 | T 28 Jan lo | T 29 Jan–18 Mar lo | mild → hi; rain → R hi |
| 29 | R Jan lo | R Jun–Aug hi | wet → dry |

**Petri stol (18):** the design and the January schedule say 18 January; the published wetter.de verdict concerns 22 February. 18 January decides; 22 February is a variant.

## Verification

**Commands:**
- `uv run pytest` -- expected: pass
- `uv run vaderlore-owntests`, then `uv run vaderlore-import-verdicts`, `uv run vaderlore-check`, `uv run vaderlore-site` -- expected: no violations

## Implementation Notes

Built 2026-12-29 by the main session (no subagents, no review yet). Rules committed alone in `a17839cb`, before any series was read for them. 540 tests pass; no 4.4 number changed.

- Today: 0 Stämmer, 1 Stämmer delvis, 10 Stämmer inte, 6 Kan ej avgöras. Historically: 1, 0, 8, 8.
- Filled in where the plan was silent, in `tests-january.toml` before computing: last spring frost is searched 1 January-30 June, start of spring to 31 July; day 19's interval is Wilson's for the share minus the neighbours' share; variants run on the historical series, all years; the +11 days do not move the two search windows.
- Chosen in code, before computing: Stockholm minimum and maximum use station 98210 to 2024-03-31, then 98230. SMHI's files hold nothing before 1941.
- A saying with under 50 years for today would get "Kan ej avgöras" with the reason as its text (none has).
- After the results, presentation only: a sentence explaining a "Stämmer inte" whose difference is negative but not significant; more decimals on January p-values; the linked texts (`linked-january.toml`).
- Four verdicts of ours that a person had reviewed (days 2, 4, 13, 18) are replaced by unreviewed test verdicts.
- No motif variant has a verdict of ours that conflicts with a new one.

## Plan Change Log

- 2026-12-29 (owner): one result (Sweden, all years) replaced by two verdicts, today and historically; today tops the page. Made before any result was computed. Reason: "did it hold" and "does it hold now" are two questions. With 65 years from 1961, a real difference of 20 points (47 % against 27 %) is found about 1 time in 3 before correction and about 1 in 15 after, so expect many "Kan ej avgöras" for today.
- 2026-12-29 (owner): accepted: lists and badges show today's verdict; days 13 and 18 keep real frost (Stockholm, 1941-) with the Uppsala daily-mean version from 1722 shown beside it; day 25 uses Potsdam for "historically", with the same frost and thaw definitions.

- 2026-12-29 (owner, after results): an undecided verdict names the side results that do show a link, and claims no agreement with an external verdict.
- 2026-12-29 (owner, after results): Petri stol is decided on 22 February (18 January is a variant); the page says so. Saint Prisca is scheduled on 18 January and tested as "frost either night, more likely than not". Today: Petri "Stämmer delvis", Prisca "Stämmer".
- 2026-12-29 (owner): all 22 tested sayings get "Sätt att operationalisera" and a heading each for today and historically; the four 4.4 sayings get the two verdicts, so "4.4 unchanged" no longer holds.

## Review Triage Log

Quick review, 2026-12-29 (one reviewer agent, generated data left out of its diff).

| # | Finding | Verdict | Route and evidence |
|---|---|---|---|
| 1 | A sign that occurs in no year or every year stops the run instead of giving "Kan ej avgöras" | false | Rejected: not reachable. Counted years stay when data is added, and every result today has both groups (smallest: day 13, 1 of 66). The run fails loudly and writes nothing. |
| 2 | Day 19 rows shown under "med tecknet" / "utan tecknet" | medium | Patched: that table names its columns for what they hold. |
| 3 | Day 19 method text speaks of a sign | low | Patched. |
| 4 | Stockholm zip has a downloadURL to one of its four files | medium | Patched: removed; the four URLs are in the dataset file and data/README.md. |
| 5 | "Våra tabeller (CC BY 4.0)" differs from the licences in the graph | low | Patched: the page shows the table's licences. |
| 6 | The stand-in (mosquitoes, moles, thunder, cloud, snow depth) is named only under Metod | medium | Patched: the note is part of each verdict's uncertainty text. |
| 7 | Start page shows today's verdict without the historical one | medium | Patched: the reveal is a full verdict block, not a list or badge, so the history line goes directly under it. |
| 8 | Petri stol: our 18 January "Kan ej avgöras" is linked as "partly agrees" with wetter.de, which concerns 22 February | low | Deferred: `_agreement` is unchanged by this story, and the earlier link had the same date difference. |

