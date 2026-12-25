# Digest: Nordiska museet: questionnaire answers (frågelistor) as a source of weather sayings

Researcher round r1-1, accessed 2026-12-24. Area: Nordiska museet and its archives.

**Main finding.** The museum's questionnaire answers from 1926–1988 are already machine-readable text. They are in Språkbanken's Korp corpus `FRAGELISTOR`: 57.6 M tokens, CC BY 4.0, free JSON API. Each hit carries the questionnaire id, year, page number and document id. The best single list is **NM 72 "Kalendern och dess märkesdagar" (1943)**: 147 answers, 266,843 tokens, and dense in weather sayings. The text comes from transcripts typed in the 1980s that were later OCR-scanned. Quality is good but has OCR noise.

## Sources

| title | institution/author | years covered | size estimate | access route | text quality | URL opened | terms |
|---|---|---|---|---|---|---|---|
| Etnologiska frågelistor (Korp corpus `FRAGELISTOR`) | Språkbanken Text (Univ. of Gothenburg), from Nordiska museet answers | 1926–1988 | 57,606,576 tokens, 4,320,485 sentences in the whole corpus. Weather words (`regn/regnar/regnväder/oväder/väder/vädret`, case-insensitive) hit **3,705 times across 196 questionnaires** (Korp count API, grouped by questionnaire). That is a lower bound for weather content. My unverified guess: a few thousand distinct sayings across the corpus, many repeated. | **API + online text**: Korp web UI and the Korp v8 JSON API (`ws.spraakbanken.gu.se/ws/korp/v8/query` and `/count`). No raw-text download; only a word-frequency CSV. | 1980s typed transcripts, OCR-scanned. Readable, with OCR noise (e.g. "nfrumäss", "denAiden", stray "010"). The site itself says the transcripts "bör alltid kontrolleras mot originaldokumentet". | https://sprakbanken.se/en/node/3052 ; https://researchdata.se/en/catalogue/dataset/doi-10-23695-4wtf-ap88 ; API: https://ws.spraakbanken.gu.se/ws/korp/v8/corpus_info?corpus=FRAGELISTOR | CC BY 4.0 (DOI 10.23695/4WTF-AP88) |
| NM 72 "Kalendern och dess märkesdagar" (subset of the above) | Nordiska museet questionnaire, answers from across Sweden | sent 1943 (answers describe 19th–20th-c. practice) | **147 answers** (`topic_amount_answers`). 266,843 tokens in 3 Korp documents. 263 weather-word hits. 51 hits corpus-wide for the single pattern "blir det + regn/storm/kallt/vackert…", 15 of them in NM 72. My estimate: several hundred to ~1,000+ sayings (unverified; extrapolated from the density in sampled pages 51–115). | Same API. Filter `[_.topic_topic_id="Nm_072"]`. Scans of the originals are on Nordiska museet's Digitalt arkiv. | Transcript + OCR (see above) | (as above; Korp query run this session) | CC BY 4.0 |
| Other agricultural lists rich in weather signs | Nordiska museet | NM 8 Jordbruk 1928 (120 answers); NM 21 Åkerns beredning 1930 (564); NM 27 Sådd och sättning 1930 (313); NM 28 Skörd 1930 (422); NM 41 Sädens torkning och inbärgning 1931 (292); NM 68 Ärtodling 1937 (161); NM 70 Fiske 1938 (348); NM 164 Torkning av säd på åkern 1956 (94); NM 212 Vi och naturen 1986 (266); ULMA 25 Slåtter 1929; ULMA M 150 Arbetsåret 1940 | Weather-word hits per list: NM 212 281; NM 27 198; NM 28 188; NM 41 162; NM 21 98; NM 8 93; ULMA 25 70; NM 164 56; ULMA M150 42; NM 70 39; NM 68 39. (Sp 4 "Målare" 1929 has 869 hits, probably paint/weathering vocabulary rather than sayings; not checked.) | Same API | Transcript + OCR | (Korp count, this session) | CC BY 4.0 |
| Nordiska museet Digitalt arkiv: Frågelistsvar NM-serien (and SP-serien, Ulma/LUF, "Frågor till frågelistorna") | Nordiska museet (platform: KulturIT "Pagina") | 1920s onward | Over **460 questionnaires, over 50,000 answers** in total. The NM-serien collection shows **248,153 pages**. The whole digital archive holds about 565,000 documents, only partly online. | **Online scans + OCR/transcripts**, full-text search in the browser. Lists older than 50 years are published. Some sensitive lists are kept on site only (Djurgården). Since autumn 2025 the lists also include scans of originals not previously published as transcripts. The site needs a session cookie (plain fetch redirects); my scripted search query returned no parseable hits, so use a browser. | Mixed: transcripts with OCR, and scans of handwritten originals (2025 addition) | https://www.nordiskamuseet.se/digitalt-arkiv/ ; https://dokument.nordiskamuseet.se/fragelistornm | The licence section did not render in the fetched HTML, so terms are unknown. The Språkbanken copy is CC BY 4.0. |

