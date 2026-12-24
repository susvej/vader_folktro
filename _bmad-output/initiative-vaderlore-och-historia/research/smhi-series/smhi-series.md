---
title: 'technical research: SMHI long series and regional precipitation series'
type: 'technical'
topic: 'SMHI long series (Uppsala 1722, Stockholm 1756) and long daily precipitation series for Stockholm/Uppsala'
decision: 'Which long series to build on (FR-DAT-03, FR-TST-07) and whether licence assumption A-01 holds (NFR-LIC-03)'
source: 'native run (inline, straightforward topology); spike 4, RT-04 + RT-06'
status: complete
preset: 'standard'
validation: 'normal'
created: '2026-12-23'
updated: '2026-12-23'
claims_verified: 6
claims_unverified: 2
claims_overturned: 0
---

# SMHI long series and regional precipitation series

**Decision this research serves:** which long series feed 5.1 (series to derived results) and 4.4 (own tests), which precipitation series serves the Sjusovardagen test (FR-TST-07), and whether A-01 holds, so that NFR-LIC-03 can be written.

## Summary

1. **Uppsala (from 1722) is temperature only.** SMHI's file has observed and homogenised daily mean temperature for every day from 1722-01-12 to 2025-12-31 [1][2]. It has **no air pressure**, so brief FR-DAT-03 ("daily temperature and air pressure") needs correcting [2]. No downloadable Uppsala pressure series from 1722 was found, and the owner has decided to treat it as unavailable (2026-12-23). SMHI open data has Uppsala pressure only from 1961 [17].
2. **SMHI does not host the Stockholm series (from 1756).** SMHI's page points to the Bolin Centre, Stockholm University [4]. There, daily mean temperature runs from 1756-01-01 to the present in three variants (raw, homogenised, homogenised plus a summer correction), updated daily [5]. Sea-level pressure covers 1756–2012 [6]. **The licence is ODC-By, not CC BY 4.0** [5][7].
3. **Precipitation: the longest usable series is SMHI station 97520 Uppsala, daily from 1836-01-01 to the present.** In the archive every day is present, and 27 July appears in all 191 years [13]. Stockholm 98210 covers 1859 to March 2024 with 1863 missing, and that station has closed [14]. Older records (Uppsala from 1739, Stockholm from 1785) exist only on paper or as monthly analyses. No digitised daily series was found [15].
4. **A-01 is CONFIRMED for SMHI open data** (CC BY 4.0, derivative works and commercial use allowed) [8][9][10][11]. Two caveats: (a) the Stockholm series is not SMHI data, so ODC-By applies to it; (b) the zip and its page do not state a licence for the Uppsala zip; by owner decision (2026-12-23) we treat it as covered by CC BY 4.0.
5. **SMHI prescribes no exact credit sentence.** The terms say only "ange SMHI som källa" (credit SMHI as the source) and "ange om du har ändrat i licensmaterialet" (state whether you changed the licensed material) [8]. The Uppsala file also asks users to cite Bergström & Moberg (2002) [2].

**Biggest caveat:** precipitation from 97520 is quality-controlled but **not homogenised**. The station moved in December 1997, and Y-flagged ("suspect or aggregated") values cluster in 1960–1989 [13].

**Sign-off (builder):** ☑ Confirmed by the owner in chat, 2026-12-23, with two decisions: (1) the Uppsala zip is treated as CC BY 4.0; (2) no Uppsala pressure series from 1722 is assumed to exist.

---

## Data sheets

### Data sheet A: Uppsala daily temperature 1722–2025 (SMHI / Bergström)

