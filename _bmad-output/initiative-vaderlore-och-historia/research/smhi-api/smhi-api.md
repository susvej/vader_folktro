---
title: 'Technical research: SMHI current-weather APIs for the hemma region'
type: 'technical'
topic: 'SMHI current-weather APIs for the hemma region'
decision: 'Which SMHI API, stations and variables story 7.6 (FR-WEB-05, FR-DAT-02) uses; whether A-01 holds for API data; how the corner degrades (NFR-OPS-01)'
source: 'native run (inline, live API calls + SMHI primary pages)'
ticket: 'spike-what-does-smhis-current-weather-api-offer-for-the-hemma-region (id 3, RT-05)'
status: complete
preset: 'standard'
validation: 'normal'
created: '2026-12-23'
updated: '2026-12-23'
claims_verified: 11
claims_unverified: 1
---

# Technical research: SMHI current-weather APIs for the hemma region

**Decision this research serves:** which SMHI API, stations and variables story 7.6 ("today compared with the past", FR-WEB-05, FR-DAT-02) uses; whether A-01 holds for the API data; and how the corner degrades when the API fails (NFR-OPS-01).

## Executive summary

**Do this:** build the corner on two SMHI APIs. Use **metobs** (station observations) for "what happened" and **snow1g** (point forecast) for "what is expected today". Compare with history in **Stockholm** and **Uppsala** only, on **daily mean temperature** and **daily precipitation**. Show the other three towns as today's forecast without a history comparison, or (optionally) Södertälje with its 1921 record. Fetch on a schedule into a static JSON file, and hide the corner whenever that file is missing, malformed or stale.

What drives this:

1. **Stockholm and Uppsala have current stations at the historical sites.** Stockholm-Observatoriekullen A (98230) has the same coordinates as the manual station 98210, which ran 1859–2024, and the two overlap by 27 years [5][9]. Uppsala Aut (97510) moved in January 1998, the month SMHI says the Uppsala series moved to Geocentrum [5][9][11]. The other towns have gaps: Västerås has no data 1972–1998, and Norrtälje has no long active station [13].
2. **The API does change underneath you, with notice.** The forecast API the brief assumed (PMP3gv2) was retired on 31 March 2026 and now returns 404. Mesan has already moved from v2 to v3 [3][4][8][14]. SMHI announces changes about 3 to 6 months ahead, but publishes no live status feed [2].
3. **The licence holds.** SMHI open data is CC BY 4.0 SE: derivative works are allowed, commercial use too, as long as SMHI is named as the source and changes are stated [1][2][12]. **A-01 is confirmed for the API data.** There is no numeric rate limit, only fair-use rules [1][2].

**Biggest caveat:** the homogenised long series are adjusted downward for the urban heat island, while today's raw station readings are not. Since 2010, Uppsala has been about 0.6 °C warmer than it would be without the heat island [11]. A "today vs the past" comparison against the homogenised series is therefore biased warm. Compare today with the *observed* (non-homogenised) series, or say on the page that the comparison is indicative.

## 1. API sheet

### Endpoints

| API | Base / pattern | Gives | Update and length | Cache-Control seen | Status 2026-12-23 |
|---|---|---|---|---|---|
| **metobs** (observations) | `https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/{p}/station/{id}/period/{period}/data.{json\|xml\|csv}` | station measurements with quality codes | periods: `latest-hour`, `latest-day` (~24 h), `latest-months` (~4 months), `corrected-archive` (whole record, CSV only, ends ~4 months back) [5][13] | 60 s (parameter list), 600 s (latest-day) [5] | ✔ 200 |
| **snow1g v1** (point forecast) | `https://opendata-download-metfcst.smhi.se/api/category/snow1g/version/1/geotype/point/lon/{lon}/lat/{lat}/data.json` | forecast at the nearest grid point | ~10.3 days; 1 h steps for ~2.5 days, then 3 h, then 6 h; refreshed hourly [2][6] | 3600 s [6] | ✔ 200 |
| **mesan2g v3** (analysis) | `https://opendata-download-metanalys.smhi.se/api/category/mesan2g/version/3/geotype/point/lon/{lon}/lat/{lat}/data.json` | gridded "now" analysis, last 24 hours | hourly [7] | — | ✔ 200 |
| ~~pmp3g v2~~ | `…/metfcst/…/pmp3g/version/2/…` | (old forecast) | retired 2026-03-31 [3] | — | ✘ 404 [8] |
| ~~mesan2g v1/v2~~ | `…/metanalys/…/mesan2g/version/{1,2}/…` | (old analysis) | v1 retired 2026-03-31 [3]; v2 gone, superseded by v3 [14] | — | ✘ 404 [8] |

