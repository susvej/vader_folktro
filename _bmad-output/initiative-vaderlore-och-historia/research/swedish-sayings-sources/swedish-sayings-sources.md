---
title: 'domain research: Swedish weather sayings source sweep'
type: 'domain'
topic: 'Swedish weather sayings source sweep'
decision: 'Which Swedish sayings sources to mine first (sayings per hour) and which need OCR or a human'
source: 'native run'
status: complete
preset: 'standard'
validation: 'normal'
created: '2026-12-24'
updated: '2026-12-24'
claims_verified: 5
claims_unverified: 6
---

# domain research: Swedish weather sayings source sweep

**Decision this research serves:** Which Swedish sources of weather sayings to mine first, ranked by sayings per hour of work, and which need OCR or a human (archive visit, login).

Scope: this sweep fills the gap that spike 1.2 left open (almanacs, Nordiska museet, ISOF and the proverb collections). Spike 1.2's rows S1–S10 (the Bondepraktika editions and Hildebrandsson 1883/1894) are not searched again. The digests are in [digests/](digests/), and the ledger is [claims.md](claims.md). The owner-facing ranked table and to-do list are in [summary.md](summary.md). In this report, *the assistants* are the research agents that ran the searches, and *the lead* is the agent that re-checked selected counts and quotes from their results.

## Executive summary

**Mine two archives first, both available as text now.**

1. **Nordiska museet's questionnaire answers in Språkbanken's Korp corpus `FRAGELISTOR`** (1926–1988, CC BY 4.0, JSON API) [10][11][12]. Questionnaire NM 72 *Kalendern och dess märkesdagar* (1943, 147 answers) is full of märkesdag, sky and animal signs, for example "När det regnar på sjusovaredagen … blir det regn i sju veckor efteråt" [12]. Weather words occur 3,705 times across 196 questionnaires [12]. Estimate: several hundred to over 1,000 sayings in NM 72 alone (low confidence, extrapolated from sampled pages).
2. **ISOF's Folke archive**, which has an open JSON API that needs no key [1][3]. There are 257 distinct transcribed weather records, mostly IFGH Göteborg forms from 1927–41, at about 3 sayings per record. That is **about 800–1,150 sayings as clean text** today, each with parish and year (counts verified) [1][5].

These two lead by an order of magnitude. The printed books new to this sweep add up to about 100–170 weather sayings, spread over seven books, each holding 5–40. Printed proverb collections run at about 1% weather content [16][17][21]. Folklore books with a folk-belief (*folktro*) chapter do better per page; the best is Wigström 1880, proofread on Runeberg [15].

**Duplication:** the estimates count records, not distinct sayings. The same saying recurs across parishes; sjusovare rain shows up in ISOF, NM 72 and Wigström alike. Expect real duplication once the sources are merged.

**Untranscribed backlog:** beyond these counts lies a large untranscribed backlog, all handwritten: 138 ISOF forms (about 400 sayings) and 167 Uppsala answers to the weather questionnaire *Himlavalvet och väderleken* [9]. Reading it means testing Gemini on handwriting, or transcribing by hand through Folke's "Skriv av".

## 1. ISOF: the folk-memory archives (Folke)

**Glossary.** An *uppteckning* is a written record of something a collector heard. A *blankett* is the single-page form that IFGH collectors filled in. A *frågelista* is a questionnaire mailed to correspondents. `transcriptionstatus` takes the values `published` (proofread transcription), `needsimprovement` (partial), and `readytotranscribe`/`untranscribed` (scan only).

**Access.** Folke (sok.folke.isof.se) runs on an open Elasticsearch-backed JSON API at `ull.isof.se/folkeservice/api/es/`. Its endpoints are `count/`, `documents/` (with `size`/`from` paging; size=3000 worked), `document/<id>/` and `categories/`. It needs no key, and robots.txt allows `/api/es/documents/` [1][3]. The API code is public on GitHub (ISOF-ITD/sagendatabas_es_api) [3]. The old garm.isof.se path is gone. The Folke info page states no licence. Licence is a per-record field: 15 of 50 sampled published weather records say CC BY 2.5 SE, and the rest are blank [2][5].