## Samples

All samples come from the Korp KWIC API (corpus FRAGELISTOR) and are quoted verbatim, including the tokenizer spacing around punctuation and the OCR errors. Ids: `topic_topic_id` / `text_document_id` / `page_n`.

**NM 72 Kalendern och dess märkesdagar (1943)**
1. "När det regnar på sjusovaredagen 010 blir det regn i sju veckor efteråt ." (Nm_072 / doc 1-2 / p. 51)
2. "Om solen hägrar : neråt blir det regn , oppåt dålig väder ." (Nm_072 / 1-2 / p. 65)
3. "Om Noaks ark= ( en långsträckt molnbildning , ) ställer sig ändlångs med strömmarna , blir det regn , ställer " arken " sig därimot tvärsöfver strömmarna , då blir det vackert väder ." (Nm_072 / 1-1 / p. 102)
4. "Spärrar kattorna ut klorna och reser sig opp på bakbenen Och rifver .på en vägg en dörrpost , eller ett träd , blir det storm ." (Nm_072 / 1-1 / p. 103)
5. "Om det fryser natten före nfrumäss då fryser det i 40 nätter och fryser det natten mot 1 maj blir det kallt i 10 nätter till ." (Nm_072 / 1-1 / p. 115). "nfrumäss" is presumably OCR for "Vårfrumäss".

**NM 8 Jordbruk (1928)**
1. "Regnar det 7 sovare , blir det regn i 7 veckor ." (Nm_008 / 2-1 / p. 94)
2. "Så många dagar det är dimma i Advent , så många dagar blir det regn före midsommar." (Nm_008 / 3-2 / p. 159)
3. "om göken gal från trädkronan , blir det vackert väder , och om han gal från gärdesgården blir det regn innan kvällen" (Nm_008 / 4-1 / p. 22)

**Other lists**
1. "Detta lyder " österskyar , västerskyar , då blir det regn " ( tbsterr£a , västerlya , du blir de råjn ) ." (Nm_047 Spånaskar 1933 / 1-1 / p. 176). It includes a dialect form.
2. "då hästflugorna som sitter stilla i grupp omkring " assulet " under svansen på hästen , går ut och springer på hästens länd och rygg , då blir det regn innan kvällen" (Nm_067 Sägner om svenska kungar 1937 / 2-1 / p. 71)

## Claims

