---
title: 'Swedish weather sayings: source sweep summary'
date: 2026-12-24
status: signed off
evidence: swedish-sayings-sources.md (report), digests/, claims.md
---

# Summary: where the Swedish weather sayings are

**In one line:** the sayings are in two 20th-century archives, not in old books. Nordiska museet's questionnaire answers (as text in Språkbanken's Korp) and ISOF's Folke archive (as text through an open API) together hold more than a thousand sayings you can read today. Each printed book found in this sweep adds only 5–40 sayings.

Bracketed numbers such as [12] point to the source appendix of [swedish-sayings-sources.md](swedish-sayings-sources.md). That report also holds the evidence, the samples and the open questions. Spike 1.2's sources (Bondepraktika 1662 and 1892, Hildebrandsson 1883 and 1894) are not repeated or counted here. They stay as signed off in [../lore-sources/summary.md](../lore-sources/summary.md), and Hildebrandsson 1883 is already in `tools/ocr/sources.toml`.

## Owner decisions and follow-up, 2026-12-24

- **Korp and Folke: downloaded** (owner: yes). Both are now in `corpus/` (`corpus/korp-fragelistor-weather/`, `corpus/isof-folke-weather/`), next to the other source texts, so spike 6 and story 3.1 read them from one place; [harvest/](harvest/README.md) keeps the scripts: Folke has 691 transcribed records (296 core weather records); Korp has 10,764 weather-word sentences, of which about 950 look like sayings. They are not split into sayings yet.
- **Herlitz 1628: dropped from the OCR proposals.** I read the page images myself. The calendar gives day-by-day astrological weather forecasts for 1628 only ("frost", "blåst/eller olustige", "leent wäder/Wästan"), and the back pages list the year's markets. There are no sayings. The Åbo almanacs of 1660–1727 are probably the same kind of book, but SAOB shows that Tammelin's 1724 almanac did print "De gamlas märkedagar", so open one of the 1720s almanacs before ruling them out.
- **Handwriting test: done**, on 4 pages, read by Claude, so no Gemini cost; details in [handwriting-test.md](handwriting-test.md). Both hands are legible, and my reading of a transcribed IFGH form matched the volunteers' text word for word. The Uppsala Frgl 4 answer, however, is mostly dialect vocabulary: 2 sayings in 2 pages. **The IFGH forms are worth reading (about 400 sayings); Frgl 4 is not a priority.**
- **Published collations: none found.** af Klintberg (1996) calls Hildebrandsson 1883 the largest printed Swedish collection, so nothing later prints the ISOF material wholesale. Sigfrid Svensson's *Bondens år* (1945) may draw on Nordiska museet's NM 72, but that's unconfirmed and the book is print only.

## Ranked sources (measured)

Ranked by sayings per hour of work. "Sayings" counts records, not distinct sayings: the same märkesdag saying recurs across parishes and sources. The hours are my estimate of collecting and cleaning time, not a measurement.