**Size.** "väderleksmärken" matches 735 records, 137 of them transcribed (re-checked by the lead) [1]. The union of the core weather terms (väderleksmärke(n), väderlek, väderspådom(ar), märkesdag(ar)) gives **2,175 records, 306 transcribed, and 257 distinct text records** [1]. Bare "väder" adds 112 more weather-titled records (about 340 sayings, lower confidence). A hand count of 20 transcribed records found 63 sayings, a mean of 3.15 and a range of 1–7 [5][6][7][8]. Hence **about 800–1,150 sayings as clean text now** (medium-low confidence). The material is heavily western: Västergötland 478, Värmland 412, Bohuslän 345, Halland 304 and Dalsland 197 records, against 8 for Uppland [1].

**Scan-only.** There are 138 untranscribed single-page forms (about 400 sayings) and 1,739 whole-volume accession rows (27,292 pages, 21 transcribed; the weather share of these is unknown). There are also **167 Uppsala (ULMA) answers to questionnaire Frgl 4, *Himlavalvet och väderleken*** (1927–1960s; 2 transcribed), which are multi-page [9]. Both scans the assistant opened were handwritten [4][9]. Page images are public JPEGs (example [4], HTTP 200, re-checked by the lead), and there is no IIIF (standard image-delivery API). Volunteers can transcribe through "Skriv av" at sok.folke.isof.se/transcribe [2]; whether that needs a login was not checked.

**Samples** (verbatim, transcribed records):
- "Om katten eller hunden går å äter gräs så blir det regn. Det slår inte fel." (ifgh03823_202168_27, Dalby sn, Värmland, 1936) [5]
- "Det är rent av ett ordstäv: - Västan tvättar, och han blir aldrig trött." / "5. Regn på Bönasöndag bådar ett gott "gröaår"." (ifgh02802_199843_33, Stråvalla sn, Halland, 1932, CC BY 2.5 SE) [6]
- "Om stubben bär hatt Andersmässenatt, då skulle vintern vara till vårfrudagen." (record 54872, Kinna sn, Västergötland, 1934; a printed excerpt, Ahlberger 1988, held in Folke) [7]
- "Regnar det på Tekla, så blir det en regnperiod." (vff01707_196851_29, Längelanda sn, Bohuslän, 1928, CC BY 2.5 SE) [8]

## 2. Nordiska museet: questionnaire answers

**Access.** The answers to the museum's questionnaires, 1926–1988, are a Korp corpus at Språkbanken: `FRAGELISTOR`, 57.6 M tokens, CC BY 4.0, DOI 10.23695/4WTF-AP88. The lead confirmed the corpus and its licence on Språkbanken's resource page [10][11]. Every hit carries its questionnaire id, year, page and document id [12]. The text comes from 1980s typed transcripts that were OCR-scanned. It is readable, with some noise ("nfrumäss" for Vårfrumäss), and the corpus notes say to check it against the originals [12]. This note has low confidence: it was not confirmed on Nordiska museet's page. The API is slow and returned server errors (502) twice in the lead's check, so a harvest needs retries and URL-encoded queries.

**Size.** NM 72 *Kalendern och dess märkesdagar* (1943) has 147 answers and 266,843 tokens [12]. Questionnaires with many weather-word hits: NM 212 *Vi och naturen* (281 hits), NM 27 *Sådd och sättning* (198), NM 28 *Skörd* (188), NM 41 (162), NM 21 (98) and NM 8 *Jordbruk* (93), plus ULMA 25 and ULMA M150 [12]. These counts come from the assistant's Korp queries; the lead could not re-run them because of the 502s. No questionnaire titled on weather signs was found.

**Beyond Korp.** Nordiska museet's Digitalt arkiv has over 460 questionnaires and over 50,000 answers. The NM series alone runs to 248,153 pages [13][14]. Scans of originals added in autumn 2025 are not in Korp. Scripted access needs a session cookie, and the archive's licence text did not render. DigitaltMuseum, *Fataburen* and the KulturNav API were **not checked**.