- {claim: The FRAGELISTOR corpus holds the answers to Nordiska museet's ethnological questionnaires, 1926–1988, under CC BY 4.0, DOI 10.23695/4WTF-AP88; source https://researchdata.se/en/catalogue/dataset/doi-10-23695-4wtf-ap88 ; publisher Språkbanken / Univ. of Gothenburg; pub_date 2024-01-01 (modified 2022-11-16); accessed 2026-12-24; confidence high; class fact}
- {claim: The corpus has 57,606,576 tokens and 4,320,485 sentences, can be searched in Korp under the id "fragelistor", and only word statistics are downloadable; source https://sprakbanken.se/en/node/3052 and the Korp corpus_info API; publisher Språkbanken; pub_date 2022-11-16; accessed 2026-12-24; confidence high; class fact}
- {claim: Korp structural attributes include topic_topic_id, topic_topic_name, topic_year, topic_amount_answers, page_n and text_document_id, so every hit can be cited down to the questionnaire and page; source https://ws.spraakbanken.gu.se/ws/korp/v8/corpus_info?corpus=FRAGELISTOR ; publisher Språkbanken; pub_date n/a; accessed 2026-12-24; confidence high; class fact}
- {claim: NM 72 "Kalendern och dess märkesdagar" was sent in 1943, has 147 answers and holds 266,843 tokens in the corpus; source Korp API (count with topic filter); publisher Språkbanken; accessed 2026-12-24; confidence high; class measurement}
- {claim: Weather words (regn/regnar/regnväder/oväder/väder/vädret) occur 3,705 times across 196 questionnaires. The top lists for sayings are NM 72, NM 212, NM 27, NM 28, NM 41, NM 21 and NM 8; source Korp count API; accessed 2026-12-24; confidence high for the counts, medium for saying density; class measurement}
- {claim: The questionnaire material comprises over 460 lists and over 50,000 answers. Some answers were transcribed in the 1980s and are now OCR-scanned, and the transcripts should be checked against the originals. Lists older than 50 years are published, and some sensitive lists only on site. Scans of originals were added in autumn 2025. NM-serien shows 248,153 pages; source https://dokument.nordiskamuseet.se/fragelistornm ; publisher Nordiska museet; accessed 2026-12-24; confidence high; class fact}
- {claim: Nordiska museet's Digitalt arkiv holds about 565,000 documents, only a small part of them online, and much of it is OCR-scanned and full-text searchable; source https://www.nordiskamuseet.se/digitalt-arkiv/ ; publisher Nordiska museet; accessed 2026-12-24; confidence high; class fact}
- {claim: In NM 72 a single saying pattern ("blir det" + weather word) gives 15 hits within pp. 51–115 of two documents. The list overall probably holds several hundred to over 1,000 sayings; source Korp KWIC; accessed 2026-12-24; confidence low; class estimate}

## Leads

- **Bulk extraction via the Korp API (top priority).** Loop over the topic filter `Nm_072` (then NM 8, 21, 27, 28, 41, 212, ULMA 25, ULMA M150) with patterns such as `"blir det"`, `"betyder"`, `"bebådar"`, `"spår"`, `"tecken på"`, `"om … så"`, and märkesdag names (`sjusovare`, `Matts`, `Vårfrumäss`, `Persmäss`, `Kyndelsmäss`, `Olsmäss`). Store the questionnaire, document and page with each hit. CC BY 4.0, so a plain attribution is enough. I estimate this gives the most sayings per hour of any source in this area. One practical note: the API is slow (10–150 s per query) and sometimes returns 502 or an empty body, so it needs retries. Use `curl -G --data-urlencode`, because unencoded å/ä/ö produced empty results.
- **Find the questionnaire on folk weather lore.** I did not find a list titled on weather (e.g. "Väderleksmärken") in this run. Check the question texts at https://dokument.nordiskamuseet.se/fragelist-fragor, or group the Korp counts by `topic_topic_name` over all ~460 topics.
- **SP-serien** (https://dokument.nordiskamuseet.se/fragelistorsp) and **Ulma/LUF** answers (https://dokument.nordiskamuseet.se/fragelistor-ulma-luf). ULMA lists already appear in Korp (ULMA_25, ULMA_M_150).
- **Answers sent after 1988, and the 2025 scans of originals** are not in Korp. They are scan-only on Digitalt arkiv and would be candidates for tools/ocr if needed (no page ranges identified yet).
- The licence text on Digitalt arkiv did not render; check it in a browser.

## Looked for, not found

- A Nordiska museet questionnaire specifically on weather signs (web search "Nordiska museet frågelista väderleksmärken" found none). Not settled; see Leads.
- A complete numbered list of the NM questionnaires as a single page or PDF (search gave none; the Digitalt arkiv tree endpoint returned "Bad Request" to a script).
- Scripted search on Digitalt arkiv: the site needs a session cookie, and `/search?query=` returned a page with no parseable hits.
- **Not checked within budget:** DigitaltMuseum records and their licence/API, Fataburen digitisation (DiVA/Runeberg), Rehnberg 1954, the KulturNav API. This round has no evidence on any of them.
