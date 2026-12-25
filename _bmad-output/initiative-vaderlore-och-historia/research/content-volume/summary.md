---
title: 'Spike 6 summary: is there enough content to fill 365 days?'
ticket: spike-is-there-enough-dated-content-to-fill-365-days (id 6)
report: content-volume.md
created: '2026-12-24'
status: signed off 2026-12-25
consumers: story 7.2 (static year schedule)
---

# Spike 6 summary: content volume and the 365-day year

Full report, method and sources: [content-volume.md](content-volume.md). Data: `sayings.jsonl` (one row per attestation), `unique-sayings.jsonl` and `day-coverage.csv`.

## Totals (owner priority: all weather sayings)

| | count |
|---|---|
| **Weather-saying attestations** (all sources, all languages) | **17,145** |
| **Unique weather sayings** (variants within a language merged) | **≈ 12,100** (12,114; upper bound 13,474) |
| Motifs (the same idea across languages) | ≈ 11,700 |
| **Swedish unique sayings** | **2,645** (3,584 attestations) |
| Other languages, unique | 9,469: English 3,785, German 3,589, French 525, Polish 523, Italian 234, Dutch 172, Danish 163, Icelandic 159, Finnish 112, Norwegian 66, other 141 |
| Weather as metaphor only (kept apart) | 1,214 attestations |
| Unique sayings with any date | 6,710: day 3,067 · movable feast 660 · month 1,974 · season 1,009 |
| Undated unique sayings | 5,404 (4,602 observable signs; 1,205 Swedish) |
| History events (seed sheet) | 27 candidates, 17 signed off, **10 dated to a day** |

17,145 is a floor. Several pools were left unread, such as Wander's commentary, part of Folke and Korp's rejected sentences (see the report's Limitations).

## Count table: month × precision × strand

Counts are unique weather sayings, metaphors excluded. Season sayings are counted in all three of their months. The events column counts signed-off events dated to a day or a month.

| month | sayings: fixed day | distinct days | sayings: month | sayings: season | sayings: Swedish fixed day (distinct days) | events |
|---|---|---|---|---|---|---|
| Jan | 355 | 25 | 226 | 477 | 95 (13) | 2 |
| Feb | 432 | 19 | 248 | 477 | 104 (7) | 1 |
| Mar | 243 | 21 | 414 | 161 | 81 (12) | 1 |
| Apr | 169 | 18 | 295 | 161 | 31 (10) | 0 |
| May | 208 | 19 | 259 | 161 | 55 (8) | 1 |
| Jun | 296 | 20 | 89 | 188 | 39 (11) | 2 |
| Jul | 273 | 26 | 81 | 188 | 77 (15) | 1 |
| Aug | 183 | 18 | 93 | 188 | 44 (10) | 0 |
| Sep | 204 | 17 | 73 | 146 | 35 (**4**) | 0 |
| Oct | **128** | 19 | 81 | 146 | 23 (**6**) | 0 |
| Nov | 273 | **16** | **52** | 146 | 61 (11) | 2 |
| Dec | 303 | 18 | 63 | 477 | 72 (12) | 1 |
| movable | 660 | | | | | |

**Day coverage**

| | all languages | Swedish | Nordic |
|---|---|---|---|
| days with a fixed-day saying | 235 / 365 | 119 | 126 |
| days with one within ±3 days | 364 | 341 | 348 |
| days with one within ±7 days | 365 | 363 | 365 |

**Thin stretches:**

- **14–20 December** has no fixed-day saying in any language.
- **Swedish September and October** have only 4 and 6 distinct days.
- **November** has the fewest distinct days in all languages (16) and the fewest month-level sayings (52).
- **October** has the fewest fixed-day sayings (128).

## A-03 verdict

**A-03: REFUTED as written, CONFIRMED for the sayings strand.** There are enough dated sayings to fill 365 days: 235 days by exact date, 364 within ±3 days, and month-level sayings for every month. There are not enough dated events: 10 signed-off events are dated to a day. So "both strands" does not hold.

## Recommendation (fill or shrink), for story 7.2

**FILL 365 days with sayings. SHRINK the events strand.**

1. **Fill rule for each day:**
   1. a saying for that exact day (235 days)
   2. else the nearest märkesdag within ±3 days (364 days)
   3. else a saying for that month or season (A-12 fallback; every month has 52 or more)
   4. else an observable undated sign that fits the season (4,602 to choose from)
2. **Swedish first.** Where no Swedish saying exists, take a Nordic or German saying for the same feast. The exact Swedish match is possible on 119 days.
3. **Fill the gaps first:**
   - 14–20 December: Lucia and Tomas sayings at ±3 days, plus December and winter sayings.
   - Swedish September–October: Mickelsmäss and Gallus sayings from other languages, or autumn month sayings.
   - November.
4. **Events:** no 365-day target. Show the 10 dated events on their own day and the rest as monthly or seasonal features. Add more events later.
5. **Still to test:** whether a month or ±3-day match feels right to Kerstin (A-12). The data shows the fallback is available, not that it is welcome.
6. **Julian sources** (306 rows): use the feast's present-day date.

## Owner sign-off

Signed off by: owner  Date: 2026-12-25  Decision: fill 365 days with sayings; shrink the events strand (A-12 fallback accepted)