**Samples** (Korp, verbatim with tokenizer spacing):
- "Om solen hägrar : neråt blir det regn , oppåt dålig väder ." (Nm_072, doc 1-2, p. 65) [12]
- "Spärrar kattorna ut klorna och reser sig opp på bakbenen Och rifver .på en vägg en dörrpost , eller ett träd , blir det storm ." (Nm_072, doc 1-1, p. 103) [12]
- "Så många dagar det är dimma i Advent , så många dagar blir det regn före midsommar." (Nm_008, doc 3-2, p. 159) [12]
- "om göken gal från trädkronan , blir det vackert väder , och om han gal från gärdesgården blir det regn innan kvällen" (Nm_008, doc 4-1, p. 22) [12]

## 3. Older printed proverb collections and folklore books

**Finding:** general proverb collections are about 1% weather. Ordspråksboken 1865 (3,160 proverbs) has about 30 entries that mention weather, about 12 of them real weather lore [16]. Rhodin 1807 has about 6–8 [17]. Ström 1926 (about 7,000 proverbs, arranged by subject) has about 30–40 across "Om tid och årstid", "Om sol, måne och stjärnor" and "Väder och vind" (pp. 302–306, 315–319, 336), and Litteraturbanken's PDF text layer is usable [21]. Folklore books with a folk-belief chapter yield more per page. **Wigström 1880** is proofread on Runeberg, and scans 0135–0136 alone hold 15–18 weather signs and märkesdag rules [15]. **Wigström 1881** (IA, fair OCR) has about 15–25, on printed pp. 134–135, 155, 162–163, 274 and 285 [18]. Hyltén-Cavallius tells his weather beliefs as prose, not as sayings [19]. Henriksson 1889 has about 5–10 [25], and Tellander 1891 has weather-dense pages that were not counted [26].

**Grubb.** *Penu proverbiale* (1665; catalogued as Grubbe, Christofer Larsson) is a Litteraturbanken facsimile only. It has 915 pages in fraktur, no OCR text, and **no subject index**. The entries run A–Ö by headword, so the weather proverbs sit under headwords such as R (Regn) on images 697–721, S on 721–805 and W (Wäder) on 856–900 (image number = printed page + 16) [20]. Its weather count is unknown. A pilot re-OCR of the R section would measure it.

**Name corrections (Libris).** "Granlund" is Victor Granlund, *Svenska folket i sina ordspråk* (1870), a lecture; it was not found digitised (IA and Litteraturbanken checked, KB and Google Books not) [22]. "Holm" is Pelle Holm, *Ordspråk och talesätt* (1964), in copyright and print only [23]. Wahlund's Grubb selection (1968) is print only [24]. Ström 1926 is public domain (he died in 1948) and is on Litteraturbanken [21].

