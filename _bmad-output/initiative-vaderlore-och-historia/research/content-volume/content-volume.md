---
title: 'Domain research: content volume, weather sayings and the 365-day year'
type: 'domain'
topic: 'How many weather sayings the vetted sources hold, and how the dated ones spread over the year'
decision: 'A-03 verdict and fill-or-shrink for the 365-day schedule (story 7.2); owner priority 2026-12-24: total weather sayings first'
source: 'corpus extraction (32 sources) + history seed sheet; see appendix'
status: draft
preset: 'standard'
validation: 'normal'
created: '2026-12-24'
updated: '2026-12-25'
ticket: spike-is-there-enough-dated-content-to-fill-365-days (id 6)
---

# Content volume: weather sayings and the 365-day year

**Decision this research serves:** Is there enough content to give every day of the year something (FR-CNT-10, A-03)? If not, fill or shrink? The owner decided on 2026-12-24 that the main count is *all* weather sayings, dated or not. The 365-day question is answered from the dated subset.

## Summary

- **Total:** the sources hold **17,145 attestations of weather sayings**, which group into about **12,100 unique sayings** (variants within a language merged) and about **11,700 motifs** (the same idea across languages). A further 1,214 attestations use weather only as a metaphor and are counted apart. Grouping is approximate: the text-variant upper bound is 13,474 unique, and busy feast days may be slightly over-merged (see Limitations).
- **Swedish:** 3,584 attestations and **2,645 unique Swedish sayings**, of which 1,371 are dated. Most come from the archive answers (ISOF Folke, the IFGH forms, Nordiska museet via Korp) and from Hildebrandsson 1883 [1][11][12][13].
- **Dated subset:** 6,710 unique sayings carry some date: 3,067 a fixed day, 660 a movable feast, 1,974 a month and 1,009 a season. Fixed-day sayings fall on **235 different calendar days** (237 with the signed-off events). **364 of 365 days** have a fixed-day saying within ±3 days. The one gap of 7 or more days is **14–20 December**.
- **Swedish-only dated:** fixed-day Swedish sayings cover **119 days**, 341 days lie within ±3 days of one, and 363 within ±7 days. **September (4 distinct days) and October (6)** are the thin Swedish months.
- **Events:** the history seeds give **17 signed-off events, 10 of them dated to a day** [36]. That strand cannot fill a year on its own.
- **A-03** ("enough dated sayings *and events* to fill 365 days in both strands"): **refuted as written**, because the events strand has 10 days, not 365. **The sayings strand alone confirms it**, with a ±3-day window or month/season fallback (A-12).
- **Recommendation: fill 365 days, from sayings.** Keep the 365-day target for the **sayings strand**, using a fill rule: an exact-day saying first; otherwise the nearest märkesdag within ±3 days; otherwise a saying for that month or season, or an observable undated sign. Drop the 365-day target for events. Show an event on its own day when there is one (10 days) and keep the rest as a side feature. Fill **14–20 December** and the Swedish **September–October** first.

## Method

**Sources.** We used every vetted source with transcribable text:

- **Spike 1.2 (Swedish and English).** The two Bondepraktikans [2][14], Hildebrandsson 1883 and 1894 [1][15], Inwards [3], Swainson [4], Garriott [32] and Dunwoody [5].
- **Spike 1.3 (other languages).** Reinsberg-Düringsfeld [6], Müldener [7], Hellmann's 1508 Bauern-Praktik [8], Wander [9], Le Roux de Lincy [10], Mau [16], Harrebomée [17], Aasen [18], Wiedemann [19], Adalberg [20][21], Lönnrot [22] and Jón Árnason [23].
- **The Swedish sweep (swedish-sayings-sources, added at the plan gate by owner decision).** ISOF Folke [11], the ISOF IFGH forms [12], Nordiska museet questionnaire answers (Korp) [13], Wigström 1880 and 1881 [24][25], Ström [26], Rhodin [27], Ordspråksboken [28], Henriksson [29], Tellander [30], Hyltén-Cavallius [31], Grip [33], Berg [34] and the Grubb pilot [35].

The appendix lists all 36 numbered sources.

**Selection before extraction.** These limits are part of the result:

