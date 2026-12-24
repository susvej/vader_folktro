# Digest: D4 hemma stations and record length (round 1, inline)

Accessed 2026-12-23. Evidence: the metobs station lists (../samples/stations/), station metadata (../samples/station-meta/), coverage computed from the corrected-archive CSVs (../samples/archive-coverage.txt; script ../coverage.py), and SMHI pages (../imports/).

## Claims

| claim | source | publisher | pub_date | accessed | confidence | class |
|---|---|---|---|---|---|---|
| Stockholm-Observatoriekullen (98210, manual): daily mean temperature 1859-01-01 to 2024-03-31, no thin years before 2024; same coordinates as 98230 | station-meta/p2-98210-st.json; archive-coverage.txt | SMHI | live | 2026-12-23 | high | stations |
| Stockholm-Observatoriekullen A (98230, automatic): active, 1996-10-01 to now, one position (59.3417, 18.0549, 43 m), so it overlaps 98210 by about 27 years | station-meta/p2-98230-st.json; archive-coverage.txt | SMHI | live | 2026-12-23 | high | stations |
| The Stockholm long series has been observed at the observatory on Sveavägen throughout | imports/centennial-stations.txt | SMHI | n.d. (page) | 2026-12-23 | high | stations |
| The homogenised Stockholm series (Moberg et al.) is hosted and updated daily by the Bolin Centre, not by SMHI; SMHI's page links to it | imports/stockholms-temperaturserie.txt | SMHI | 2026-11-11 | 2026-12-23 | high | stations |
| Uppsala Aut (97510): active; 1985-06-01 to 1997-12-31 at 59.8585, 17.6219 (the old Uppsala site, the same coordinates as 97520), then from 1998-01-01 at 59.8471, 17.6320 | station-meta/p2-97510-st.json | SMHI | live | 2026-12-23 | high | stations |
| The Uppsala series moved in January 1998 from Observatorieparken to Geocentrum in Kåbo, about 1 km south; the station is run by Uppsala University and its data are also collected by SMHI | imports/centennial-stations.txt; imports/uppsalas-temperaturserie.txt | SMHI | 2026-11-17 | 2026-12-23 | high (that 97510 = the Geocentrum site is inferred from the 1998 move date + coordinates) | stations |
| SMHI's Uppsala daily series download now covers 1722–2025 (observed + homogenised); since 2010 the Uppsala annual mean has been about 0.6 °C above what it would be without the urban heat island | imports/uppsalas-temperaturserie.txt | SMHI | 2026-11-17 | 2026-12-23 | high | stations |
| Uppsala (97520, manual) daily mean temperature 1840–1985-06; daily precipitation 1836 to now, no thin years (the latest-months value lags about 2 days) | stations/parameter-2.json, parameter-5.json; archive-coverage.txt; live latest-months | SMHI | live | 2026-12-23 | high | stations |
| Västerås (96350): active, but daily temperature and precipitation are missing 1972–1998 and thin in 1951–1960 and 2001–2003; the station moved in 1998, 2000 and 2003 | station-meta/p2-96350-st.json; archive-coverage.txt | SMHI | live | 2026-12-23 | high | stations |
| Södertälje (97120): active; temperature 1921 to now (thin only in 1921, 1942, 2015), precipitation 1945 to now; it moved in 1995 and in 2015 (to 59.2141, 17.6291) | station-meta/p2-97120-st.json; archive-coverage.txt | SMHI | live | 2026-12-23 | high | stations |
| Norrtälje: no long active temperature station in town. Norrtälje 2 (98460) ran 1961–1984; the nearest active station is Svanberga A (98490, 9 km, 1995 to now, 2019 thin). Long precipitation: Norrveda (98500, 16 km, 1945 to now, 1997–98 thin) | stations lists; archive-coverage.txt | SMHI | live | 2026-12-23 | high | stations |
| Hourly cloud cover (parameter 16): Uppsala Flygplats 97530 1944 to now (active); Stockholm-Observatoriekullen 98210 1961–2019 (closed); Bromma 1939–2011 (closed); Svanberga A from 1996; Eskilstuna A from 1998. No other hemma town has an active long cloud record | stations/parameter-16.json | SMHI | live | 2026-12-23 | high | stations |
| The corrected archive runs to 2026-08-31 (about 4 months behind); latest-months covers the last ~4 months (from 2026-08-15 in the sample), so the two periods join without a gap | archive-coverage.txt; metobs-98230-p2-latest-months.csv | SMHI | live | 2026-12-23 | high | api |
| The corrected archive is CSV only: asking for data.json returns HTTP 406 Not Acceptable (HTML) | live probe | SMHI | live | 2026-12-23 | high | failure |

## Leads
- How the Bolin Centre and Uppsala University extend their homogenised series past the last SMHI file: belongs to the sibling run research/smhi-series (FR-DAT-03).

## Looked for, not found
- A long, active station in Norrtälje town: none.
- A continuous Västerås record: none (gap 1972–1998).