**Samples:**
- "Regnar det Sjusofvaredag, blir det regn hela sju veckor derefter" (Wigström 1880, Runeberg scan 0135) [15]
- "«Aftonrodnad har intet att sätta; men morgonrodnad ger en våter hätta»" (Wigström 1880, scan 0135) [15]
- "En mulen morgon gör en klar dag." (Ordspråksboken 1865, p. 31) [16]
- "Östanwäder och qwinnoträta börjas med storm och slutas med wäta." (Rhodin 1807, Gutenberg #56567, line 6123) [17]
- "Grön jul gör vit påsk." / "När april blåser i sitt horn, blir ymnigt hö och vackert korn." (Ström 1926, pp. 305–306) [21]
- "När orren spelar starkt om efterhösten, väntar han vått väder." (Wigström 1881, p. 135, raw OCR) [18]

## 4. Almanacs, dialect series, finders, Finland-Swedish and modern sources

**Almanacs: thin and mostly scan-only.** No digitised runs of Swedish almanacs were found on Internet Archive. Litteraturbanken has Herlitz's *Calendarium … och Lille Prognosticon* (1628, 32 pp., fraktur, scan only) [29], along with Forsius 1617, a 1784 perpetual almanac and runstav guides (these were listed, not opened). The University of Helsinki has PDF scans of about 11 Swedish-language Åbo almanacs, 1660–1727. Each holds the cover and the 12 calendar chapters; whether the calendar chapters carry sayings was not checked [30]. Its Swedish-almanac archive for 1198–1805 holds name lists and bibliographies, not scans [31]. SAOB quotes Tammelin's *Almanach* 1724, p. 32, on "De gamlas märkedagar", so almanacs of the 1720s printed märkesdag lore [37]. digi.kansalliskirjasto.fi and Finna block scripts.

**Dialect and folklore series: little found.** The two *Svenska landsmål* volumes checked on IA (1878–c.1895 and 1904) have no weather sayings [38]. No digitised copies of *Folkminnen och folktankar* or *Svenska folkminnen* were found on IA; DiVA and KB were not checked. Rietz's *Svenskt dialektlexikon* is on Runeberg (`dialektl`) and works as a finder only [32].

**Finders.** SAOB gives dated, sourced quotations, but few: 2 for *väderleksmärke* and 6 for *märkesdag* [36][37]. It is good for dating a saying already found, not for harvesting. OFMS (kaino.kotus.fi/fo) answers scripts with 403 [39].

**Finland-Swedish sources: need a human.** sls.finna.fi and folkdiktning.sls.fi block scripts or are JavaScript-only apps [40][41]. The best lead is the SLS archive collection **SLS 670 "Väderlekstydor, folktro om naturen" (1953)**. Its title comes from a search snippet only; the record page itself was blocked [40].

**Modern compilations, noted as such.** SMHI's Bondepraktikan page lists 31 sayings by month. It cites *Antiqvarisk tidskrift* 1884–85 without naming the author; that volume's article is Hildebrandsson 1883, so the page is derivative [33][34]. sv.wikiquote's "Svenska ordspråk" draws on Ordspråksboken 1865 and has about 10 real weather signs [35]. An SPF Blekinge club talk PDF (2020) is small and was not extracted [42].

## Cross-dimension insights

- **The best material is 20th-century fieldwork, not old books.** ISOF and Nordiska museet both hold correspondent answers from 1927–1943, recorded parish by parish. The printed books give a handful each. For "many sayings", the archives matter far more than the bibliography.
- **The two archives cover different parts of Sweden.** ISOF's transcribed weather material is almost entirely western Sweden (IFGH/VFF Göteborg) [1]. Nordiska museet's correspondents cover the whole country [12][13]. Uppsala's ULMA weather questionnaire (Frgl 4) is the main eastern and northern material, and it is still handwritten scans [9].
- **The derivative trap.** SMHI copies Hildebrandsson 1883 and Wikiquote copies Ordspråksboken 1865 [33][34][35]. Counting them as separate sources would inflate the totals.
- **Märkesdag sayings recur everywhere** (sjusovare, Anders, Kyndelsmäss, Vårfrudag). This is good for the dated-saying layer: one saying gets many attestations with places and years. It also means the distinct-saying count will be well below the summed record counts.

## Recommendations

1. **Story 3.1 (Swedish sayings): harvest Korp FRAGELISTOR, starting with NM 72, then the agricultural lists.** Use saying patterns ("blir det", "betyder", "bådar", "tecken på") and märkesdag names. Keep questionnaire, document and page with each hit. Basis: existence and licence verified [10][11]; NM 72 size and density from one assistant only (low confidence for the saying count).
2. **Story 3.1: harvest ISOF Folke transcribed records through the API.** About one call per term, then split each record into sayings. Keep parish, year and record id. Basis: counts verified by the lead [1]; the yield of 3.15 sayings per record comes from a 20-record sample (medium).
3. **Then the proofread printed books:** Wigström 1880 (Runeberg), Ström 1926 (Litteraturbanken text layer), Ordspråksboken 1865, Rhodin 1807, then Wigström 1881 (IA OCR). Together about 100–170 sayings, about half a day of work (medium).
4. **OCR candidates, for the owner to decide:** a Grubb R-section pilot (fraktur, about 25 pages) and Herlitz 1628 (32 pages), plus the proverb and year-cycle pages of Berg 1846 and Grip 1917, whose Litteraturbanken PDFs have no text layer [27][28]. Handwritten ISOF forms and ULMA Frgl 4 need a quality test before any bulk run, and the tool has no source kind for ISOF JPEGs (see summary.md).
5. **Do not mine** SMHI or Wikiquote as sources (they are derivative), SAOB (attestation only) or Svenska landsmål (nothing found).

## Open questions

- **How many sayings are in NM 72, and how many in the whole corpus?** This needs a pattern harvest over Korp, which the 502s make slow. Settle it during the story 3.1 harvest.
- **Is there a Nordiska museet questionnaire on weather signs?** Not found. Check the question texts on dokument.nordiskamuseet.se in a browser.
- **ULMA Frgl 4 yield and handwriting legibility.** Test with a sample of 3 answers by hand or with Gemini.
- **SLS 670 size and digitisation; OFMS example sentences; FSF folk-belief volume.** These need a human browser.
- **Granlund 1870 on KB or Google Books**, and *Folkminnen och folktankar* on DiVA or KB: not checked. Säve, Djurklou and Ström 1929 (on Litteraturbanken, OCR, not checked for weather) were not reached either [43].
- **Do the almanac calendar chapters carry sayings?** Open one Helsinki PDF, e.g. Tammelin 1700, and Herlitz 1628.
- **Folke phrase search.** The API README documents phrase search, but in an early round of this sweep phrase queries seemed to be ignored. This wasn't tested further.

## Source appendix

| # | claim/finding it supports | publisher | pub date | accessed | confidence |
|---|---|---|---|---|---|
| [1] | Folke API counts and union of weather records; archive and province breakdown | [ISOF, Folke API](https://ull.isof.se/folkeservice/api/es/count/?search=v%C3%A4derleksm%C3%A4rken) | index 2026-02-09 | 2026-12-24 | high |
| [2] | Folke info page: crowd transcription, no stated licence | [ISOF](https://www.isof.se/arkiv-och-insamling/digitala-arkivtjanster/folke) | n.d. | 2026-12-24 | high |
| [3] | API parameters, paging, phrase search documented | [ISOF-ITD on GitHub](https://raw.githubusercontent.com/ISOF-ITD/sagendatabas_es_api/master/README.md) | 2026-10 | 2026-12-24 | high |
| [4] | Scan pages are public handwritten JPEGs | [ISOF](https://www4.isof.se/Folkminnen/Svenska_sagor_filer/uppteckningar/ifgh_03800-03899/ifgh03823_0027.jpg) | 1936 | 2026-12-24 | high |
| [5] | Sample record, Dalby 1936 | [ISOF, record ifgh03823_202168_27](https://ull.isof.se/folkeservice/api/es/document/ifgh03823_202168_27/) | 1936 | 2026-12-24 | high |
| [6] | Sample record, Stråvalla 1932, CC BY 2.5 SE | [ISOF, record ifgh02802_199843_33](https://sok.folke.isof.se/records/ifgh02802_199843_33) | 1932 | 2026-12-24 | high |
| [7] | Sample record, Kinna 1934 | [ISOF, record 54872](https://ull.isof.se/folkeservice/api/es/document/54872/) | 1934 | 2026-12-24 | high |
| [8] | Sample record, Längelanda 1928 | [ISOF, record vff01707_196851_29](https://ull.isof.se/folkeservice/api/es/document/vff01707_196851_29/) | 1928 | 2026-12-24 | high |
| [9] | ULMA Frgl 4 *Himlavalvet och väderleken*, 167 answers, handwritten | [ISOF, record 29651_9066](https://ull.isof.se/folkeservice/api/es/document/29651_9066/) | 1973 | 2026-12-24 | medium |
| [10] | FRAGELISTOR corpus: Nordiska museet 1926–1988, CC BY 4.0, Korp | [Språkbanken Text](https://spraakbanken.gu.se/en/resources/fragelistor) | 2022-11 | 2026-12-24 | high |
| [11] | Dataset DOI 10.23695/4WTF-AP88 | [researchdata.se](https://researchdata.se/en/catalogue/dataset/doi-10-23695-4wtf-ap88) | 2024 | 2026-12-24 | high |
| [12] | Korp structure, NM 72 size, weather-word counts, sample sayings | [Språkbanken, Korp API](https://ws.spraakbanken.gu.se/ws/korp/v8/corpus_info?corpus=FRAGELISTOR) | n.d. | 2026-12-24 | medium |
| [13] | Over 460 lists, over 50,000 answers, 248,153 pages | [Nordiska museet](https://dokument.nordiskamuseet.se/fragelistornm) | n.d. | 2026-12-24 | high |
| [14] | Digitalt arkiv, about 565,000 documents | [Nordiska museet](https://www.nordiskamuseet.se/digitalt-arkiv/) | n.d. | 2026-12-24 | high |
| [15] | Wigström 1880, proofread, weather block on scans 0135–0136 | [Project Runeberg](https://runeberg.org/wefolkdikt/0135.html) | 1880 | 2026-12-24 | high |
| [16] | Ordspråksboken 1865: about 30 weather entries out of 3,160 | [Project Runeberg](https://runeberg.org/dsordspr/) | 1865 | 2026-12-24 | high |
| [17] | Rhodin 1807: about 6–8 weather sayings | [Project Gutenberg](https://www.gutenberg.org/cache/epub/56567/pg56567.txt) | 1807 (e-text 2018) | 2026-12-24 | high |
| [18] | Wigström 1881: weather pages and image offset | [Internet Archive](https://archive.org/details/folkdiktningvis00wigsgoog) | 1881 | 2026-12-24 | high |
| [19] | Hyltén-Cavallius: weather beliefs told as prose | [Internet Archive](https://archive.org/details/wrendochwirdar01hylt) | 1921 | 2026-12-24 | medium |
| [20] | Grubbe 1665: facsimile only, no subject index, A–Ö image ranges | [Litteraturbanken API](https://litteraturbanken.se/api/get_work_info?lbworkid=lb10176839) | 1665 | 2026-12-24 | high |
| [21] | Ström 1926: weather chapters, text layer, image = page + 7 | [Litteraturbanken API](https://litteraturbanken.se/api/get_work_info?lbworkid=lb1192030) | 1926 | 2026-12-24 | medium |
| [22] | Granlund 1870 catalogue record | [Libris](http://libris.kb.se/bib/2672541) | 1870 | 2026-12-24 | high |
| [23] | Holm 1964 catalogue record | [Libris](http://libris.kb.se/bib/8218149) | 1964 | 2026-12-24 | high |
| [24] | Wahlund 1968 catalogue record | [Libris](http://libris.kb.se/bib/869069) | 1968 | 2026-12-24 | high |
| [25] | Henriksson 1889: about 5–10 weather sayings | [Litteraturbanken API](https://litteraturbanken.se/api/get_work_info?lbworkid=lb1623277) | 1889 | 2026-12-24 | medium |
| [26] | Tellander 1891: weather-dense pages, not counted | [Litteraturbanken API](https://litteraturbanken.se/api/get_work_info?lbworkid=lb1620805) | 1891 | 2026-12-24 | low |
| [27] | Berg 1846: proverbs on pp. 237–256, no text layer | [Litteraturbanken API](https://litteraturbanken.se/api/get_work_info?lbworkid=lb11477572) | 1846 | 2026-12-24 | medium |
| [28] | Grip 1917: year-cycle and proverb pages, no text layer | [Litteraturbanken API](https://litteraturbanken.se/api/get_work_info?lbworkid=lb1180356) | 1917 | 2026-12-24 | medium |
| [29] | Herlitz 1628 almanac with Prognosticon | [Litteraturbanken API](https://litteraturbanken.se/api/get_work_info?lbworkid=lb2516041) | 1628 | 2026-12-24 | medium |
| [30] | Åbo almanac PDFs, 1660–1727 | [University of Helsinki](https://almanakka.helsinki.fi/en/archive/supplementary-archival-material/finnish-swedish-language-almanacs-1623-1727) | n.d. | 2026-12-24 | high |
| [31] | Helsinki Swedish-almanac archive: lists and bibliographies only | [University of Helsinki](https://almanakka.helsinki.fi/en/archive/swedish-imperial-almanacs-1198-1805) | n.d. | 2026-12-24 | high |
| [32] | Rietz *Svenskt dialektlexikon* | [Project Runeberg](https://runeberg.org/dialektl/) | 1862–67 | 2026-12-24 | high |
| [33] | SMHI Bondepraktikan page, 31 sayings by month, cites *Antiqvarisk tidskrift* 1884–85 | [SMHI](https://www.smhi.se/kunskapsbanken/meteorologi/kuriosa-om-vader/bondepraktikan) | n.d. | 2026-12-24 | high |
| [34] | *Antiqvarisk tidskrift* 7:2 is Hildebrandsson 1883 | [Internet Archive](https://archive.org/details/antiqvarisktidsk07kung) | 1884–85 | 2026-12-24 | high |
| [35] | Wikiquote list sourced to Ordspråksboken 1865 | [Wikiquote](https://sv.wikiquote.org/wiki/Svenska_ordspr%C3%A5k) | current | 2026-12-24 | high |
| [36] | SAOB *väderleksmärke*: 2 quotations | [Svenska Akademien](https://www.saob.se/artikel/?seek=v%C3%A4derleksm%C3%A4rke&pz=1) | n.d. | 2026-12-24 | high |
| [37] | SAOB *märkesdag*: 6 quotations, incl. Tammelin Alm. 1724 | [Svenska Akademien](https://www.saob.se/artikel/?seek=m%C3%A4rkesdag&pz=1) | n.d. | 2026-12-24 | high |
| [38] | *Svenska landsmål* vols 1–2: no sayings | [Internet Archive](https://archive.org/details/svenskalandsmlo00unkngoog) | 1878–c.1895 | 2026-12-24 | medium |
| [39] | OFMS blocks scripts (403) | [Kotus](https://kaino.kotus.fi/fo/) | n.d. | 2026-12-24 | high |
| [40] | SLS 670 title (snippet only), page blocked | [SLS, Finna](https://sls.finna.fi/Collection/sls.SLS+670?lng=en-gb) | 1953 | 2026-12-24 | low |
| [41] | FSF digital edition is a JS-only app | [SLS](https://folkdiktning.sls.fi/) | n.d. | 2026-12-24 | high |
| [42] | SPF Blekinge talk PDF | [SPF Seniorerna](https://www.spfseniorerna.se/globalassets/foreningar/ostra-blekinge/2020/manadsmote/vadermarken-o-markesdagar.pdf) | 2020 | 2026-12-24 | low |
| [43] | Ström 1929 *Svenska ordstäv*, OCR, not checked for weather | [Litteraturbanken API](https://litteraturbanken.se/api/get_work_info?lbworkid=lb1191999) | 1929 | 2026-12-24 | low |

## Staleness map

Computed with `recon_kit.py staleness` over the claim refs in the ledger. Windows: quantitative 18 months, gatekeeper-policy (licence/API) 6, access 12, text-quality 36, derivation 36. The dates count from 2026-12, when each live site was observed, not from when the source was published.

| claim | class | re-check by |
|---|---|---|
| [3] Folke API open, no key, paging | gatekeeper-policy | 2027-06-01 |
| [10] FRAGELISTOR CC BY 4.0 in Korp | gatekeeper-policy | 2027-06-01 |
| [4] ISOF scan images public JPEGs | access | 2027-12-01 |
| [20] Grubbe 1665 facsimile only, no OCR | access | 2027-12-01 |
| [1] Folke weather counts and clean-text yield | quantitative | 2028-06-01 |
| [9] 167 ULMA Frgl 4 answers | quantitative | 2028-06-01 |
| [12] NM 72 size and weather-word counts | quantitative | 2028-06-01 |
| [21] Ström 1926 weather count | quantitative | 2028-06-01 |
| [16] Proverb collections about 1% weather | quantitative | 2028-06-01 |
| [15] Wigström 1880 proofread on Runeberg | text-quality | 2029-12-01 |
| [33] SMHI page derives from Hildebrandsson | derivation | 2029-12-01 |

The earliest re-check is **2027-06-01**: the Folke API's openness and the Korp licence. Both matter only if the harvest has not been done by then.
