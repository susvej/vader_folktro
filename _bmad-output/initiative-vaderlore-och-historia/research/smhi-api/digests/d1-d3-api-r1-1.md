# Digest: D1 API catalogue, D2 licence and limits, D3 failure behaviour (round 1, inline)

Accessed 2026-12-23. Evidence: live calls (files in ../samples/) and SMHI pages (stripped text in ../imports/).

## Claims

| claim | source | publisher | pub_date | accessed | confidence | class |
|---|---|---|---|---|---|---|
| The metobs API (opendata-download-metobs.smhi.se/api/version/1.0) lists 51 parameters, among them 1 hourly air temperature, 2 daily mean temperature (00 UTC), 19/20 daily min/max, 5 daily precipitation (06), 7 hourly precipitation, 16 total cloud cover hourly (%), 13 present weather | samples/metobs-version.json (live) | SMHI | live 2026-12-23 | 2026-12-23 | high | api |
| Each station has the periods latest-hour, latest-day, latest-months and corrected-archive; JSON, XML and CSV links are provided | samples/st-98230-p1.json, samples/metobs-98230-p1-latest-day.json | SMHI | live | 2026-12-23 | high | api |
| Hourly temperature at Stockholm-Observatoriekullen A (98230), latest-day: 25 values, last 2026-12-23T22:00Z = 3.3 °C, quality G; timestamps are epoch ms in UTC | samples/metobs-98230-p1-latest-day.json | SMHI | live | 2026-12-23 | high | api |
| The daily mean temperature (parameter 2), latest-months at 98230: 130 values, most recent ref 2026-12-22 = 3.0 °C, quality Y (the value lags one day) | samples/metobs-98230-p2-latest-months.json | SMHI | live | 2026-12-23 | high | api |
| The daily precipitation (parameter 5) at 98230, latest-day: one value, 06–06 UTC window, ref 2026-12-22, 0.0 mm, G | samples/metobs-98230-p5-latest-day.json | SMHI | live | 2026-12-23 | high | api |
| Total cloud cover (parameter 16) at Uppsala Flygplats (97530): hourly, unit percent, 100 at 22Z | samples/metobs-97530-p16-latest-day.json, stations/parameter-16.json | SMHI | live | 2026-12-23 | high | api |
| Metobs Cache-Control is max-age=60 for the parameter list and max-age=600 for latest-day data; responses carry Access-Control-Allow-Origin: * (browser fetch possible) | samples/metobs-version-headers.txt, samples/latest-hour-headers.txt | SMHI | live | 2026-12-23 | high | api |
| The forecast API PMP3gv2 was retired on 31 March 2026 and replaced by SNOW1gv1; Mesan2gv1 was retired on the same date and replaced by Mesan2gv2 | imports/pmp3-avvecklas.txt | SMHI | 2026-03-16 | 2026-12-23 | high | api-change |
| The pmp3g v2 point URL now returns 404 (an HTML page from the Varnish cache) | samples/fc-pmp3g-v2-404-headers.txt (live) | SMHI | live | 2026-12-23 | high | api-change |
| The snow1g v1 point URL (…/api/category/snow1g/version/1/geotype/point/lon/{lon}/lat/{lat}/data.json) works: 94 time steps from 2026-12-23T23Z to 2027-01-03T06Z; it snaps to the nearest grid point (18.0333, 59.3314 for Observatoriekullen); Cache-Control max-age=3600 | samples/fc-snow1g-v1.json, fc-snow1g-v1-headers.txt | SMHI | live | 2026-12-23 | high | api |
| snow1g fields include air_temperature, cloud_area_fraction (8 in the sample, with low 8, medium 7, high 4: the scale is probably octas 0–8, not percent), precipitation_amount_mean/median/min/max, probability_of_precipitation, symbol_code; the time key is "time" (pmp3g used "validTime") | samples/fc-snow1g-v1.json | SMHI | live | 2026-12-23 | medium (unit inferred) | api |
| The Mesan2g v2 point URL returns 404 today; the docs sitemap lists only mesan2gv3, so Mesan has moved on again since the March notice | live probe; opendata.smhi.se/sitemap.xml | SMHI | live | 2026-12-23 | medium | api-change |
| Licence: SMHI open data is CC BY 4.0 SE; copying, distributing and derivative works are allowed, commercial use included; you must name SMHI as the source and say whether you changed the material | imports/villkor.txt; imports/fragor-svar.txt | SMHI | 2026-06-15 (page updated) | 2026-12-23 | high | licence |
| Exception: impact-based weather warnings have separate terms (they may not be changed) | imports/villkor.txt | SMHI | 2026-06-15 | 2026-12-23 | high | licence |
| No numeric rate limit is published. The guidelines: use only documented APIs; avoid mass downloads; do not fetch the same data again; respect the cache metadata; SMHI may block IPs for obvious abuse and keeps maintenance windows | imports/villkor.txt | SMHI | 2026-06-15 | 2026-12-23 | high | limits |
| FAQ: parallel connections are fine when each one corresponds to an end user; cache warming should use one connection; forecasts update once an hour; fetching one parameter from 10–100 stations is fine | imports/fragor-svar.txt | SMHI | 2026-03-30 | 2026-12-23 | high | limits |
| FAQ: minor changes to download services are announced about 3 months ahead and major ones about 6 months ahead, through the "Uppdateringar öppna data" page and RSS; current operational status is not published as a feed | imports/fragor-svar.txt | SMHI | 2026-03-30 | 2026-12-23 | high | failure |
| FAQ: the latest-hour value can be missing (the station reports once or twice a day, is out of service, or reported outside the time window); values that fail the quality check are filtered out; a period may be absent for closed or new stations | imports/fragor-svar.txt | SMHI | 2026-03-30 | 2026-12-23 | high | failure |
| FAQ: real-time data can be wholly unreviewed; values before 2010 that passed only a simple check are marked yellow (Y); daily precipitation is G once automatic checks pass | imports/fragor-svar.txt | SMHI | 2026-03-30 | 2026-12-23 | high | quality |
| FAQ: a daily value is stamped at the end of its 24-hour window and covers the 24 hours before that | imports/fragor-svar.txt | SMHI | 2026-03-30 | 2026-12-23 | high | api |
| An unknown station, an unknown parameter, or a period a station lacks all return HTTP 404 with an HTML body (Tomcat or Varnish), not JSON | live probes 2026-12-23 | SMHI | live | 2026-12-23 | high | failure |
| A station that exists but has no recent value returns HTTP 200 with an empty value array (Uppsala 97520, parameter 5, latest-day) | samples/metobs-97520-p5-latest-day.json | SMHI | live | 2026-12-23 | high | failure |
| The FAQ says the safe way to get URLs is to traverse from /api/version/latest.json, because direct URLs "are not permanent and may change" | imports/fragor-svar.txt | SMHI | 2026-03-30 | 2026-12-23 | high | failure |

## Leads
- The snow1g parameter units (octas or %) and the missing-value marker: the docs are a JS app; trying the JS bundles.
- Mesan2gv3 point URL: an hourly analysis gives an "observed now" value for any town without a station.

## Looked for, not found
- A published numeric rate limit or HTTP 429 behaviour: none in the terms or the FAQ.
- An SMHI status page or feed: the FAQ says current operational status is not published as a feed.
