# ISOF Folke: round 2 digest (yield, scans, API, archives)

Accessed 2026-12-24. Used about 25 API calls, one at a time. Working files are in the scratchpad (`.../scratchpad/isof/`): `terms/*.json` (every hit for each term), `sample15.txt`, `docs/*.json`, `img/*.jpg`.

## Sources

| # | Source | URL opened | What it gave |
|---|---|---|---|
| S1 | Folke ES API, documents | https://ull.isof.se/folkeservice/api/es/documents/?search=v%C3%A4derleksm%C3%A4rken&transcriptionstatus=published&size=50 | 50 of 137 published records, full text, licence field |
| S2 | Folke ES API, documents, all statuses, `response_profile=list`, size=3000 | `.../documents/?search=<term>&size=3000&response_profile=list` for väderleksmärken, väderleksmärke, väderlek, väder, väderspådom, väderspådomar, väderstecken, väderlekstecken, märkesdag, märkesdagar | Full id lists, so the union and the archive breakdown could be computed |
| S3 | Folke ES API, single documents | https://ull.isof.se/folkeservice/api/es/document/55883/ ; .../54872/ ; .../vff01707_196851_29/ ; .../51104/ ; .../1127/ ; .../29651_9066/ ; .../ifgh03823_202168_27/ | Full records: archive, media paths, licence |
| S4 | GitHub ISOF-ITD/sagendatabas_es_api, README + views.py + urls.py + opendata/v1 | https://raw.githubusercontent.com/ISOF-ITD/sagendatabas_es_api/master/README.md (+ views.py, urls.py, opendata/v1/urls.py) | API parameters, paging, phrase search. This is the real ES API repo; sagenkarta_rest_api is the Django "folkeservice" backend |
| S5 | GitHub ISOF-ITD/sagenkarta_rest_api, templates/robots.txt | https://raw.githubusercontent.com/ISOF-ITD/sagenkarta_rest_api/master/templates/robots.txt | `Disallow: /api/` / `Allow: /api/es/documents/` |
| S6 | Folke GUI JS bundle (app.js, saved in round 1 scratch) | https://sok.folke.isof.se/ | Media base URLs, the "Skriv av" transcription UI strings, routes `/records/<id>`, `/transcribe` |
| S7 | Scan image, IFGH blankett | https://www4.isof.se/Folkminnen/Svenska_sagor_filer/uppteckningar/ifgh_03800-03899/ifgh03823_0027.jpg | HTTP 200, 374 KB JPEG, **handwritten** |
| S8 | Scan image, ULMA questionnaire answer | https://www4.isof.se/Folkminnen/Svenska_sagor_filer/uppteckningar/ulma_29600-29699/29651_0001.jpg | HTTP 200, **handwritten** (ballpoint, 1973) |
| S9 | Accession PDF | https://sok.folke.isof.se/arkivfiler/publik/Goteborg/skriftligt/ifgh/ifgh_03700-03799/ifgh03716.pdf | HTTP 200 (HEAD), 38 MB, whole-volume PDF |
| S10 | Record page and transcribe page | https://sok.folke.isof.se/records/ifgh03823_202168_27 ; https://sok.folke.isof.se/transcribe | Both HTTP 200 (single-page app) |

## Yield sample

Method: I drew 15 records at random (seed 7) from the 48 published IFGH `uppteckningsblankett` records among the first 50 published väderleksmärken hits. I added 5 hand-picked published records from the `väder` hits that are not IFGH blanketter. I read every text and counted one saying for each sign→outcome statement or rhyme. Paired statements ("if X fine, if not-X rain") count as one. Background remarks, such as "Det slår inte fel", are not counted.