| Rank | Source | Years | Est. sayings (how) | Access | Text quality | Est. hours | ≈ sayings/h |
|---|---|---|---|---|---|---|---|
| 1 | **Nordiska museet questionnaire answers, Korp corpus `FRAGELISTOR`**: NM 72 *Kalendern och dess märkesdagar* first, then NM 8, 21, 27, 28, 41, 212, ULMA 25, M150 [10][12] | 1926–1988 (NM 72: 1943) | NM 72: several hundred to 1,000+ (extrapolated from sampled pages; low confidence). Other questionnaires: hundreds more (3,705 weather-word hits in 196 questionnaires) | Online text, JSON API, CC BY 4.0. The API is slow and sometimes fails (server errors, 502) | 1980s transcripts, OCR'd: readable, some noise | 6–10 | 150–300 |
| 2 | **ISOF Folke, transcribed weather records** (mostly IFGH Göteborg forms) [1][5] | 1927–1941 | 800–1,150 (257 distinct text records × 3.15 sayings, from a sample of 20, plus about 112 weather-titled "väder" records) | Online text, open JSON API, no key. Licence per record (CC BY 2.5 SE or blank) | Proofread volunteer transcription | 5–8 | about 150 |
| 3 | Wigström, *Folkdiktning* (1880), Runeberg `wefolkdikt` [15] | 1880 | 25–35 (hand count on scans 0135–0136, plus a word search) | Online text | Proofread | 1 | about 30 |
| 4 | *Ordspråksboken* (1865), Runeberg `dsordspr` [16] | 1865 | about 12 weather lore, about 30 weather-related (whole book word-searched, then checked by hand) | Online text | Proofread | 0.75 | about 25 |
| 5 | Ström, *Svenskarna i sina ordspråk* (1926), Litteraturbanken `StrömF/SvenskarnaSinaOrdspråk` [21] | 1926 | 30–40 (pp. 302–306, 315–319, 336, counted by eye) | Online, PDF text layer | Good OCR, not proofread | 1.5 | about 25 |
| 6 | Rhodin, *Samling af swenska ordspråk* (1807), Gutenberg #56567 [17] | 1807 | 6–8 (word search over the full text) | Online text | Proofread (by Gutenberg volunteers) | 0.25 | about 25 |
| 7 | Wigström, *Folkdiktning, andra samlingen* (1881), IA `folkdiktningvis00wigsgoog` [18] | 1881 | 15–25 (word search, then reading) | Online, IA OCR text | Fair raw OCR | 1 | about 20 |
| 8 | Henriksson, *Plägseder och skrock bland Dalslands allmoge* (1889), Litteraturbanken [25] | 1889 | 5–10 (word-search estimate) | Online, PDF text layer | Fair OCR | 0.5 | about 15 |
| 9 | Hyltén-Cavallius, *Wärend och wirdarne* (1921 ed.), IA `wrendochwirdar01hylt` [19] | 1863–68 / 1921 | 10–20 beliefs told as prose (word-search hits, read by hand) | Online, IA OCR text | Raw OCR, mostly good | 1.5 | about 10 |

## Not yet measured

These can't be ranked yet because nobody has counted them. Each row says what would measure it.

