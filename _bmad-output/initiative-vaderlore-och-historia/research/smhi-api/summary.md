---
title: 'Summary: SMHI current-weather API for the hemma region (spike 3, RT-05)'
ticket: spike-what-does-smhis-current-weather-api-offer-for-the-hemma-region
report: smhi-api.md
status: signed-off
created: '2026-12-23'
---

# Summary: SMHI current-weather API for the hemma region

The full report, with sources, is [smhi-api.md](smhi-api.md). The evidence is in [samples/](samples/), [imports/](imports/), [digests/](digests/) and [claims.md](claims.md).

## Answers to the spike question

- **APIs:** **metobs** (station observations: hourly and daily temperature, daily and hourly precipitation, hourly cloud cover) and **snow1g v1** (point forecast for about 10 days: temperature, precipitation, cloud cover in oktas). **mesan2g v3** (hourly gridded analysis) is an option. The brief's assumed forecast API, **pmp3g, was retired on 31 March 2026** and returns 404.
- **Licence (A-01): confirmed.** The data is CC BY 4.0 SE. Derivative works are allowed, with attribution: "Källa: SMHI", plus a note saying the data was processed.
- **Rate limits:** no numeric limit is published. The fair-use rules are: no mass downloads, do not fetch the same data again, honour the cache headers. An hourly job of about 10 requests is well inside them.
- **Failure behaviour:** errors are **HTML** 404 or 406 pages, not JSON. A station that has gone quiet returns **200 with an empty array**. Missing forecast values are **9999**. Changes are announced 3–6 months ahead on SMHI's update page (with RSS), but there is no live status feed.
- **Stations:** Stockholm (98230 on Observatoriekullen, history from 1859) and Uppsala (97510 at Geocentrum since 1998; precipitation from 1836) match the long series. Södertälje (97120) has a record from 1921. **Gaps:** Västerås has no data 1972–1998. Norrtälje has no long station (Svanberga A only from 1995).

## Recorded decision for story 7.6

1. **Compare with history in Stockholm and Uppsala.** Södertälje is an optional third. Västerås and Norrtälje show today's forecast only.
2. **Variables:** temperature, as yesterday's observed daily mean plus today's forecast mean, min and max; and precipitation, as yesterday's observed daily sum plus today's forecast sum and probability. Both are compared with the same date in history.
3. **Cloudiness is shown but not compared with history in v1.** Only Uppsala Flygplats has a long cloud record, and it is in percent while the forecast is in oktas.
4. **Compare with the observed series, not the homogenised ones,** or label the comparison as indicative. The homogenised series are adjusted for the urban heat island (about +0.6 °C in Uppsala since 2010).
5. **Delivery:** an hourly scheduled fetch writes static JSON with provenance. The corner hides itself when that file is missing, unparseable, contains 9999 values, or is stale. Endpoint URLs live in one config file, and the SMHI RSS is followed.

## Open points

- Uppsala Aut (97510) being the university's Geocentrum station is inferred, from its 1998 move matching the documented move. SMHI customer service could confirm it.
- Re-probe snow1g, mesan2g v3 and metobs before building story 7.6 (staleness map: 2027-01-01).

## Sign-off

- [x] Owner sign-off: I accept the recorded decision above for story 7.6, and that A-01 holds for SMHI's API data.
  Signed: Susanne (in chat)   Date: 2026-12-23
