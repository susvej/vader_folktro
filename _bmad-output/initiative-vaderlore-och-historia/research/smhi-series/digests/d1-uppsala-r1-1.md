# Digest D1 — Uppsala series (round 1, lead, inline)
Accessed 2026-12-23. Sources: SMHI page "Uppsalas temperaturserie" (updated 2026-11-17); the downloaded zip uppsala_tm_1722_2025.zip (file dated 2026-01-09); celsius.met.uu.se pageid=31; SMHI open-data API (metobs) parameters 2 and 9.

| claim | source | publisher | pub_date | confidence | class |
|---|---|---|---|---|---|
| Download: https://www.smhi.se/download/18.78f4b4b41a0f1235dbe61df/1794929147282/uppsala_tm_1722_2025.zip (595.7 kB), daily values 1722–2025 as a text file plus a file description | SMHI page | SMHI | 2026-11 | high (downloaded, HTTP 200, 609,985 bytes) | version |
| Page text: "De observerade värdena samt en homogeniserad och justerad dataserie kan laddas hem för egna studier." "Värdena har bearbetats och ställts till SMHIs förfogande av Hans Bergström, Uppsala Universitet." | SMHI page | SMHI | 2026-11 | high | version |
| The zip holds uppsala_tm_1722_2025.dat (2,886,598 bytes) and uppsala_tm_1722-2025.txt (description) | zip listing | SMHI / H. Bergström | 2026-01 | high (verified locally) | format |
| Columns: year, month, day; (4) observed daily mean °C; (5) daily mean corrected for urban effect; (6) data id 1=Uppsala, 2=Risinge, 3=Betna, 4=Linköping, 5=Stockholm, 6=Interpolated | file description | H. Bergström | 2026-01 | high | format |
| The file has NO air pressure column. Temperature only, although Bergström & Moberg (2002) also reconstructed pressure | file description + data inspection | — | 2026-01 | high (verified locally) | coverage |
| Coverage measured: 1722-01-12 → 2025-12-31, 111,023 rows = every calendar day, no blanks; fixed-width whitespace columns, CRLF line ends | local analysis | — | — | high | coverage |
| Non-Uppsala source days: Risinge 2,325 (1732–40), Betna 90 (1741–45), Linköping 470 (1750–51), Stockholm 2,122 (1756–1835), interpolated 152 (1722–55); Uppsala own 105,864 | local analysis | — | — | high | coverage |
| Required citation in file: "Users of the file 'uppsala_tm_1722_2025.dat' are asked to refer to: Bergström, H., Moberg, A.: Daily air temperature and pressure series for Uppsala (1722-1998), Climate Change, 53:213-252." | file description | H. Bergström | 2026-01 | high | attribution |
| Urban correction updated after 2000 (larger urban heat island); page: since 2010 the annual mean is almost 0.6 °C higher than it would be without the heat island | SMHI page + file description | SMHI | 2026-11 | high | version |
| Values before c. 1860 less reliable, especially the 1700s; gaps before 1773 filled from Risinge, Linköping, Bettna, Stockholm | SMHI page; celsius.met.uu.se | SMHI; Uppsala Univ. | 2026-11; undated | high (two publishers agree) | quality |
| Measurement site moves: Sept 1853, Oct 1865, June 1952, Aug 1959, Jan 1998 (to Geocentrum) | celsius.met.uu.se | Uppsala Univ. | undated | medium | quality |
| SMHI open data (metobs) daily mean temperature: 97520 Uppsala 1840-01-01..1985-06-30; 97510 Uppsala Aut 1985-06-01..present. Sea-level pressure (hourly): 97520 from 1961; 97510 from 1985 | SMHI metobs API | SMHI | live | high | coverage |

Leads / not found: no downloadable daily Uppsala pressure series 1722– was found (not on SMHI, not on the UU page); SMHI open data has Uppsala pressure only from 1961.