| Field | Value |
|---|---|
| Variables | Daily mean air temperature, °C: col 4 **observed**; col 5 **corrected for the urban effect** (homogenised, adjusted to the rural conditions of 1853). Col 6 gives the data source: 1 Uppsala, 2 Risinge, 3 Betna, 4 Linköping, 5 Stockholm, 6 interpolated [2] |
| Not included | **Air pressure** (it was reconstructed in Bergström & Moberg 2002 but is not in this file) [2]; precipitation |
| Years (measured) | 1722-01-12 → 2025-12-31; 111,023 rows = every calendar day, no blanks. Days from other stations: Risinge 2,325 (1732–40), Betna 90 (1741–45), Linköping 470 (1750–51), Stockholm 2,122 (1756–1835); interpolated 152 (1722–55) [1][2] |
| Version | File dated 2026-01-09; SMHI page updated 2026-11-17 [1]. The urban correction was updated after 2000 because the heat island has grown [2]. Values before about 1860 are "mindre säkra" (less reliable), especially in the 1700s [1][3] |
| Format | ZIP (595.7 kB) holding `uppsala_tm_1722_2025.dat` (fixed-width, whitespace-separated, CRLF line endings, decimals without a leading zero such as `.9`) and `uppsala_tm_1722-2025.txt` (file description) [1][2] |
| Download URL | https://www.smhi.se/download/18.78f4b4b41a0f1235dbe61df/1794929147282/uppsala_tm_1722_2025.zip (landing page: https://www.smhi.se/data/temperatur-och-vind/temperatur/uppsalas-temperaturserie). The URL changes with each yearly reissue, so link to the landing page |
| Licence | SMHI open data: Creative Commons Erkännande 4.0 SE (CC BY 4.0) [8]. Neither the file nor its page states a licence. **Owner decision (2026-12-23): treated as covered by SMHI's CC BY 4.0.** Basis: it is published under smhi.se/data, and the copyright page points data users to the open-data terms [12] |
| Credit text (exact) | SMHI: "Du ska ange SMHI som källa och även ange om du har ändrat i licensmaterialet." [8] The file asks: "NB! Users of the file 'uppsala_tm_1722_2025.dat' are asked to refer to: Bergström, H., Moberg, A.: Daily air temperature and pressure series for Uppsala (1722-1998), Climate Change, 53:213-252." [2] |
| Suggested credit line | "Källa: SMHI, Uppsalas temperaturserie (bearbetad av H. Bergström, Uppsala universitet; Bergström & Moberg 2002, Climatic Change 53:213–252). Licens CC BY 4.0. Bearbetad: <describe the change>." |
| Sample | [samples/uppsala_tm_sample.dat](samples/uppsala_tm_sample.dat), [samples/uppsala_tm_1722-2025_filedescription.txt](samples/uppsala_tm_1722-2025_filedescription.txt) |

### Data sheet B: Stockholm daily temperature from 1756 (Bolin Centre, Stockholm University)

| Field | Value |
|---|---|
| Variables | `date, raw, homo, adjust, site`. **raw** = not homogenised; **homo** = urban-heat-island adjustment after 1870 (after 1967, on average 0.8 °C colder than raw), Uppsala infill for 1756 and 1763, −0.7 °C for 1819-08-01 to 1825-01-13; **adjust** = homo plus a May–August correction before 1859 (−0.7 °C in June and July). The source rates adjust as best for May–August climatology. site: 1 Stockholm manual, 2 Uppsala adjusted, 3 SMHI automatic station 98230 (from 2013) [5] |
| Years (measured) | 1756-01-01 → 2026-12-22; 98,972 rows = every calendar day; 7 raw values are −999.0 [5] |
| Version | Dataset version 2 (2020-01-29), updated **daily**: data from 2013 onward are fetched from SMHI open data, station 98230, and used unchanged in raw [5] |
| Format | CSV with a header row, °C to 0.1, missing value −999.0 (raw only) [5] |
| Download URL | https://bolin.su.se/data/data/stockholm_daily_mean_temperature.csv (landing page: https://bolin.su.se/data/stockholm-historical-temps-daily) |
| Licence | **Open Data Commons Attribution License (ODC-By)**, use limitations "None" [5] |
| Credit text (exact) | "Anders Moberg (2020) Stockholm Historical Weather Observations — Daily mean air temperatures since 1756. Dataset version 2. Bolin Centre Database. https://doi.org/10.17043/stockholm-historical-daily-temperature-2" [5]. ODC-By requires: "You must attribute any public use of the database, or works produced from the database, in the manner specified in the license … make clear to others the license of the database and keep intact any notices on the original database." [16] |
| Sample | [samples/stockholm_daily_mean_temperature_sample.csv](samples/stockholm_daily_mean_temperature_sample.csv) |