Parameter definitions are machine-readable: `…/snow1g/version/1/parameter.json` and `…/mesan2g/version/3/parameter.json` [6][7]. SMHI's FAQ advises traversing from `/api/version/latest.json` rather than hard-coding deep URLs, because those "may change" [2].

### Variables for the corner

| Measure | metobs parameter (observed) | snow1g / mesan field (forecast / analysis) |
|---|---|---|
| Temperature | **1** hourly instantaneous (°C); **2** daily mean, window 00–00 UTC, stamped at the window's end, available the next day; **19/20** daily min/max [5][2] | `air_temperature` (Cel, 2 m) [6][7] |
| Precipitation | **5** daily sum, window 06–06 UTC (mm); **7** hourly sum, automatic stations only [5] | snow1g: `precipitation_amount_mean` / `_median` / `_min` / `_max` (kg/m² = mm per step), `probability_of_precipitation` (%) [6]; mesan: `precipitation_amount_last_1_hours` / `_3_hours` (mm) [7] |
| Cloudiness | **16** total cloud cover, hourly, **percent** [5] | `cloud_area_fraction`, **oktas 0–8** (low, medium and high layers too) [6][7] |
| Weather symbol | 13 present weather [5] | `symbol_code` (27 codes) [6] |

Note the units: observed cloud cover is a percentage, while forecast cloud cover is in oktas. The missing-value marker in snow1g and Mesan is **9999** [6][7].

**Quality codes (metobs):** G = checked and approved; Y = suspect or aggregated (also roughly checked archive data and unchecked real-time data from the last 2 hours); R = rejected, and never delivered [5]. Daily means come back as Y because they are aggregates [5].

### Licence (A-01): confirmed

- SMHI open data comes with **Creative Commons Erkännande 4.0 SE**. You may copy, distribute and make derivative works, commercial use included. You must **name SMHI as the source** and **state whether you changed the material** [1][2].
- The metobs catalogue metadata ties every download to those terms: "I och med att du laddar ned data så accepterar du följande licensvillkor … Ange om möjligt SMHI som källa." [12]
- Exceptions that do not touch this corner: impact-based weather warnings have their own terms (no modification allowed); ECMWF data is not open [1][2].
- For the "Om sajten / Källor" page (FR-WEB-08): "Källa: SMHI (öppna data, CC BY 4.0). Bearbetat: jämförelse med historiska dygnsvärden."

### Rate limits: none published, fair-use rules instead

- No numeric limit and no documented HTTP 429 were found [1][2].
- The rules: use only documented APIs; no mass download (for example, forecasts for many places at once); do not fetch the same data again; honour the cache metadata; avoid serving stale data. SMHI may block IP addresses for obvious abuse and keeps maintenance windows [1].
- The FAQ adds: parallel connections are fine when each one corresponds to an end user; cache warming should use one connection; forecasts update hourly; fetching one parameter from 10 to 100 stations is fine [2].
- **Load for this corner:** one hourly scheduled job doing 2 stations × 2–3 parameters plus 5 snow1g points comes to about 10 requests an hour, far inside the guidance. CORS is open (`Access-Control-Allow-Origin: *`) [5][6], so browsers *could* call SMHI directly, but a scheduled fetch is better for caching and degradation.

### Failure behaviour (NFR-OPS-01)

Observed on 2026-12-23 [8], unless noted:

| Failure | What the API does | What the corner should do |
|---|---|---|
| Endpoint retired or version bumped | HTTP **404** with an **HTML** Varnish page (pmp3g v2, mesan2g v1/v2) | non-200 → keep the last good file until stale, then hide |
| Unknown station or parameter, or a period the station lacks | HTTP **404**, HTML (Tomcat page) | same as above |
| Asking for corrected-archive as JSON | HTTP **406**, HTML | the pipeline fetches the archive as CSV |
| Station alive but no recent value | HTTP **200** with an **empty `value` array** (Uppsala 97520, latest-day) | treat as missing; fall back to the next station or hide that measure |
| Latest hour missing | normal: the station reports once or twice a day, is out of service, or reported outside the window; failed values are filtered out [2] | use latest-day and take the newest value; check its timestamp |
| Field missing in a forecast | `9999` [6] | treat as missing |
| Catalogue or metadata server hiccup | catalogue records answered 503 / 404 during this run | not on the data path; ignore |
| Planned change | announced about 3 months ahead (minor) or 6 months ahead (major) on "Uppdateringar öppna data", with RSS; no live status feed [2] | subscribe to the RSS; pmp3g went from notice (2025-09) to retirement (2026-03) [3][4] |

**Degradation rule:** the fetch job writes `today.json` with `fetchedAt`, the source URLs and the values. The page shows the corner only when the file parses, the expected keys are present, no value is 9999, and the data is fresh: hourly values under 3 hours old, the forecast's `createdTime` under 6 hours old, daily values for yesterday or today. Otherwise it hides the corner, or shows only the history half. Error bodies are HTML, so check `Content-Type: application/json` before parsing.

### Sample response (one hemma station)

`GET …/metobs…/parameter/1/station/98230/period/latest-day/data.json` (Stockholm-Observatoriekullen A, hourly temperature), trimmed; the full file is in [samples/metobs-98230-p1-latest-day.json](samples/metobs-98230-p1-latest-day.json):

```json
{
  "updated": 1798063200000,
  "parameter": {"key": "1", "name": "Lufttemperatur", "summary": "momentanvärde, 1 gång/tim", "unit": "celsius"},
  "station":   {"key": "98230", "name": "Stockholm-Observatoriekullen A", "owner": "SMHI", "height": 2.0},
  "period":    {"key": "latest-day", "from": 1797973201000, "to": 1798063200000, "summary": "Data från senaste dygnet"},
  "position":  [{"from": 844128000000, "to": 1798064414000, "height": 43.133, "latitude": 59.3417, "longitude": 18.0549}],
  "value": [
    {"date": 1797976800000, "value": "3.7", "quality": "G"},
    {"date": 1798063200000, "value": "3.3", "quality": "G"}
  ]
}
```

Timestamps are **epoch milliseconds in UTC**, and values are **strings**. The last value is 2026-12-23T22:00Z = 3.3 °C. The snow1g and Mesan samples for the same point are [samples/fc-snow1g-v1.json](samples/fc-snow1g-v1.json) and [samples/fc-mesan2g-v3.json](samples/fc-mesan2g-v3.json). Their `time` field is ISO 8601 (pmp3g called it `validTime`), and they snap to the grid point 18.0333, 59.3314.

## 2. Station table: the hemma region

The table covers the active SMHI stations that best represent each town. Coverage was computed from the corrected-archive CSVs; a "thin" year has fewer than 330 daily values [13]. The full list of stations within 30 km of each town is in [samples/hemma-stations-by-parameter.txt](samples/hemma-stations-by-parameter.txt).