- **The weather books** (Bondepraktikan 1662 and 1892, Hildebrandsson, Inwards, Swainson, Garriott, Reinsberg, Müldener, Hellmann) were read **in full**.
- **The big dictionaries** were read on **weather pages only**: Mau, Harrebomée I–III, Le Roux vol. 1 série III, Aasen, Wiedemann's calendar section, and Adalberg's second half. Pages were chosen by weather-word density and headword, as `tools/ocr/sources.toml` records.
- **Wander** was cut to 237 weather, month, feast-day and weather-animal headwords out of five volumes. Only Wander's numbered German entries were extracted, not his foreign comparisons or the sayings quoted in his commentary.
- **Adalberg's first half** (Wikisource), **Lönnrot** and the **large Swedish prose books** were pre-filtered by weather-word density. Lönnrot was filtered line by line. Hyltén-Cavallius kept 59 of 406 pages, Ström 36 of 365, Wigström 1880 and 1881 47 of 324 and 59 of 437, and Henriksson 16 of 133.
- **Korp:** 1,661 of 10,764 weather-word sentences passed a broad saying-shape filter. Extractors kept 16% of one half and 48% of the other, so the filter's recall is unmeasured.
- **Folke:** the 296 core weather records plus 98 weather-titled ones were read. The 297 other records found only by the bare word "väder" (mostly legends and songs) were not.

**Extraction.** Thirty-nine extractor runs read their slices in full, under one contract (`brief.md`). Each wrote one row per attestation with these fields: source, page N, label, verbatim text, language, gloss, theme, date anchor, precision, observable and figurative. Each run's notes file records its pages, exclusions and judgement calls (`digests/*.notes.md`). The extractors left out:

- scientific and instrument rules (barometer, hygrometer; about 60 in Inwards alone, and most of Garriott's station reports)
- astrology
- sowing and work advice with no weather
- phenology calendars (19 rows of Swainson's flower calendar are kept in the data but excluded from the counts)

**Dates.** Fixed feasts carry their conventional calendar date unless the source states one, and the row's `note` says which. Movable feasts (Easter-based, Shrovetide, Whitsun, weekday-of-Christmas rules) form their own category. Sayings on Julian-calendar sources carry a `calendar_flag`: 306 rows, from Bondepraktikan 1662 (139), Hellmann 1508 (86), Wiedemann 1876 (72) and a few Old Style notes in Inwards. A Julian date names the same feast but falls 9–12 days later in today's calendar. The schedule should use the feast's present date and can mention the shift.

**Grouping.**

- Rows are first grouped by near-identical normalised text within a language: ſ→s, italics stripped, historical spelling folded, doubled letters collapsed, and fuzzy ratio ≥ 84 (≥ 92 for short sayings). Sayings with different date anchors never merge.
- Groups are then joined into motifs by gloss similarity within the same anchor. The thresholds differ by anchor: same fixed day or movable feast, token-set ≥ 88; month or season, ≥ 85 plus token-sort ≥ 75; undated, token-sort ≥ 88. On a fixed day, same-language text similarity also counts.
- A **unique saying** is a motif within one language.
- Script: `scripts/merge.py`.

**Verification** (normal level: spot-checks). Two load-bearing sayings were checked against their page images:

- **Hildebrandsson 1883**, canvas 153 = printed p. 47, no. 22: "Den 27:de. Som vädret är sjusofvaredagen, blir det i 7 veckor." Sibyllæ Spådom, Allmänt. The transcription is exact.
- **Reinsberg 1864**, canvas 153: the Medardus rhymes "Wie's wittert auf Medardustag, / So bleibt's sechs Wochen lang danach" are exact. But the printed page is **140**, not the host label 152.

So the host page labels are unreliable for Reinsberg, and for Hildebrandsson 1883 the label equals the canvas number. The merge corrects Hildebrandsson (printed = canvas − 106) and flags Reinsberg's labels. **Canvas N is the reliable citation key everywhere.** Extractors opened page images for 3 further OCR doubts (Hellmann p. 80, Harrebomée II p. 143); details are in their notes.

## Findings

### 1. Total volume (owner priority 1)

| measure | weather sayings | weather as metaphor | all |
|---|---|---|---|
| attestations | **17,145** | 1,214 | 18,359 |
| text variants (upper bound) | 13,474 | | 14,560 |
| unique sayings | **12,114** | 1,047 | 13,161 |
| motifs (across languages) | **11,709** | | 12,712 |

By language (unique, metaphors excluded):

- English 3,785
- German 3,589
- **Swedish 2,645**
- French 525
- Polish 523
- Italian 234
- Dutch 172
- Danish 163
- Icelandic 159
- Finnish 112
- Norwegian 66
- Latin 53
- 9 more with fewer than 30 each

Swedish against all others: **2,645 / 9,469 unique** (3,584 / 13,561 attestations). The full tables by source and by theme are in [counts.md](counts.md).

The largest single sources are:

- Inwards [3]: 2,685 attestations
- Swainson [4]: 1,749
- Reinsberg [6]: 1,709
- Dunwoody [5]: 1,622
- Müldener [7]: 1,222
- ISOF Folke [11]: 1,103
- Hildebrandsson 1883 [1]: 901
- Wander, vols 1–5 [9]: 2,090 together

The English books copy each other heavily: Garriott and Dunwoody draw on Inwards and Swainson, as their own notes say [5][32]. So their attestations collapse more than the German or Swedish ones do.

**Swedish yield by source** (attestations):

- ISOF Folke [11]: 1,103
- Hildebrandsson 1883 [1]: 897
- Korp / Nordiska museet [13]: 571
- IFGH forms [12]: 341
- Bondepraktikan 1892 [2]: 250
- Bondepraktikan 1662 [14]: 169
- Hildebrandsson 1894 [15]: 116
- the other printed books of the 2026 Swedish sweep together: 136

The sweep's own ranking said the archives, not old books, hold the Swedish sayings. Our extraction confirms it.

### 2. The dated subset

The table counts unique weather sayings, metaphors excluded. Season sayings are shown in each of their three months.

| month | fixed-day sayings | distinct days | month-level | season (shared) | signed-off events (day or month) |
|---|---|---|---|---|---|
| Jan | 355 | 25 | 226 | 477 | 2 |
| Feb | 432 | 19 | 248 | 477 | 1 |
| Mar | 243 | 21 | 414 | 161 | 1 |
| Apr | 169 | 18 | 295 | 161 | 0 |
| May | 208 | 19 | 259 | 161 | 1 |
| Jun | 296 | 20 | 89 | 188 | 2 |
| Jul | 273 | 26 | 81 | 188 | 1 |
| Aug | 183 | 18 | 93 | 188 | 0 |
| Sep | 204 | 17 | 73 | 146 | 0 |
| Oct | 128 | 19 | 81 | 146 | 0 |
| Nov | 273 | **16** | 52 | 146 | 2 |
| Dec | 303 | 18 | 63 | 477 | 1 |

- **Movable feasts:** 660 unique sayings. The largest groups are Easter (Ostern, påsk, Easter: 57), Advent (20), Whitsun (Pfingsten, pingst: 24) and Shrovetide (15). 109 rows have no feast name.
- **The year is front-loaded on a few feasts.** The ten busiest days are:
  - 2 Feb Candlemas: 212 unique sayings
  - 25 Dec: 149
  - 24 Jun: 114
  - 29 Sep: 102
  - 11 Nov: 87
  - 25 Mar: 81
  - 25 Jul: 78
  - 25 Jan: 76
  - 24 Feb: 73
  - 1 Jan: 72
- At the other end, 59 days have exactly one fixed-day saying.
- **Thin by distinct days:**
  - **November (16 days)**, **September (17)**, then April, August and December (18 each). By count, October (128 sayings) and April (169) are the thinnest.
  - The one run of 7 or more empty days is **14–20 December**, between Lucia and Tomas.
- **Swedish fixed-day sayings by month:** 95, 104, 81, 31, 55, 39, 77, 44, 35, 23, 61, 72 (Jan–Dec).
- **Swedish distinct days by month:** 13, 7, 12, 10, 8, 11, 15, 10, **4**, **6**, 11, 12. September and October are the Swedish gap.
- **Day coverage:**

| measure | all languages | Swedish | Nordic (sv, da, no, is, fi) |
|---|---|---|---|
| days with a fixed-day saying | 235 | 119 | 126 |
| days with one within ±3 days | 364 | 341 | 348 |
| days with one within ±7 days | 365 | 363 | 365 |

### 3. Events strand

The seed sheet [36] has **27 candidate events**. Seventeen are signed off (confirmed or revised); of those, **10 are dated to a day**: 9 Feb, 11 Jan, 13 May, 6 Jun, 22 Mar, 16 Nov, 13 Nov, 8 Jan, 4 Dec and 11 Jul. One more is dated to a month, four to a season, and two to neither (one to a decade only). Three reserve events (Västmanland, Tuve, New Year's hurricane) have no date in the sheet. They are not counted as dated, and no date was supplied from memory. Ten days is 3% of the year.

### 4. Undated sayings

**5,404 unique sayings carry no date.** 4,602 of them are observable signs (sky, animals, plants, wind), and 1,205 of those are Swedish. Two ways they can fill days:

1. **By season of relevance.** Animal and plant signs belong to the months when they can be seen: swallows, frogs, the cuckoo, ants, snow and frost signs.
2. **By weather match.** Story 7.2's schedule is static, but a sign about, for example, a red evening sky fits any day and can fill a slot.

That pool alone is larger than 365 several times over.

## A-03 verdict

**A-03 refuted as written; confirmed for the sayings strand.** There are enough dated sayings to give every day a saying: 235 days by exact date, 364 within ±3 days, and every month has 52–414 month-level sayings. But the events strand has 10 day-dated signed-off events, so "both strands" fails. Status: claims ledger, `ref=[A03]`.

## Recommendation for story 7.2

**Fill 365 days with sayings; shrink the events target.**

1. **Fill rule:**
   - an exact-day saying first (235 days)
   - else the nearest märkesdag within ±3 days, shown as "a week of …" (fills 129 more days; 364 total)
   - else a saying for that month or season (A-12)
   - else an observable undated sign that fits the season
2. **Swedish first.** Give Swedish sayings top priority on the 119 Swedish days. On the rest, borrow a Nordic or German saying for the same feast; this fits OQ-07's "a saying that fits the day has top priority."
3. **Fill the gaps first:**
   - **14–20 December** (no fixed-day saying in any language): use the Lucia and Tomas sayings at ±3 days, plus December and winter month sayings.
   - **Swedish September–October:** borrow Mickelsmäss and Gallus sayings in German, Danish or Norwegian, or use autumn month sayings.
   - **November** has the fewest distinct days overall.
4. **Events: drop the 365-day target.** Show the 10 dated events on their days and the others as monthly or seasonal features. Treat more events as a later expansion (R-01).
5. **A-12 fallback is needed and well supplied.** Month-level sayings range from 52 (Nov) to 414 (Mar), and every month has a fixed-day saying within 3 days. A-12 should still be tested with Kerstin, as the brief says. The data shows the fallback is available, not that it feels right to her.
6. **Julian sources:** use the feast's present date, and mention the old-calendar shift where it matters (306 flagged rows).

## Limitations and open questions

- **Grouping is approximate.** Unique counts depend on fuzzy thresholds, and the result probably lies between 12,100 and 13,500. On busy feast days, gloss matching can merge related but different sayings. Day coverage does not depend on grouping.
- **Dates are partly conventional.** Many rows take the conventional feast date because the source gives none, and some saints have regional dates (e.g. Adalberg's Bartłomiej 20 Aug, Wander's Sophie 25 May). The extractors' notes list every choice. The twelve days and nights of Christmas were dated by counting from 25 Dec (or 24 Dec for nights), which adds 1–5 Jan coverage.
- **Pools not exhausted:**
  - Wander's commentary sayings
  - Folke's 297 bare-"väder" records
  - the 9,103 Korp sentences rejected by the pre-filter
  - Lönnrot's full text
  - ISOF ULMA Frgl 4
  - the Åbo almanacs
  - instrument rules left out on purpose (about 60 in Inwards, most of Garriott Part II)

  So 17,145 is a floor, not a ceiling.
- **Extractor consistency varies.** Korp precision was 16% in one half and 48% in the other. Dunwoody slice a's glosses are the first words of the text, which weakens motif matching for that slice. Wander vols 1–2 lost the season word on month-only rows (months are intact). Some extractors split long verses into one row per sign, which inflates their counts against prose sources.
- **Page labels:** cite canvas N. Host labels are wrong for Reinsberg and equal the canvas for Hildebrandsson 1883 (corrected in the merge).
- **Not checked:** the semantic accuracy of each row's gloss and theme. Only 2 load-bearing sayings were image-verified by the lead.

## Files

- `sayings.jsonl`: one row per attestation (18,411 rows including 27 events and 52 excluded rows), with `unique_id`, `motif_id`, `variant_id` and `calendar_flag`
- `unique-sayings.jsonl`: one row per unique saying, linked to its attestations
- `counts.md`: all count tables (generated)
- `day-coverage.csv`: per calendar day, the number of fixed-day unique sayings, how many are Swedish, the languages, and example ids
- `digests/extract-*.jsonl` and `.notes.md`: raw extractor output and notes, per slice
- `digests/events.jsonl`: event-strand rows coded from the seed sheet
- `brief.md`: the extractor contract
- `scripts/`: `validate_rows.py` and `merge.py`
- `imports/`: downloaded online texts and the filtered inputs

## Source appendix

Accessed 2026-12-24. "Pages" = the canvas range read; the corpus id is in brackets.

| # | Source | Copy | Pages read | Attestations (weather) |
|---|---|---|---|---|
| [1] | Hildebrandsson, "Samling af bemärkelsedagar …", *Antiqvarisk tidskrift* 7:2 (1883) [hildebrandsson-1883] | archive.org antiqvarisktidsk07kung | canvases 107–214, all | 901 |
| [2] | *En förnyad och tillökt bonde-practica* (Ulricehamn 1892) [bondepraktikan-1892] | KB Digitalt dark-27575661 | all 104 | 253 |
| [3] | Inwards, *Weather Lore*, 3rd ed. (1898) [inwards-1898] | Wellcome b24870638 | all 256 | 2,685 |
| [4] | Swainson, *A Handbook of Weather Folk-Lore* (1873) [swainson-1873] | archive.org handbookofweathe00swaiuoft | all 312 | 1,749 |
| [5] | Dunwoody, *Weather Proverbs* (1883) [dunwoody-1883] | Project Gutenberg #74916 | full text | 1,622 |
| [6] | Reinsberg-Düringsfeld, *Das Wetter im Sprichwort* (1864) [reinsberg-1864] | archive.org bub_gb_rBCMWgIlMO4C | all 230 | 1,709 |
| [7] | Müldener, *Das Buch vom Wetter* ([1880]) [mueldener-1880] | MDZ bsb11641441 | all 172 | 1,222 |
| [8] | Hellmann (ed.), *Die Bauern-Praktik 1508* (1896) [hellmann-bauernpraktik-1508] | archive.org bub_gb_fDQ7AQAAIAAJ | all 87 | 133 |
| [9] | Wander, *Deutsches Sprichwörter-Lexikon*, vols 1–5 (1867–80) [wander-1867-v1 … wander-1880-v5] | Deutsches Textarchiv, CC0 | 237 weather/calendar headwords | 2,090 |
| [10] | Le Roux de Lincy, *Le livre des proverbes français*, vol. 1 (1859) [leroux-1859-v1] | archive.org bub_gb_EFhsyJFJKqsC | canvases 212–260 (série III) | 210 |
| [11] | ISOF Folke, transcribed weather records [isof-folke-weather] | sok.folke.isof.se, via API (swedish-sayings-sources) | 394 records | 1,103 |
| [12] | ISOF IFGH handwritten forms, read from images [isof-ifgh-forms] | sok.folke.isof.se | 341 sayings (7 duplicate scans dropped) | 341 |
| [13] | Nordiska museet questionnaire answers, Korp FRAGELISTOR [korp-fragelistor-weather] | Språkbanken Text, CC BY 4.0 | 1,661 pre-filtered sentences | 571 |
| [14] | *Bonde-Practica eller Wäderbook* (Stockholm 1662) [bondepraktikan-1662] | Litteraturbanken (KB copy) | all 121 | 171 |
| [15] | Hildebrandsson, *Om väderleksmärken* (1894) [hildebrandsson-1894] | Runeberg hhhomvader | all 28 | 118 |
| [16] | Mau, *Dansk Ordsprogs-Skat*, vols 1–2 (1879) [mau-1879-v1, mau-1879-v2] | archive.org | weather pages (75) | 173 |
| [17] | Harrebomée, *Spreekwoordenboek*, I–III (1858–70) [harrebomee-1/2/3] | archive.org | weather pages (96) | 257 |
| [18] | Aasen, *Norske Ordsprog* (1881) [aasen-1881] | archive.org norskeordsprog00aasegoog | weather pages (27) | 81 |
| [19] | Wiedemann, *Aus dem inneren und äusseren Leben der Ehsten* (1876) [wiedemann-1876] | archive.org ausdeminnerenun00wiedgoog | canvases 345–386 | 162 |
| [20] | Adalberg, *Księga przysłów* (1889–94), second half [adalberg] | Wikimedia Commons scan | weather pages (62) | 343 |
| [21] | Adalberg, first half [adalberg-ws] | pl.wikisource, via API | 55 weather-dense pages of djvu 1–320 | 251 |
| [22] | Lönnrot, *Suomen Kansan Sanalaskuja* (1842) [lonnrot-1842] | Project Gutenberg #65851 | 833 filtered lines | 132 |
| [23] | Jón Árnason, *Íslenzkar þjóðsögur og æfintýri*, vol. 2 (1862–64) [arnason-1864] | archive.org Islenzkarthjodso000197672v2JonReyk | pp. 559–570, weather section | 165 |
| [24] | Wigström, *Folkdiktning* (1880) [wigstrom-1880] | Runeberg | 47 filtered pages | 26 |
| [25] | Wigström, *Folkdiktning, andra samlingen* (1881) [wigstrom-1881] | archive.org | 59 filtered pages | 19 |
| [26] | Ström, *Svenskarna i sina ordspråk* (1926) [strom-1926] | Litteraturbanken | 36 filtered pages | 32 |
| [27] | Rhodin, *Samling af swenska ordspråk* (1807) [rhodin-1807] | Project Gutenberg #56567 | 121 filtered lines | 5 |
| [28] | *Ordspråksboken* (1865) [ordspraksboken-1865] | Runeberg | 60 filtered pages + keyword sweep | 9 |
| [29] | Henriksson, *Plägseder och skrock bland Dalslands allmoge* (1889) [henriksson-1889] | Litteraturbanken | 16 filtered pages | 0 (2 metaphors) |
| [30] | Tellander, *Allmogelif i Vestergötland* (1891) [tellander-1891] | Litteraturbanken | 7 filtered pages + pp. 45–88 checked by lead | 0 |
| [31] | Hyltén-Cavallius, *Wärend och wirdarne* (1921 ed.) [hylten-cavallius-1921] | archive.org | 59 filtered pages | 28 |
| [32] | Garriott, *Weather Folk-Lore and Local Weather Signs* (1903) [garriott-1903] | archive.org weatherfolklorel00garrrich | all 208 | 567 |
| [33] | Grip, *Allmogeliv* (1917) [grip-1917-allmogeliv] | corpus (Gemini OCR) | all | 16 |
| [34] | Berg, ordspråk (1846) [berg-1846-ordsprak] | corpus (Gemini OCR) | all | 1 |
| [35] | Grubb, *Penu proverbiale* (1665), letter R pilot [grubbe-1665-pilot] | Litteraturbanken | pilot pages | 0 (2 metaphors) |
| [36] | History seed sheet, spike RT-10 (research/history-seeds/seed-sheet.md) | project file | all rows | 27 events |

## Staleness map

These counts reflect the corpus as it stood on 2026-12-24. Re-run `scripts/merge.py` whenever a pool listed under Limitations is extracted, or when the seed sheet gains signed-off events. Nothing here ages with time; it changes only as the corpus grows.