### Data sheet C: Stockholm sub-daily sea-level pressure 1756–2012 (Bolin Centre)

| Field | Value |
|---|---|
| Variables | Sea-level pressure in hPa, readings for morning, noon and evening; **hom** and **nonhom** files [6] |
| Years | 1756-01-01 → 2012-12-31 (2 readings a day until 1784-05-31, then 3). **Not updated after 2012.** Later values can be joined from SMHI open data (98230, hourly from 2012-11) [6][17] |
| Format | ZIP containing .txt and .tsv files; columns year, month, day, morning, noon, evening; missing = NaN; README included [6] |
| Download URL | https://bolin.su.se/data/data/stockholm-historical-slp-daily.zip |
| Licence / credit | ODC-By. "Anders Moberg (2019) Stockholm Historical Weather Observations — Sub-daily sea level pressure since 1756. Dataset version 1. Bolin Centre Database. https://doi.org/10.17043/stockholm-historical-daily-slp-1" [6] |
| Sample | [samples/stockholm_SLP_hom_sample.txt](samples/stockholm_SLP_hom_sample.txt), [samples/README_stockholm_daily_sea_level_pressure.txt](samples/README_stockholm_daily_sea_level_pressure.txt) |

### Data sheet D: Uppsala daily precipitation from 1836 (SMHI open data, station 97520)