| Town | Current station (id, distance) | Temperature record | Precipitation record | Cloud (p16) | Matches a historical series? | Verdict |
|---|---|---|---|---|---|---|
| **Stockholm** | Observatoriekullen A **98230** (2 km) | 1996→ ; before that the manual **98210** 1859–2024-03 at **identical coordinates**, continuous | 98210 1859–2024 (1863 thin) → 98230 from 2024 (98230 thin before 2024) | 98210 1961–2019 (closed); Berga 98040 1952→ (29 km) | **Yes:** the Stockholm 1756 series site, Observatoriekullen [9][10] | ✔ long record |
| **Uppsala** | Uppsala Aut **97510** (2 km) | 1985→ ; at the Geocentrum site since 1998-01; before that the manual **97520** 1840–1985 | **97520** 1836→, continuous (lags ~2 days); 97510 also reports p5 (lags 1 day) | **Uppsala Flygplats 97530** 1944→ (the only active long cloud record in the region) | **Yes:** the Uppsala 1722 series site since 1998 [9][11] (station identity inferred, *unverified*) | ✔ long record |
| **Södertälje** | Södertälje **97120** (2 km) | 1921→ (thin 1921, 1942, 2015); moved 1995 and 2015 | 1945→ (thin 2015) | none active in town | No long-series counterpart; its own 100-year record | ✔ usable (secondary) |
| **Västerås** | Västerås **96350** (3 km) | 1858→ but **no data 1972–1998**, thin 1951–60 and 2001–03; moved 1998, 2000, 2003 | same gap | Eskilstuna A 96190 1998→ (26 km) | No | ⚠ **gap 1972–1998**: forecast only |
| **Norrtälje** | **none in town**; Svanberga A **98490** (9 km) | 98490 1995→ (2019 thin); Norrtälje 2 (98460) 1961–1984, closed | Norrveda **98500** (16 km) 1945→ (thin 1997–98) | Svanberga A 1996→ | No | ⚠ **gap: no long station**, forecast only |

The corrected archive stops about 4 months back (2026-08-31 on the day of this run), and `latest-months` starts mid-August. Together they give a continuous record up to yesterday [5][13].

## 3. Recorded choice for story 7.6 (owner to confirm)

| | Choice | Why |
|---|---|---|
| **Comparison towns** | **Stockholm** (98230, history 98210 + the Stockholm 1756 series) and **Uppsala** (97510, history 97520 + the Uppsala 1722 series) | the only towns whose current station sits on a long-series site [9][11] |
| **Other towns** | Södertälje, Västerås, Norrtälje: today's forecast from snow1g at the town's coordinates, with no history comparison. Option: add Södertälje (97120, 1921→) as a third comparison | Västerås has a 26-year gap; Norrtälje has no long station [13] |
| **Measure 1: temperature** | Observed **daily mean** (p2) for *yesterday*, plus **today's forecast** mean, min and max from snow1g `air_temperature`. Both compared with the same calendar date in history | the historical series are daily means; today's observed daily mean only exists tomorrow [2][5] |
| **Measure 2: precipitation** | Observed **daily sum** (p5, 06–06 UTC) for yesterday, plus today's forecast sum and probability from snow1g | Uppsala's precipitation record runs back to 1836; Stockholm's to 1859 [13] |
| **Cloudiness** | **Not compared with history in v1.** Show today's cloud cover (snow1g `cloud_area_fraction`, oktas) as context only | only Uppsala Flygplats has an active long cloud record (1944→), and it is hourly in percent while the forecast is in oktas: a weak match [5][6] |
| **Not used** | pmp3g (retired), mesan2g v1/v2 (gone). Mesan v3 stays an option for an "observed now" value at grid points | [3][8] |
| **Fetch** | One scheduled job (hourly), sequential, writing static JSON with provenance (FR-DAT-01) | fair-use rules [1][2] |

## Cross-dimension insights

- **Change risk is concentrated in the forecast and analysis APIs, not in metobs.** Both grid APIs changed version in 2026, while metobs is still on `version/1.0` with the same structure [3][5][14]. For a low-maintenance corner (NFR-OPS-01), let the *observed* half (metobs) carry the comparison and treat the forecast half as optional. If snow1g breaks, the corner can still show "yesterday compared with the past".
- **Licence and fair use fit the static-site design:** CC BY needs only one attribution line, and the "don't refetch" rule rewards the scheduled-JSON pattern the degradation rule needs anyway [1][2].
- **The heat-island adjustment and the station choice are linked.** The two stations that match the long series best are the ones with the strongest documented urban warming [10][11]. That is a reason to compare with the *observed* series, not the homogenised one.

## Recommendations

