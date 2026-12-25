---
topic: 'Content volume: weather sayings total and dated subset for 365 days'
type: domain
decision: 'A-03 verdict and fill-or-shrink for the 365-day schedule (7.2); owner priority: total weather sayings first'
preset: standard
created: 2026-12-24T16:49
---

- (decision) Plan approved 2026-12-24: per-source extractor fan-out (Sonnet, waves of ~6) over 19 corpus ids + online-only texts (Dunwoody, Lönnrot, Wander DTA, Adalberg Wikisource A-L, Jón Árnason, Ordspråksboken 1865, Rhodin 1807, Wigström 1880) + Swedish harvest (Folke, Korp, IFGH forms); lead merges, dates, groups at two levels (unique saying within language, motif across languages), counts, verdict.
- (decision) Owner priority (2026-12-24) overrides ticket framing: main count = all weather sayings; dated sayings are a subset; 365-day question answered from the dated subset as secondary result.
- (decision) Owner chose to include swedish-sayings-sources/harvest (Folke, Korp, IFGH forms) though not in original brief.
- (decision) Output folder fixed by owner: research/content-volume/ (not the slug pattern).
- (source) Imports 2026-12-24: Gutenberg #74916 Dunwoody 1883 and #65851 Lönnrot 1842 (pg*.txt); Wander DSL vols 1-5 plain text from DTA (download_txt, owner-approved cookie), cut to 237 weather/month/feast/animal headwords (filtered/wander*.f.txt); Adalberg pl.wikisource djvu/1-320 via MediaWiki API (298 pages), filtered to 55 weather-dense pages; Jón Árnason Íslenzkar þjóðsögur v2 IA orig_djvu.txt, weather section cut (arnason-v2-weather-section.txt).
- (source) Swedish corpus ids from swedish-sayings session (read-only): isof-folke-weather (394 records: core + weather-titled), korp-fragelistor-weather (1661 of 10764 sentences by broad saying pre-filter), isof-ifgh-forms (341 sayings, 7 duplicate scans dropped), wigstrom-1880/1881, tellander-1891, henriksson-1889, hylten-cavallius-1921, strom-1926, ordspraksboken-1865, rhodin-1807 (all page-filtered by Swedish weather-word density).
- (event) Slicing error: hildebrandsson-1883 markers are canvas numbers 107-214; slices relaunched with correct ranges. Only that source was affected in wave 1.
- (decision) Owner 2026-12-24: authorised sending DTA's 'verified=1' cookie to fetch Wander's 5 volumes (5 requests).
- (decision) Wander: extract only German (incl. dialect) numbered entries; skip Wander's foreign-language comparison lines (Frz., Engl., It. ...) to avoid duplicating Le Roux etc.
- (source) Extracted so far: hildebrandsson-1883 a/b/c (177+390+343 rows; pp.107-127 intro, catalogue p.128ff, pp.213-214 a different article), bondepraktikan-1892 (253 rows; märkesdag rhymes printed twice, pp.14-19 and 81-89), inwards-1898 a (617) and e (211; pp.223-256 bibliography/index/blank).
- (source) Event strand: 27 rows coded by lead from history-seeds/seed-sheet.md (17 signed-off confirmed/revised, rest deferred/reserve/unverified); 3 reserve events have no date in the sheet and are not counted as dated.
- (event) 2026-12-24 ~21:00: Claude 5-hour usage limit hit; 15 extractors stopped mid-run (partial outputs kept). Resumed in two waves after the 21:50 reset; dunwoody-1883-b had finished (866 rows, validated).
- (source) Extraction complete: 39 extractor runs + events; 18,411 rows, 0 validation problems; per-source attestation counts in counts.md and content-volume.md appendix [1]-[36]
- (decision) Grouping: text variant = fuzz.ratio>=84 (>=92 short) within language and same date; motif = gloss similarity within the same anchor (day/movable token_set>=88; month/season token_set>=85 + token_sort>=75; none token_sort>=88); unique saying = motif x language
- (decision) Recommendation: fill 365 days from sayings (exact day, then +-3 days, then month/season, then observable undated sign); shrink events strand to its 10 dated events
- (event) Image spot-check: Hildebrandsson 1883 canvas 153 (Sjusovare, p.47 no.22) exact; Reinsberg 1864 canvas 153 Medardus rhymes exact but printed page is 140, not host label 152. Merge now corrects Hildebrandsson labels (canvas-106) and flags Reinsberg's labels
- (assumption) Conventional feast dates used where the source names a feast without a date; regional variants noted per row
- (claim) status=verified class=count pub=2026-12 — 17,145 weather-saying attestations, 12,114 unique (upper bound 13,474), 2,645 unique Swedish
- (claim) status=verified class=count pub=2026-12 — fixed-day unique sayings cover 235/365 days (Swedish 119); 364 within +-3 days; only 7+ day gap 14-20 Dec
- (claim) ref=[36] status=verified class=verdict pub=2026-12 — A-03 refuted as written (events: 10 day-dated signed-off), confirmed for the sayings strand