| Field | Value |
|---|---|
| Variables | Precipitation total in mm for one day (parameter 5, "summa 1 dygn, 1 gång/dygn, kl 06"), with a quality code (G = checked and approved; Y = suspect or aggregated) [13] |
| Years (measured) | 1836-01-01 → 2026-08-31 in the corrected archive (later months come from SMHI's other API periods); 69,640 rows = every day; 190 complete years; 27 July present in all 191 years; G 63,421, Y 6,219 (all Y values fall in 1960–1989) [13] |
| Version | Quality-controlled history ("Kvalitetskontrollerade historiska data"); **not homogenised**. Two positions: 1836-01-01 to 1997-12-18 (13 m a.s.l.), then from 1997-12-01 (23.5 m a.s.l.); gauge 2.0 m above ground; the day runs 06–06 UTC and the file names the "representative day" [13]. Historical notes: the gauge never had a wind shield, and readings were in hundredths of a mm from 1868, tenths from 1925 [15] |
| Format | Semicolon-separated CSV, UTF-8 with BOM, a metadata header, then `Från Datum Tid (UTC);Till Datum Tid (UTC);Representativt dygn;Nederbördsmängd;Kvalitet` [13] |
| Download URL | https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/5/station/97520/period/corrected-archive/data.csv (other periods: `latest-months`, `latest-day`) |
| Licence | CC BY 4.0 (SMHI open data; the API is in SMHI's open-data catalogue) [8] |
| Credit text (exact) | "Du ska ange SMHI som källa och även ange om du har ändrat i licensmaterialet." [8] Suggested: "Källa: SMHI öppna data, station 97520 Uppsala, nederbörd. Licens CC BY 4.0." |
| Sample | [samples/smhi_metobs_p5_97520_uppsala_sample.csv](samples/smhi_metobs_p5_97520_uppsala_sample.csv) |

### Data sheet E: Stockholm daily precipitation 1859–2024 (SMHI open data, station 98210)

| Field | Value |
|---|---|
| Variables / format / licence | As data sheet D [14] |
| Years (measured) | 1859-01-01 → 2024-03-31; 59,991 rows; **all of 1863 missing**; G 47,718, Y 12,273. The station is closed; 98230 (Observatoriekullen A) has only 1,371 precipitation days since 1996, so it **does not continue** this series [14] |
| Download URL | https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/5/station/98210/period/corrected-archive/data.csv |
| Sample | [samples/smhi_metobs_p5_98210_stockholm_sample.csv](samples/smhi_metobs_p5_98210_stockholm_sample.csv) |

### Precipitation answer (AC 2)

**The longest usable regional daily precipitation series is SMHI open data station 97520 Uppsala, 1836-01-01 to the present: complete, CC BY 4.0, quality-controlled but not homogenised.** [13] It is also the earliest-starting station in SMHI's national daily precipitation catalogue [13]. No digitised daily series from before 1836 was found. Stockholm (from 1785) and Uppsala (from 1739, with many gaps) exist as monthly and annual analyses in SMHI RMK 27 (1980), which also found the early values "much too low" [15].

### A-01 (AC 3)

**A-01 CONFIRMED for SMHI open data.** SMHI's terms page (updated 2026-06-15) says, exactly: "Med våra öppna data följer licensvillkoren Creative commons Erkännande 4.0 SE. Licensvillkoren innebär att du har tillstånd att kopiera och distribuera våra öppna data samt skapa bearbetningar. Detta är tillåtet även för kommersiella ändamål. Du ska ange SMHI som källa och även ange om du har ändrat i licensmaterialet." [8] The FAQ repeats this word for word [9]. Data policy section 3.2 says the information may be used "utan begränsningar" (without restrictions) [10]. The linked PDF is the Swedish translation of the CC BY 4.0 International licence ("Creative Commons Erkännande 4.0 Internationella Publika Licens"). Its section 3(a) allows sharing "även i ändrad form" (also in modified form) on attribution conditions [11].
**Two limits on A-01:** (1) The Stockholm series from 1756 is Bolin Centre data under **ODC-By**, not SMHI CC BY. ODC-By also allows adaptations with attribution [5][16]. (2) No licence is stated for the Uppsala zip; by owner decision (2026-12-23) we treat it as CC BY 4.0.

---

## Findings by dimension

### D1: Uppsala

SMHI publishes the Uppsala series as one ZIP that it renews each year. The file covers 1722-01-12 to 2025-12-31 with a value for every day: observed and urban-corrected daily mean temperature, plus a code for the source station [1][2]. Gaps before 1773 were filled from Risinge, Bettna, Linköping and Stockholm [1][3]. The site moved in 1853, 1865, 1952, 1959 and January 1998 (confidence: medium, single source) [3]. The page says urban warming at the current site lifts the annual mean by almost 0.6 °C since 2010, and that the urban correction allows for this [1]. Bergström & Moberg (2002) reconstructed sea-level pressure as well, but SMHI's file holds only temperature [2]. SMHI open data has Uppsala pressure only from 1961 (97520) and 1985 (97510), and SMHI daily mean temperature from 1840 [17]. *Ended on: coverage.*

### D2: Stockholm

SMHI's Stockholm page shows a diagram built from Bolin Centre data and sends readers to the Bolin Centre for downloads [4]. The Bolin collection (version 4, 2021) covers temperature, pressure, cloud amount, snow depth and observation times, but **not precipitation** [7]. The daily temperature CSV is complete from 1756 to yesterday. It updates automatically from SMHI station 98230 [5]. Pressure stops in 2012 [6]. *Ended on: coverage.*

### D3: Licence and attribution

Everything SMHI publishes says the same thing: CC BY 4.0 SE, adaptations and commercial use allowed, credit SMHI, and state any changes [8][9][10][11]. The website copyright page asks for "Källa: SMHI" when its diagrams and maps are reused, and points data users to the open-data terms [12]. The stricter "får inte ändras" (must not be changed) rule applies only to impact-based weather warnings [8]. The service rules also apply: use documented APIs only, and avoid mass downloads and downloading the same data repeatedly [8]. The English "Conditions of use" URL returned 404 on 2026-12-23, so use the Swedish page as the canonical reference. *Ended on: coverage.*

### D4: Precipitation

Of 161 SMHI precipitation stations in the Stockholm/Uppsala area, 97520 Uppsala starts first (1836), then 98210 Stockholm (1859) and 106170 Gysinge (1875–1999) [13][14]. 97520 is the only one that is both very long and still running. *Ended on: coverage (the pre-1836 question ended on novelty exhaustion: two searches and the Bolin catalogue found no digitised daily series).*

## Cross-dimension insights

- **The two long series come from different organisations under different licences.** The project's attribution page needs at least three lines: SMHI (CC BY), Bolin Centre / Moberg (ODC-By, with DOI) and Bergström & Moberg (citation requested). NFR-LIC-03 should say "CC BY 4.0 or ODC-By", not just CC BY 4.0.
- **Temperature tests and precipitation tests are bounded by different years.** Temperature-based sayings can be tested from 1722 (Uppsala) or 1756 (Stockholm). Precipitation-based sayings such as Sjusovardagen can be tested only from 1836, giving 190 summers of 27 July plus 7 weeks. That is still a large sample.
- **Bolin's Stockholm temperature series is already partly SMHI open data.** From 2013 its raw column is SMHI station 98230. The newest Stockholm values therefore carry both licences, so a combined credit line is required anyway.

## Recommendations

1. **5.1 / FR-DAT-03:** use data sheet A (Uppsala temperature, observed and homogenised) and data sheet B (Stockholm temperature, all three variants) as the long temperature series. Change FR-DAT-03's wording "temperature and air pressure" to "temperature". There is no Uppsala pressure from 1722 (owner decision). If pressure is needed, use data sheet C (Stockholm 1756–2012) and extend it with SMHI 98230. *(high: verified by download)*
2. **4.4 / FR-TST-07 (Sjusovardagen):** use data sheet D, SMHI 97520 Uppsala precipitation from 1836, and record in the test report that the series is not homogenised and that the station moved in 1997. Consider a sensitivity run without Y-flagged days (1960–1989). *(high for coverage; medium for suitability, because the series is not homogenised)*
3. **NFR-LIC-03:** mark A-01 confirmed for SMHI data, and add ODC-By for the Bolin data. Write one credit line per source, using the suggested credit lines above, plus "bearbetad" (processed) where we derive results. *(high)*
4. **Linking:** link to landing pages, not versioned download URLs; the Uppsala ZIP URL changes each year. Cache downloads locally, as SMHI's service rules require. *(high)*

## Open questions

Closed by owner decision, 2026-12-23: the licence of the Uppsala zip (treated as CC BY 4.0) and Uppsala pressure from 1722 (assumed not to exist; Uppsala pressure is available from 1961 only).

1. **Daily precipitation before 1836.** Only paper journals and monthly analyses exist [15]. Digitising them would be a project in its own right; out of scope.

## Source appendix

| n | Supports | Publisher | Pub date | Accessed | Confidence |
|---|---|---|---|---|---|
| [1] | Uppsala page, download, version, quality | [SMHI, Uppsalas temperaturserie](https://www.smhi.se/data/temperatur-och-vind/temperatur/uppsalas-temperaturserie) | 2026-11-17 | 2026-12-23 | high |
| [2] | Uppsala columns, citation request, no pressure | [SMHI / H. Bergström, file description in ZIP](https://www.smhi.se/download/18.78f4b4b41a0f1235dbe61df/1794929147282/uppsala_tm_1722_2025.zip) | 2026-01-09 | 2026-12-23 | high |
| [3] | Uppsala site history, gap filling | [Uppsala University, The long climate record of Uppsala](https://celsius.met.uu.se/default.aspx?pageid=31) | undated | 2026-12-23 | medium |
| [4] | SMHI points Stockholm to the Bolin Centre | [SMHI, Stockholms temperaturserie](https://www.smhi.se/data/temperatur-och-vind/temperatur/stockholms-temperaturserie) | 2026-11-11 | 2026-12-23 | high |
| [5] | Stockholm daily temperature: variants, format, licence, citation | [Bolin Centre, Daily mean air temperatures since 1756](https://bolin.su.se/data/stockholm-historical-temps-daily) | 2020-01-29 | 2026-12-23 | high |
| [6] | Stockholm sub-daily sea-level pressure 1756–2012 | [Bolin Centre, Sub-daily sea level pressure since 1756](https://bolin.su.se/data/stockholm-historical-slp-daily) | 2019 | 2026-12-23 | high |
| [7] | Bolin collection contents (no precipitation), ODC-By | [Bolin Centre, Stockholm Historical Weather Observations](https://bolin.su.se/data/stockholm) | 2021-02-11 | 2026-12-23 | high |
| [8] | CC BY 4.0 SE, exact terms text, service rules | [SMHI, Villkor för användning](https://www.smhi.se/data/om-smhis-data/villkor-for-anvandning) | 2026-06-15 | 2026-12-23 | high |
| [9] | FAQ repeats terms; credit SMHI as the source | [SMHI, Frågor och svar om SMHIs data](https://www.smhi.se/data/om-smhis-data/fragor-och-svar) | live | 2026-12-23 | high |
| [10] | Data policy 3.2 | [SMHI, SMHIs datapolicy](https://www.smhi.se/data/om-smhis-data/smhis-datapolicy) | 2025-02-13 | 2026-12-23 | high |
| [11] | Licence PDF, CC BY 4.0 International section 3 | [SMHI, Licensvillkor CreativeCommons-Erkännande 4.0 (pdf)](https://www.smhi.se/download/18.55d446f91937861d43dbc5/1734468036450/CreativeCommons-Erk%C3%A4nnande-4.0.pdf) | 2024-12 | 2026-12-23 | high |
| [12] | "Källa: SMHI"; data users sent to the open-data terms | [SMHI, Upphovsrätt på SMHIs webbplats](https://www.smhi.se/om-smhi/om-webbplatsen/upphovsratt-pa-smhis-webbplats) | 2025-04-25 | 2026-12-23 | high |
| [13] | 97520 Uppsala daily precipitation 1836–, measured coverage | [SMHI open data, parameter 5 station 97520](https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/5/station/97520/period/corrected-archive/data.csv) | live | 2026-12-23 | high |
| [14] | 98210 / 98230 Stockholm daily precipitation, measured coverage | [SMHI open data, parameter 5 station 98210](https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/5/station/98210/period/corrected-archive/data.csv) | live | 2026-12-23 | high |
| [15] | Stockholm 1785– and Uppsala 1739– monthly analysis; early undercatch | [SMHI, RMK 27 (B. Eriksson), 200-åriga nederbördsserier](https://www.smhi.se/download/18.18f5a56618fc9f08e832ac7f/1717802139432/RMK_27%20Statistisk%20analys%20av%20nederb%C3%B6rdsdata.%20Del%20III.%20200-%C3%A5riga%20nederb%C3%B6rdsserier..pdf) | 1980-08 | 2026-12-23 | high |
| [16] | ODC-By terms | [Open Knowledge Foundation, ODC-By summary](https://opendatacommons.org/licenses/by/summary/) | live | 2026-12-23 | high |
| [17] | SMHI temperature (p2) and pressure (p9) station spans, Uppsala/Stockholm | [SMHI open data, metobs API parameter list](https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/9.json) | live | 2026-12-23 | high |

## Staleness map

Windows: version 12 months, coverage 12 months, licence 6 months (the data files are reissued once a year).

| Claim | Class | Dated | Re-check by |
|---|---|---|---|
| [8] SMHI open data = CC BY 4.0 SE | licence | page 2026-06-15 (read live 2026-12-23) | 2027-06-23 (page date already past its window; re-read 6 months after access) |
| [5] Bolin ODC-By | licence | page 2020-01-29 (read live 2026-12-23) | 2027-06-23 (same) |
| [1] Uppsala ZIP URL and 1722–2025 coverage | version | 2026-11-17 | 2027-11-17 (expect a 1722–2026 reissue around January 2027) |
| [5] Bolin daily CSV live | coverage | 2026-12-23 | 2027-12-23 |
| [13] 97520 precipitation 1836– | coverage | 2026-12-23 | 2027-12-23 |
| [14] 98210 ends 2024-03 | coverage | 2026-12-23 | 2027-12-23 |

Earliest re-check: both licence texts, by **2027-06-23**. Watch for the new Uppsala ZIP (1722–2026) from January 2027, whose download URL will change.