| record id | archive | year | place | published? | sayings counted |
|---|---|---|---|---|---|
| ifgh02579_200340_46 | IFGH (Göteborg) | 1931 | Grava sn, Värmland | yes | 1 |
| ifgh02802_199843_33 | IFGH | 1932 | Stråvalla sn, Halland | yes | 5 |
| ifgh03000_200125_3 | IFGH | 1932 | Ödsmåls sn, Bohuslän | yes | 3 |
| ifgh03552_201677_1 | IFGH | 1935 | Hasslövs sn, Halland | yes | 6 |
| ifgh03823_202168_28 | IFGH | 1936 | Dalby sn, Värmland | yes | 2 |
| ifgh03823_202168_29 | IFGH | 1936 | Dalby sn, Värmland | yes | 3 |
| ifgh03019_200456_5 | IFGH | 1932 | Åmåls sn, Dalsland | yes | 1 |
| ifgh03499_201528_22 | IFGH | 1934 | Sunnemo sn, Värmland | yes | 3 |
| ifgh02992_200111_1 | IFGH | 1932 | Göteborgs stad | yes | 3 |
| ifgh02464_199426_26 | IFGH | 1931 | Stora Kils sn, Värmland | yes | 7 |
| ifgh03391_201373_29 | IFGH | 1927 | Sunnemo sn, Värmland | yes | 1 |
| ifgh02640_199583_3 | IFGH | 1932 | Gillberga sn, Värmland | yes | 1 |
| ifgh02578_200339_24 | IFGH | 1932 | Nors sn, Värmland | yes | 2 |
| ifgh03823_202168_27 | IFGH | 1936 | Dalby sn, Värmland | yes | 6 |
| ifgh03467_201474_28 | IFGH | 1934 | Bokenäs sn, Bohuslän | yes | 2 |
| 1127 (page 44 of ifgh03826) | DAG Göteborg | 1936 | Dalby sn, Värmland | yes | 3 |
| 54872 | DAG Göteborg | 1934 | Kinna sn, Västergötland | yes | 3 |
| vff01707_196851_29 | VFF (AFG Göteborg) | 1928 | Längelanda sn, Bohuslän | yes | 5 |
| 51104 | DFU Uppsala, printed excerpt (af Klintberg, *Norrlandsk folktradition*) | 1942 | Sorsele sn, Lappland | yes | 2 |
| 55883 | printed excerpt (Åström, *Folktro och folkliv*) | 1941 | Kisa sn, Östergötland | yes | 4 |

**Result:** 63 sayings in 20 records. Mean 3.15, range 1–7, SD about 1.8. The IFGH-only mean is 3.07 (46 sayings in 15 records). A published record is usually one page (one blankett), not a whole questionnaire answer, which is why the counts are small.

**Union of published records (ids fetched, not summed counts):**
- Core terms (all terms above except bare `väder`): **2,175 records in all statuses, 306 published.** Of the 306, 263 have real text. The rest are 23 Matkartan quotes, 11 audio-interview summaries and 9 empty records. Deduplicating on normalised, de-hyphenated text leaves **257 distinct text records** (about 268,000 characters).
- Adding bare `väder` gives 3,428 records in all statuses, 706 published, and 601 distinct text records. But only 112 of the 350 text records that `väder` adds have a weather-like title ("Väderm��rken", "Naturfenomen", "Himlakroppar", "Hösthalvåret" and similar). The rest are mostly sägner (Gastar, Sjörå…) and songs.
- `väderstecken` and `väderlekstecken` return 0 hits. `väderspådom` and `väderspådomar` return 2 hits each, none published. `väderleksmärke` and `väderleksmärken` return almost the same set, so the search is stemmed.
- Duplicates: old numeric-id records (the sägendatabas import, e.g. `877`, `1127`) sometimes repeat IFGH blankett texts. Text dedup found only about 2% duplicates, but that is a lower bound.

**Extrapolation:**
- Core: 257 × 3.15 ≈ **810 sayings now available as clean text.** A rough interval of ±1 standard error (mean 2.35–3.95) gives **about 600–1,000**.
- `väder`-only weather-titled records: 112 × about 3 ≈ **340 more**. This is lower confidence because those titles were not sampled.
- **Total clean text now: about 800–1,150 sayings**, nearly all from Göteborg-area archives (IFGH/VFF/DAG) collected 1927–1941.