| Source | Access | Text quality | What would measure it |
|---|---|---|---|
| Tellander, *Allmogelif i Vestergötland* (1891), Litteraturbanken [26] | Online, PDF text layer | OCR | An hour of counting (weather-dense images 45–88) |
| **ISOF untranscribed single-page forms** (138, about 400 sayings at about 3 each) [1][4] | Scan only: public JPEGs, **handwritten** | Scan only | Handwriting test done: legible, about 3–5 sayings per page. Needs a reader (Gemini or a person) |
| **ISOF / ULMA Frgl 4 *Himlavalvet och väderleken*** (167 answers, 1927–1960s) [9] | Scan only, handwritten, multi-page | Scan only | Handwriting test done: legible, but mostly dialect words (2 sayings in 2 pages). Low priority |
| Grubb (catalogued as Grubbe), *Penu proverbiale* (1665), Litteraturbanken `GrubbeCL/PenuProverbiale` [20] | Facsimile only, fraktur, no subject index | Scan only | A re-OCR pilot of the R section (my guess is 30–60 sayings in all, at about 1% of 3,900 entries) |
| Berg 1846, pp. 237–256 [27]; Grip 1917 [28]. (Herlitz 1628 [29] was checked: astrological forecasts for one year, no sayings.) | Facsimile, no text layer | Scan only | A re-OCR pilot |
| Åbo almanacs, 1660–1727, University of Helsinki PDFs [30] | PDF scans (the OCR tool can't read these yet) | Scan only, poor copies | Open one, e.g. Tammelin 1700, and read the calendar chapters |
| SLS 670 "Väderlekstydor, folktro om naturen" (1953) [40]; OFMS [39]; *Finlands svenska folkdiktning* [41] | Need a person in a browser (they block scripts) | Unknown | The browser checks in the to-do list |
| Nordiska museet Digitalt arkiv: answers after 1988 and the autumn-2025 scans of originals [13] | Browser only (needs a session login cookie) | Scans plus OCR | A browser look |

**Terms used above**

- **Korp:** Språkbanken's (University of Gothenburg) search tool for text corpora; it has a free API.
- **NM 72, ULMA 25, Frgl 4:** questionnaire numbers. NM is Nordiska museet's series; ULMA (Uppsala) and IFGH (Göteborg) are folk-memory archives now held by ISOF.
- **IA:** Internet Archive. **OCR:** machine reading of a scanned page.
- **Märkesdag:** a marker day in the calendar (such as Sjusovare, 27 July) whose weather was said to predict later weather.
- **SLS:** Svenska litteratursällskapet i Finland (its archives). **OFMS:** *Ordbok över Finlands svenska folkmål*, the Finland-Swedish dialect dictionary.
- **Record:** one written-down entry in an archive (Swedish *uppteckning*), often a single page holding a few sayings.

**Seen and not worth mining**

- SMHI's Bondepraktikan page: 31 sayings by month. It copies Hildebrandsson 1883 (it cites the *Antiqvarisk tidskrift* volume that holds it), which spike 1.2 already covers [33][34].
- sv.wikiquote "Svenska ordspråk": copied from Ordspråksboken 1865 [35].
- SAOB: good for dating a saying, but too few quotations to harvest [36][37].
- *Svenska landsmål*: the two volumes checked have no weather sayings [38].
- Rietz's dialect dictionary: useful only for looking up a saying you already have [32].
- The Helsinki Swedish-almanac archive: name lists and bibliographies, no scans [31].
- The SPF Blekinge talk (2020): small and modern [42].

**Not reachable or not fully checked:** Holm 1964 and Wahlund 1968 (print only; no digital copy found) [23][24]; Granlund 1870 (not found digitised; KB and Google Books not checked) [22].

## Totals

| Where | Sayings (estimate) | Sources |
|---|---|---|
| **Online now, as text** | **about 1,200 to more than 2,300** before duplicates are removed: Korp about 300–1,000+ (NM 72) plus the other lists; ISOF 800–1,150; printed books about 100–170 | Ranked table, ranks 1–9, and Tellander |
| **Needs OCR** (scans that the tool can read now, or could with a change) | about 400 (ISOF forms) + ULMA Frgl 4 (unknown, large) + Grubb (unknown) + Berg and Grip (unknown). ULMA Frgl 4 turned out to be mostly dialect words (handwriting test) | "Not yet measured", rows 2–6 |
| **Needs a person** (browser or login) | unknown | "Not yet measured", last 2 rows, and the browser checks below |

## For you to do

Decided on 2026-12-24 (items 1–3 and 6 of the original list):

1. ~~Harvest Korp and Folke~~ **Done**, now in `corpus/`.
2. ~~Choose the `[[source]]` entries~~ **Done.** The Grubb pilot, Berg 1846 and Grip 1917 are in `tools/ocr/sources.toml` (see below) and were OCR'd with Gemini after the owner said to OCR the new sources for spike 6. The optional Wigström 1881 and Ström entries were not added, because their host text went straight into `corpus/`.
3. ~~Handwriting test~~ **Done**, and the owner chose to read the 138 untranscribed IFGH forms. Claude reads them from the images (no Gemini); the transcriptions go to `harvest/ifgh-forms/text/` and then `corpus/isof-ifgh-forms/`.
4. ~~Sign off~~ **Done** (below).

Still open:

5. **Browser checks** (the sites block scripts; about 10 minutes each). Each answers one question about a source this sweep could not open:
   - sls.finna.fi: open SLS 670 "Väderlekstydor, folktro om naturen" (1953). How big is it, and is it digitised?
   - kaino.kotus.fi/fo (OFMS, the Finland-Swedish dialect dictionary): search "väder" and "gök". Do the example sentences carry sayings with parish ids?
   - folkdiktning.sls.fi: search "väderlek".
   - dokument.nordiskamuseet.se: read the licence text, and check the questionnaire question pages (fragelist-fragor) for one about weather signs.
   - sok.folke.isof.se/transcribe: does "Skriv av" need a login?
   - Optional: Granlund 1870 on Google Books; Swedish-language almanacs on digi.kansalliskirjasto.fi.
6. **Optional email** to folke@isof.se about terms of use for Folke texts and bulk use of the API. Under the quote-freely rule it blocks nothing.

## What went into `corpus/` (for spike 6)

All new sources are in `corpus/<id>/` in the OCR tool's layout: `source.json`, then a joined text file with `=== page N ===` (or `=== record … ===`) markers. Host text uses the engine name `text`, Gemini output `gemini`.

| corpus id | Source | Text | Size |
|---|---|---|---|
| `korp-fragelistor-weather` | Nordiska museet questionnaires, Korp | Typed transcripts (jsonl + text) | 10,764 sentences |
| `isof-folke-weather` | ISOF Folke, transcribed weather records | Volunteer transcriptions (jsonl + text) | 691 records |
| `isof-ifgh-forms` | ISOF untranscribed forms, read by Claude | Diplomatic transcription + sayings jsonl, read by Claude, not checked by a person | 138 records, 348 sayings (341 after removing repeats from duplicate scans; 39 marked uncertain) |
| `wigstrom-1880` | Wigström 1880, Runeberg | Proofread | 324 pages |
| `ordspraksboken-1865` | Ordspråksboken 1865, Runeberg | Proofread | 112 pages |
| `strom-1926` | Ström 1926, Litteraturbanken | OCR text layer | 365 pages |
| `rhodin-1807` | Rhodin 1807, Gutenberg | Proofread, no page markers | 1 file |
| `wigstrom-1881` | Wigström 1881, Internet Archive | Raw OCR | 437 pages |
| `henriksson-1889` | Henriksson 1889, Litteraturbanken | OCR text layer | 133 pages |
| `hylten-cavallius-1921` | Hyltén-Cavallius, Internet Archive | Raw OCR | 406 pages |
| `tellander-1891` | Tellander 1891, Litteraturbanken | OCR text layer | 147 pages |
| `grubbe-1665-pilot` | Grubb 1665, letter R | Gemini OCR | 25 pages |
| `berg-1846-ordsprak` | Berg 1846, proverbs chapter | Gemini OCR | 20 pages |
| `grip-1917-allmogeliv` | Grip 1917, year feasts, forecasting, proverbs | Gemini OCR | 52 pages |

Not in `corpus/`, because nothing can be downloaded yet: ULMA Frgl 4 (handwritten; low yield), the Åbo almanacs (the OCR tool can't read the PDFs), SLS and OFMS (browser checks), and the Nordiska museet answers after 1988 (login).

## `[[source]]` entries added to tools/ocr/sources.toml

`grubbe-1665-pilot` (positions 698–722 = printed pp. 681–705, letter R; the offset drifts from +16 to +17, so the first draft's 697–721 was one page off), `berg-1846-ordsprak` (positions 243–262 = pp. 237–256) and `grip-1917-allmogeliv` (positions 40–79, 176–182, 249–253 = pp. 34–73, 170–176, 243–247). Positions are Litteraturbanken image numbers from its `get_work_info` page list. The full entries are in the registry.

**Gemini results (2026-12-24, 97 pages, no pages flagged or blank):**

- **Grubb 1665, letter R (pp. 681–705): almost no weather sayings.** Only "Ryd intet på Snöön/vthan Grääs synes", which is a lesson about caution, not a forecast. The book sorts by the first word, so the R section is mostly Ra–Ry headwords, not "Regn". The sweep's guess of 30–60 for the whole book was too high. **Recommendation: don't OCR more of Grubb.** I checked one page (p. 683) against the image: the Fraktur reading is exact.
- **Berg 1846, "Svenska ordspråk" (pp. 237–256): 1–2 weather lines** ("Åskregn och herrgunst falla alltid ojemnt"). Low yield.
- **Grip 1917 (Uppland): about 15 weather sayings with parish names** on pp. 175–176 ("Väderleksmärken"), plus a few weather lines in the year-feast chapter. Example: "Om det fryser natten före Mariebebådelsedag, så blir det 40 frostnätter före sommaren. (Fjärdh.)"

**What the tool still can't read:** the ISOF page JPEGs (handwritten) and the Helsinki almanac PDFs. Each would need a new `kind` in reocr.py.

---

**Sign-off:** I accept the ranked sources and the proposed next steps above.
Signed: owner (confirmed in conversation with Claude)  Date: 2026-12-24