1. **Confirm A-01 as holding for the API data** and close RT-05. Feeds: project brief, assumption A-01; FR-WEB-08 credit line. *Confidence: high (primary source plus catalogue metadata).*
2. **Story 7.6 uses the choice in section 3.** Feeds: epic-website-experience story 6; epic-weather-data-pipeline (FR-DAT-02). *Confidence: high for Stockholm; medium for Uppsala, whose station identity is inferred from the move date and coordinates.*
3. **Implement the degradation rule and subscribe to the SMHI RSS** for change notices (NFR-OPS-01, R-06). Write the endpoint URLs in one config file, so a version bump is a one-line change. *Confidence: high (failures observed directly).*
4. **Compare with observed values, not homogenised ones**, or label the comparison as indicative. Feeds: FR-WEB-05 copy and the sibling run research/smhi-series (FR-DAT-03). *Confidence: high (SMHI's own statement about the adjustment).*

## Open questions

- **Is 97510 the Uppsala University Geocentrum station?** The evidence is indirect (the position change in 1998-01 matches the documented move). Ask SMHI customer service, or check Uppsala University's Celsius site.
- **Will Bolin (Stockholm) and Uppsala University keep publishing their series past SMHI's last file?** That belongs to research/smhi-series.
- **The "today" daily mean:** combining today's observed hours (p1) with forecast hours (snow1g) would give a better "today" figure than the forecast alone. That is a design choice for story 7.6, not a research gap.

## Source appendix

| # | Claim / finding it supports | Publisher | Pub date | Accessed | Confidence |
|---|---|---|---|---|---|
| [1] | Licence CC BY 4.0 SE; usage guidelines; no mass download; IP blocking; maintenance windows | [SMHI, Villkor för användning](https://www.smhi.se/data/om-smhis-data/villkor-for-anvandning) (imports/villkor.txt) | 2026-06-15 (updated) | 2026-12-23 | high |
| [2] | FAQ: licence, scheduling, fair use, missing data, quality, daily-value time stamps, change notice periods, RSS | [SMHI, Frågor och svar om SMHIs data](https://www.smhi.se/data/om-smhis-data/fragor-och-svar) (imports/fragor-svar.txt) | 2026-03-30 (updated) | 2026-12-23 | high |
| [3] | PMP3gv2 → SNOW1gv1 and Mesan2gv1 → Mesan2gv2, retired 2026-03-31 | [SMHI, API för PMP3 avvecklas 31 mars](https://www.smhi.se/data/om-smhis-data/uppdateringar-oppna-data/uppdateringar-i-smhis-oppna-data/2026-03-16-api-for-pmp3-avvecklas-31-mars) (imports/pmp3-avvecklas.txt) | 2026-03-16 | 2026-12-23 | high |
| [4] | New APIs launched autumn 2025; transition announced 2025-09 | [SMHI, Nya API:er för meteorologiska prognoser och analyser](https://www.smhi.se/data/om-smhis-data/uppdateringar-oppna-data/uppdateringar-i-smhis-oppna-data/2025-09-12-nya-apier-for-meteorologiska-prognoser-och-analyser) (imports/nya-apier.txt) | 2025-09-12 | 2026-12-23 | high |
| [5] | metobs parameters, station lists, station positions, periods, sample data, quality codes (CSV header), cache headers, CORS | [SMHI metobs API, live](https://opendata-download-metobs.smhi.se/api/version/1.0.json) (samples/) | live | 2026-12-23 | high |
| [6] | snow1g v1 point forecast, parameter definitions (units, 9999), steps, cache headers | [SMHI snow1g v1 parameter.json, live](https://opendata-download-metfcst.smhi.se/api/category/snow1g/version/1/parameter.json) (samples/fc-snow1g-v1.json, snow1g-parameter.json) | live | 2026-12-23 | high |
| [7] | mesan2g v3 point analysis, parameter definitions | [SMHI mesan2g v3 parameter.json, live](https://opendata-download-metanalys.smhi.se/api/category/mesan2g/version/3/parameter.json) (samples/fc-mesan2g-v3.json, mesan2g-v3-parameter.json) | live | 2026-12-23 | high |
| [8] | Failure probes: pmp3g v2 404, mesan2g v1/v2 404, metobs 404/406 HTML bodies, empty value array | [SMHI download services, live probes](https://opendata-download-metfcst.smhi.se/api/category/pmp3g/version/2/geotype/point/lon/18.0549/lat/59.3417/data.json) (samples/fc-pmp3g-v2-404-headers.txt, metobs-97520-p5-latest-day.json) | live | 2026-12-23 | high |
| [9] | Stockholm observed at the observatory on Sveavägen since 1756; Uppsala moved 1998 to Geocentrum, run by Uppsala University with data also collected by SMHI | [SMHI, Centennial stations – mycket långa mätserier](https://www.smhi.se/kunskapsbanken/meteorologi/meteorologiska-matningar/centennial-stations---mycket-langa-matserier) (imports/centennial-stations.txt) | n.d. | 2026-12-23 | high |
| [10] | Stockholm series homogenised (urban correction), hosted and updated daily by the Bolin Centre | [SMHI, Stockholms temperaturserie](https://www.smhi.se/data/temperatur-och-vind/temperatur/stockholms-temperaturserie) (imports/stockholms-temperaturserie.txt) | 2026-11-11 (updated) | 2026-12-23 | high |
| [11] | Uppsala series 1722–2025 download; moved January 1998; urban heat island ≈ +0.6 °C since 2010 | [SMHI, Uppsalas temperaturserie](https://www.smhi.se/data/temperatur-och-vind/temperatur/uppsalas-temperaturserie) (imports/uppsalas-temperaturserie.txt) | 2026-11-17 (updated) | 2026-12-23 | high |
| [12] | Metobs download metadata binds downloads to the terms of use | [SMHI open-data catalogue, ISO 19139 record](https://opendata-catalog.smhi.se/md/25080190-38ba-4279-a65d-d9ef8d0bf949) (imports/md-25080190-….xml) | live | 2026-12-23 | high |
| [13] | Yearly coverage of the corrected-archive CSVs (p2, p5) for the candidate stations; archive end date | [SMHI metobs corrected-archive CSVs, computed](https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/2/station/98230/period/corrected-archive/data.csv) (samples/archive-coverage.txt; coverage.py) | live | 2026-12-23 | high |
| [14] | The docs sitemap lists mesan2gv3 (no v2) and snow1gv1 | [SMHI open-data docs sitemap](https://opendata.smhi.se/sitemap.xml) | live | 2026-12-23 | medium |

## Staleness map

Computed with `recon_kit.py staleness` from the ledger. Windows: api and api-change 1 month (versions); failure and limits 6 months; licence and stations 12 months. Ledger claim ids are C1–C12; they are claim keys, not appendix numbers.

| Claim | Class | Source date | Re-check by | Note |
|---|---|---|---|---|
| C4 snow1g v1 works (units, steps) | api | 2026-12 | **2027-01-01** | version claim: re-probe before building story 7.6 |
| C5 mesan2g v3 works | api | 2026-12 | 2027-01-01 | |
| C6 metobs latest-day / latest-months / archive behaviour | api | 2026-12 | 2027-01-01 | |
| C3 pmp3g retired | api-change | 2026-03 | (flagged stale) | a past event, re-confirmed live today (404); stays true |
| C2 no numeric rate limit | limits | 2026-06 | (flagged stale) | terms page (updated 2026-06-15) re-read today; re-check 2027-06 |
| C8 change-notice periods 3/6 months | failure | 2026-03 | (flagged stale) | FAQ (updated 2026-03-30) re-read today; re-check 2027-06 |
| C7 HTML error bodies, empty arrays | failure | 2026-12 | 2027-06-01 | |
| C1 licence CC BY 4.0 | licence | 2026-06 | 2027-06-01 | |
| C9–C12 station records | stations | 2026-12 | 2027-12-01 | |

The script flags three claims as stale because of their source page dates, though all three were re-read on 2026-12-23. **The earliest real re-check is 2027-01-01** (the API version claims): re-probe the three endpoints just before story 7.6 is built.