**Scan-only volume (core terms):**
- 138 page-level blanketter not yet transcribed (88 readytotranscribe, 50 untranscribed). At about 3 each that is **about 400 sayings**.
- 1,739 whole-accession rows hold 27,292 pages, of which 21 are transcribed. Only part of each volume is about weather, and I did not estimate how much.
- 167 ULMA answers to questionnaire Frgl 4 "Himlavalvet och väderleken" (see below). These are large, multi-page answers.

## Samples

All are verbatim. Line breaks inside the records are removed; the original hyphenation is kept where it is part of the text.

1. "Om det regnar sjusovardagen, så kommer det att regna i sju veckor. (27/7)". ifgh03391_201373_29, Sunnemo sn, Värmland, 1927. https://sok.folke.isof.se/records/ifgh03391_201373_29 · API https://ull.isof.se/folkeservice/api/es/document/ifgh03391_201373_29/
2. "Om Anders el. Andreas slaskade, så skulle julen slaska." ifgh02578_200339_25, Nors sn, Värmland, 1932, licence CC BY 2.5 SE. https://sok.folke.isof.se/records/ifgh02578_200339_25
3. "Om det är vackert väder på Bartolomeus, så får en en vacker höst." Record 1127 (IFGH 3826 p. 44), Dalby sn, Värmland, 1936. https://ull.isof.se/folkeservice/api/es/document/1127/
4. "Regnar det på Tekla, så blir det en regnperiod." vff01707_196851_29, Längelanda sn, Bohuslän, 1928, CC BY 2.5 SE. https://ull.isof.se/folkeservice/api/es/document/vff01707_196851_29/
5. "Om stubben bär hatt Andersmässenatt, då skulle vintern vara till vårfrudagen." Record 54872, Kinna sn, Västergötland, 1934. https://ull.isof.se/folkeservice/api/es/document/54872/
6. Extra: "5. Regn på Bönasöndag bådar ett gott "gröaår"." ifgh02802_199843_33, Stråvalla sn, Halland, 1932. https://sok.folke.isof.se/records/ifgh02802_199843_33

## Claims

| claim | source URL | publisher | pub_date | accessed | confidence | class |
|---|---|---|---|---|---|---|
| The union of core weather terms gives 2,175 records, 306 published, 257 distinct text records | S2 URLs (computed from fetched ids) | ISOF | live index `isof-publik_20260209` | 2026-12-24 | high | measured |
| Published weather records average 3.15 sayings each (range 1–7, n=20) | S1, S3 | ISOF | n/a | 2026-12-24 | medium (small sample, one counter) | measured |
| About 800–1,150 weather sayings are available as clean text in Folke now | derived from S1–S3 | — | — | 2026-12-24 | medium-low | estimate |
| IFGH blankett scans and ULMA answers are handwritten | S7, S8 | ISOF | 1936; 1973 | 2026-12-24 | high for the 2 images seen, assumed for the rest | observed |
| Page images are public JPEGs at `https://www4.isof.se/Folkminnen/Svenska_sagor_filer/` + `media.source`; whole-accession PDFs are at `https://sok.folke.isof.se/arkivfiler/publik/` + pdf `source`; no IIIF was found in the GUI bundle | S6, S7, S9 | ISOF | n/a | 2026-12-24 | high | observed |
| The `ull.isof.se/media/` base gives 404 for page images; it is used only for person images | S6 + test | ISOF | n/a | 2026-12-24 | high | observed |
| Crowd transcription exists: "Skriv av", "Hjälp oss att skriva av berättelser!", route `/transcribe`, and records with status `readytotranscribe` | S6, S10 | ISOF | n/a | 2026-12-24 | high | observed |
| The documents endpoint takes `size` and `from` (default size 100); a call with size=3000 returned all 1,684 hits; index max window not tested beyond that (ES default 10,000) | S4 views.py lines ~4564–4565; S2 | ISOF-ITD | repo pushed 2026-10-23 | 2026-12-24 | high | observed |
| No rate limiting or throttling in the ES API code; robots.txt allows `/api/es/documents/` and disallows the rest of `/api/` | S4, S5 | ISOF-ITD | — | 2026-12-24 | medium (server-side limits unknown) | observed |
| Phrase search IS supported per the README (`search="svart hund"`, or `phrase=`), which corrects round 1; I did not test it | S4 README | ISOF-ITD | — | 2026-12-24 | medium | documented, untested |
| Licence field: of 50 published väderleksmärken records, 15 are `https://creativecommons.org/licenses/by/2.5/se/` and 35 are empty; `response_profile=list` drops the field; records carry metadata `mediafiles_are_public` | S1, S2 | ISOF | — | 2026-12-24 | high | measured |
| Weather records by archive (core union, all statuses): IFGH about 1,335 (1,057 accession rows + 278 page records), VFF about 365, ULMA 249, DAL 39, FFÖN 25, LIU 14, IODB 9, DAUM 5, SLS 2, plus about 93 numeric-id (old sägendatabas) records; published records are almost all IFGH/VFF/numeric-id | S2 | ISOF | — | 2026-12-24 | high | measured |
| ULMA (Uppsala) questionnaire answers on weather are in Folke: 167 ULMA records whose contents read "Frgl. Himlavalvet och väderleken" (frågelista T4/Frgl 4), from 1927 to the 1960s; 162 readytotranscribe, 2 published; each carries the questionnaire PDF `fragelistor/frgl/Frgl_4_Himlavalvet_och_vaderleken.pdf` | S2, S3 (29651_9066) | ISOF | — | 2026-12-24 | high | measured |
| Geography of the core union is skewed west: Västergötland 478, Värmland 412, Bohuslän 345, Halland 304, Dalsland 197; Uppland only 8 | S2 | ISOF | — | 2026-12-24 | high | measured |

