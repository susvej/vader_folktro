---
title: 'Today''s hemma weather beside the same date in the past'
type: feature
ticket: '6'
created: '2026-12-28'
status: built
review: quick
review_source: pinned
lenses_ran: [quick]
baseline_revision: 24c779fdeffd42728579db480142e116bac77c8a
route: full
route_source: auto
risk: medium
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, _bmad-output/initiative-vaderlore-och-historia/research/smhi-api/summary.md]
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-WEB-05, FR-DAT-02, NFR-OPS-01; INV-1, INV-2

**Problem:** The site does not show how today's weather compares with the same date in earlier years.

**Approach:** A corner on the start page shows today's SMHI values for the hemma towns beside history for the date. Scope added by the owner on 2026-12-28, overriding the ticket's "no charts beyond a few data points": a dot-per-year temperature graph, coldest and warmest on this date, sunrise, sunset and day length, and snow depth.

## Boundaries & Constraints

**Always:** INV-1, INV-2. The signed SMHI decision: history comparison for Stockholm and Uppsala only; Södertälje, Västerås and Norrtälje show today's forecast; temperature (yesterday's observed daily mean, today's forecast mean/min/max) and precipitation (yesterday's observed sum, today's forecast sum and probability); cloudiness shown, not compared. Credit "Källa: SMHI", state the data was processed. Homogenised series are labelled "ungefärlig jämförelse". Records are labelled as records of daily means. Public text in Swedish.

**Never:** No browser calls to SMHI or any third party. No tracking or storage. No chart library. No history for cloudiness or wind. Diary notes are a separate story.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-WEB-05 | Normal | Fresh data | Today beside historical mean, records, graph with today marked as forecast | None expected |
| NFR-OPS-01 | API or file down | Missing, unparseable, or over 6 hours old | Page loads, corner hidden | No error shown |
| NFR-OPS-01 | Partial data | 9999 value, quiet station (empty 200), HTML error | That value or town is left out; other towns stay | Fetch job does not fail the deploy |
| INV-2 | No snow | Snow depth 0 | "Ingen snö", plus share of years with snow on this date | None expected |
| FR-DAT-02 | Date change | Visitor after midnight, data from yesterday | Each value shows its own date; history follows the data's date | No mismatched comparison |

</frozen-after-approval>

## Code Map

- `src/vaderlore/series.py`, `pipeline.py:118-143` -- read the daily series and write `data/derived/` (calendar-day means only; no per-year values or extremes yet).
- `data/raw/` -- `uppsala_tm_1722_2025.zip` (homogenised), `stockholm_daily_mean_temperature.csv` (raw column, 1756 on), `smhi-p5-97520-corrected-archive.csv` (Uppsala precipitation, 1836 on). Missing: Stockholm precipitation (station 98210), snow depth.
- Snow depth, SMHI parameter 8, metres, probed 2026-12-28: Uppsala 97520 (1947 on, active); Stockholm 98210 (1947 to 2024-03) continued by 98230.
- `src/vaderlore/site.py` -- `home_page()` about line 1119; output list about line 1332; CSP line 62 has no `connect-src`.
- `tests/test_start_page.py:159-163` bans `fetch` in `today.js`; `tests/test_site.py:243-267` allows only `today.js` and `filter.js`, forbids `style=` and `src=`.
- `.github/workflows/site.yml` -- push and manual only; deploys `main` to GitHub Pages.
- `graph/datasets/` -- one dataset node per new raw series (shapes at `graph/shapes/shapes.ttl:707-838`).

## Tasks & Acceptance

**Execution:**
- [x] `research/smhi-api/summary.md` -- re-probe metobs and snow1g (due 2027-01-01), confirm the current Stockholm stations for parameters 2, 5 and 8 -- versions change.
- [x] `src/vaderlore/weather_fetch.py`, `weather.toml` -- tracer bullet: fetch Stockholm temperature, write `vader/idag.json` with timestamps; endpoints in the config file.
- [x] `src/vaderlore/weather.js`, `site.py`, `site.css` -- show it in a hidden corner that appears only on good, fresh data; add `connect-src 'self'`.
- [x] `.github/workflows/site.yml` -- hourly schedule; run the fetch before upload; a fetch failure never blocks the deploy.
- [x] `data/raw/`, `graph/datasets/`, `src/vaderlore/pipeline.py` -- add Stockholm precipitation and both snow series.
- [x] `src/vaderlore/weather_history.py` -- write one `vader/MM-DD.json` per date: per-year temperature, mean, records with year, precipitation and snow summaries.
- [x] `src/vaderlore/weather.js` -- inline SVG dot plot (one dot per year per town, today's forecast highlighted, text summary as accessible label); use the `dataviz` skill.
- [x] `src/vaderlore/weather_fetch.py` -- add the other towns, precipitation, cloud, snow and computed sunrise, sunset and day length (Europe/Stockholm; add `tzdata`).
- [x] `tests/test_weather.py`, `tests/test_site.py`, `data/README.md` -- recorded API samples for the matrix rows; allow `weather.js`; document the data.

**Acceptance Criteria:**
- FR-WEB-05: WHEN fresh data exists, the corner shall show today's temperature beside the historical mean for the date in Stockholm and Uppsala.
- FR-WEB-05: WHEN the corner shows, it shall credit SMHI and say the data is processed.
- NFR-OPS-01: IF SMHI does not respond, THEN the page shall load without the corner and the deploy shall succeed.
- INV-2: WHEN a historical figure shows, it shall name its station and year span.

## Design Notes

A new script keeps `today.js` free of network calls. The graph is drawn in the browser from a small per-date file, because today's dot is only known then and 366 pre-drawn graphs would not carry it. Sun times sit in `idag.json`, so they hide with the corner.

GitHub delays scheduled runs, and disables them in a public repository after 60 days without activity; the corner then hides itself.

## Verification

**Commands:**
- `uv run pytest -q` -- expected: all pass
- `uv run vaderlore-check` -- expected: no violations
- `uv run vaderlore-site` -- expected: builds 366 date files

**Manual checks:**
- Serve the built site: corner and graph show; delete `vader/idag.json` and the page still loads without them.
- After merge, confirm one scheduled run deploys.

## Plan Change Log

Implementation, 2026-12-28:

- `pipeline.py` is unchanged. The five new raw series are only described in `graph/datasets/`; `weather_history.py` reads them and checks their SHA-256.
- The corner sits under the "Dagens väder" heading of the visitor's diary block (7.9), moved there by `weather.js`.
- snow1g starts at the coming hour, so `idag.json` keeps the forecast hours and the next run reads the published file (`--previous`). Without them the day is marked as partial: no mean and no dot in the graph.
- Uppsala's yesterday values and snow depth come from station 97510, not 97520 (published late).
- Snow history shows the share among the years with a reading, and the counts: the Stockholm series often has no value.
- The hourly workflow run runs the tests too (review), so it cannot deploy a commit that failed them.

## Review Triage Log

| # | Verdict | Route | Evidence |
|---|---------|-------|----------|
| 1 | medium | patch | The scheduled run skipped tests and still deployed `main`; both `if:` lines removed. |
| 2 | medium | patch | 13 requests at 30 s could pass the 5-minute step limit before `idag.json` is written; timeout now 10 s. |
| 3 | low | patch | A partial day can hold past hours too; wording changed to "del av dagen". |
| 4 | medium | patch | The matrix asks for a share; the line now shows the percentage and the counts. |
| 5 | low | patch | The dataset's credit names H. Bergström; added to the corner's credit line. |
| 6 | low | patch | README now describes `weather.js`, the `vader/` files and the hourly deploy. |

