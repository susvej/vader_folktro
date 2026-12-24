---
topic: SMHI current-weather APIs for the hemma region
type: technical
decision: Which SMHI API, stations and variables story 7.6 (FR-WEB-05, FR-DAT-02) uses; whether A-01 holds for API data; how the corner degrades (NFR-OPS-01)
preset: standard
created: 2026-12-23T17:40
---

- (decision) Plan approved via user's request: straightforward topology, inline (no researcher subagents); dimensions D1 API catalogue (metobs, pmp3g/snow1g forecast, mesan analysis), D2 licence and rate limits (A-01), D3 failure behaviour (NFR-OPS-01), D4 hemma stations and record length; one live call saved to samples/; output folder fixed by user as research/smhi-api
- (decision) Plan gate not re-asked: the user's message carried scope and done criteria; ticket is hitl with owner sign-off at the end
- (source) Live API batch 2026-12-23: metobs parameter list, station lists p1/2/5/7/16, station metadata, latest-day/latest-months samples, corrected-archive CSV coverage; snow1g v1 point + parameter.json; mesan2g v3 point + parameter.json; probes of pmp3g v2, mesan2g v1/v2, error paths (samples/)
- (source) SMHI pages batch: villkor-for-anvandning (upd 2026-06-15), fragor-och-svar (upd 2026-03-30), PMP3 avvecklas (2026-03-16), nya API:er (2025-09-12), Stockholms/Uppsalas temperaturserie (upd 2026-11), centennial stations; ISO 19139 metadata for metobs (imports/)
- (claim) ref=[1] status=verified class=licence pub=2026-06 — SMHI open data is CC BY 4.0 SE; derivative works and commercial use allowed; name SMHI as source and state changes (terms page + FAQ + metobs ISO metadata binding downloads to the terms)
- (claim) ref=[2] status=verified class=limits pub=2026-06 — No numeric rate limit published; fair-use guidelines: documented APIs only, no mass download, no refetching, honour cache metadata; IP blocking for obvious abuse
- (claim) ref=[3] status=verified class=api-change pub=2026-03 — PMP3gv2 forecast API retired 2026-03-31, replaced by SNOW1gv1 (SMHI notice + live 404 on pmp3g URL)
- (claim) ref=[4] status=verified class=api pub=2026-12 — snow1g v1 point forecast works: ~10 days, hourly then coarser, air_temperature Cel, cloud_area_fraction oktas, precipitation kg/m2, missing 9999, max-age 3600 (live + parameter.json)
- (claim) ref=[5] status=verified class=api pub=2026-12 — mesan2g v3 point analysis works: last 24 hourly analyses incl. air_temperature, cloud_area_fraction (oktas), precipitation_amount_last_1_hours; v1 and v2 return 404 (live)
- (claim) ref=[6] status=verified class=api pub=2026-12 — metobs latest-day hourly temperature at 98230 returns 25 hourly values with quality codes; daily mean lags 1 day; corrected-archive ends 2026-08-31 and latest-months covers since 2026-08-15 (live)
- (claim) ref=[7] status=verified class=failure pub=2026-12 — Error responses are HTML not JSON: 404 for unknown station/parameter/missing period, 406 for corrected-archive as JSON; a station with no recent value returns 200 with empty value array (live probes)
- (claim) ref=[8] status=verified class=failure pub=2026-03 — SMHI announces minor service changes ~3 months and major ~6 months ahead via Uppdateringar öppna data + RSS; no operational status feed (FAQ; consistent with PMP3 notice 2025-09 -> retirement 2026-03)
- (claim) ref=[9] status=verified class=stations pub=2026-12 — Stockholm: 98210 Observatoriekullen 1859-2024-03 continuous + 98230 Observatoriekullen A 1996-now at identical coordinates (station metadata + SMHI centennial page)
- (claim) ref=[10] status=unverified class=stations pub=2026-12 — Uppsala: 97510 Uppsala Aut is the Geocentrum site of the long series since 1998-01 (inferred from position change date matching SMHI's stated 1998 move; not stated outright)
- (claim) ref=[11] status=verified class=stations pub=2026-12 — Västerås 96350 has no data 1972-1998; Södertälje 97120 temp 1921-now near-continuous; Norrtälje has no long active station (Svanberga A 1995-now, Norrveda precip 1945-now) (archive coverage)
- (claim) ref=[12] status=verified class=stations pub=2026-12 — Uppsala 97520 daily precipitation 1836-now continuous; Uppsala Flygplats 97530 hourly cloud 1944-now is the only active long cloud record in hemma (station lists + coverage)
- (event) Docs site opendata.smhi.se is a JS app (WebFetch and curl got empty shells); units read from machine-readable parameter.json endpoints and quality codes from the metobs CSV header instead
- (event) Raw corrected-archive CSVs (24 MB) used for coverage then deleted from samples/; coverage kept in samples/archive-coverage.txt, script in coverage.py; the pipeline (FR-DAT-01) fetches archives itself
- (event) Mechanical citation check ok (14/14). Semantic check done inline by the lead against the sample and import files, not by a fresh-context subagent (no subagents in this run)
- (event) HTML briefing and doc_standards review (bmad-review structure,prose) not run; offered to owner
- (event) Run complete: smhi-api.md (report + API sheet + station table + decision) and summary.md (sign-off line) written; tally 11 verified / 1 unverified
- (decision) Owner sign-off given in chat 2026-12-23; summary.md status set to signed-off
