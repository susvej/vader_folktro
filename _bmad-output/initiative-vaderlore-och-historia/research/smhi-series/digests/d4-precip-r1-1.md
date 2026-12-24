# Digest D4 — long daily precipitation, Stockholm/Uppsala (round 1, lead, inline)
Accessed 2026-12-23. SMHI metobs API parameter 5 ("Nederbördsmängd, summa 1 dygn, 1 gång/dygn, kl 06", mm); corrected-archive CSVs downloaded for 97520, 98210, 98230; RMK 27 (Eriksson, SMHI, Aug 1980).

| claim | source | publisher | pub_date | confidence | class |
|---|---|---|---|---|---|
| Station 97520 Uppsala: daily precipitation from 1836-01-01, active; this is the oldest start date of any station nationally in parameter 5 | metobs parameter/5.json | SMHI | live | high | coverage |
| Measured: 1836-01-01 → 2026-08-31 (corrected archive; the latest 3 months are in other periods), 69,640 rows = every day, 190 complete years, 27 July present all 191 years; quality G 63,421 / Y 6,219, with Y only in the 1960s (3,278), 1970s (2,380) and 1980s (561) | local analysis of data.csv | SMHI | live | high | coverage |
| 97520 has two positions: 1836-01-01..1997-12-18 (13 m a.s.l., 59.8585/17.6219) and 1997-12-01.. (23.5 m, 59.8471/17.6320). Day = 06–06 UTC, "Representativt dygn" given. Gauge 2.0 m above ground | CSV header | SMHI | live | high | format |
| Station 98210 Stockholm-Observatoriekullen: daily precipitation 1859-01-01 → 2024-03-31, inactive; 59,991 rows, 365 missing (all of 1863); quality G 47,718 / Y 12,273 | metobs + local analysis | SMHI | live | high | coverage |
| Station 98230 Stockholm-Observatoriekullen A: precipitation is very sparse (1,371 days since 1996), so it does NOT continue the 98210 precipitation record | local analysis | SMHI | live | high | coverage |
| The data are SMHI quality-controlled ("Kvalitetskontrollerade historiska data") but not homogenised: SMHI corrects errors and fills gaps by expert judgement; no homogenised daily series was found | CSV footer | SMHI | live | medium | version |
| RMK 27 abstract: "A rather complete series from 1785 is available" (Stockholm); Uppsala precipitation "started as early as 1739 by Anders Celsius … a lot of interruptions so the values before 1780 are not used"; early values "much too low"; correction factors applied; the study treats monthly and annual values | RMK 27 PDF (68 pp) | SMHI | 1980-08 | high | coverage |
| RMK 27: Uppsala bulletins gave daily precipitation (08–08) in hundredths of mm from 1868, in tenths from 1925; the gauge never had a wind shield | RMK 27 PDF | SMHI | 1980-08 | high | quality |
| No digitised, downloadable DAILY precipitation series before 1836 was found for Stockholm (1785–) or Uppsala (1739–); Bolin Centre has none | searches + Bolin collection | — | — | medium (absence of evidence) | coverage |