## Leads

- **Harvest now:** one call per term, `documents/?search=<term>&transcriptionstatus=published&size=1000` (full profile, includes text and licence), then text dedup. Fetching takes minutes; the real work is splitting texts into sayings (about 270k characters for core, about 1.2M with `väder`).
- **Better recall:** search topical titles instead of words: Naturen (taxonomy `trad7`), "Himlakroppar", "Väderm��rken", "Hösthalvåret", "Vårhalvåret", "Tydor". Also test `category=` and `title_topics=` (S4) for weather or year-cycle categories. The `categories/` endpoint was not checked this round.
- **ULMA Frgl 4 "Himlavalvet och väderleken":** 167 handwritten answers, often several pages each, and probably rich in sayings (the sample page mixes dialect words with "Då ha blitt en gål ikring sola (då va imot regn…)"). A strong OCR candidate. Image paths follow `uppteckningar/ulma_<range>/<acc>_<page>.jpg`; the questionnaire PDF is also served.
- **OCR-tool candidates:** the 138 unpublished IFGH/VFF blanketter (one handwritten page each, so cheap to batch), then the ULMA Frgl 4 answers. Page lists come straight from each record's `media[].source`.
- **Crowd route:** the owner could transcribe via https://sok.folke.isof.se/transcribe or the "Skriv av" button on a `readytotranscribe` record. Whether that needs a login or email was not verified.
- Old numeric-id records include printed excerpts (af Klintberg, *Norrlandsk folktradition*; Åström, *Folktro och folkliv*). These are leads to printed books.
- SLS records (24 published, from `väder`) are Finland-Swedish sägner, mostly not sayings.

## Looked for, not found

- An archive aggregation endpoint: none in urls.py, so I aggregated client-side from id and `archive_id_display_search`.
- Documented rate limits, an API key requirement, a bulk dump, or terms of use in the repos: none found. The `opendata/v1/documents` route exists in code (S4), but its live URL was not tested.
- IIIF manifests or an image API: none in the GUI bundle.
- Hits for `väderstecken` and `väderlekstecken`: 0. `väderspådom(ar)`: 2, none published.
- A typed IFGH blankett: none in the two scans viewed. Whether some are typed is unknown.
- A per-record licence on the ULMA record 29651_9066: the field is empty/None.
