---
topic: Prior work testing traditional weather sayings
type: domain
decision: How far E3 collection and E4 testing can build on existing external verdicts; what goes on Källor page
preset: standard
created: 2026-12-23T17:40
---

- (decision) Plan approved 2026-12-23: breadth-first, 4 researchers (SV; DA/NO/FI; EN; DE+peer-reviewed), depth 2, ~8 sources/round, validation normal, red team off, output folder research/similar-work/ per user (overrides run_folder_pattern).
- (source) SV r1+r2: SMHI Kuriosa (10 articles), SVT 2017, TV4 2015, Hildebrandsson 1894 (Runeberg), sv.wikipedia Bondepraktikan; digests sv-r1-1, sv-r2-1
- (source) Nordic r1+r2: Yr 2016/2010, NRK 2023/2024, Klikk/Villmarksliv 2020, DMI 2009, TV2 2013, DR 2014, lex.dk, MTV Uutiset 2012; digests nordic-r1-1, nordic-r2-1
- (source) EN r1+r2: Met Office (Learn, 2017 PR, 2025 blog, archive), NOAA NCEI + Heritage, NRCC Cornell, Wisconsin Weather Stories, LoC (blocked), almanacs (snippet), Dunwoody, Inwards; digests en-r1-1, en-r2-1
- (source) DE/academic r1+r2: DWD TdT 2017/2019/2022, SRF 2016, wetterdienst.de 2024, Malberg (bibliographic), Matczak 2020, MeteoSwiss (JS-blocked), ZAMG (snippet); digests de-academic-r1-1, de-academic-r2-1
- (source) Verification: SMHI sitemap, Anders, Trettondag, Veckodag, SMHI copyright terms, Matczak abstract; digest verify-r1
- (claim) ref=[1] status=verified class=verdict pub=2026-12 — SMHI Kuriosa om väder has exactly 10 articles, 7 of which test a belief against station data
- (claim) ref=[2] status=verified class=verdict pub=2026-12 — SMHI: Anders slaskar/julen braskar unreliable (Norrköping-Sörby 1961–91: 11 match, 12 no, 8 unclear)
- (claim) ref=[3] status=verified class=verdict pub=2026-12 — SMHI: Trettondagsblida not supported (Jokkmokk Tmax 1961–2006)
- (claim) ref=[4] status=unverified class=verdict pub=2026-12 — SMHI: no weekday effect on sun or rain (Norrköping/Växjö/Umeå 1983–2005; Stockholm 1961–2012)
- (claim) ref=[5] status=verified class=licence pub=2025-04 — SMHI website text and photos are copyrighted; photos not free; quotes/facts allowed with källa: SMHI; only open data is CC BY 4.0
- (claim) ref=[6] status=verified class=verdict pub=2020-01 — Matczak et al. 2020 (WCAS, peer-reviewed): 28 Polish temperature proverbs, 20 stations 1951–2012, best up to 79%, declining over time
- (claim) ref=[7] status=unverified class=verdict pub=2017-07 — DWD states Siebenschläfer holds ~60–70% for early-July window (80% Munich, 68% Berlin), no data shown
- (claim) ref=[8] status=unverified class=verdict pub=2026-01 — NOAA NCEI: Punxsutawney Phil right ~30% (US Feb/Mar temps); read directly, single source
- (claim) ref=[9] status=unverified class=work-profile pub=1999-06 — Malberg, Bauernregeln aus meteorologischer Sicht (Springer) compares 400+ rules with observations; content unread
- (claim) ref=[10] status=unverified class=verdict pub=2026-12 — LoC Everyday Mysteries red sky verdict: page unreadable by tools (403); snippet only
- (claim) ref=[11] status=verified class=work-profile pub=2026-12 — No Nordic national weather service (DMI, MET, FMI) publishes an official data-based verdict on a traditional saying (absence after 2 rounds; DMI 2009 page is explicitly humorous)
- (claim) ref=[12] status=verified class=work-profile pub=2026-12 — No data-based external verdict found for any single Swedish märkesdag rule (Sjusovardagen 27 Jul, Kyndelsmäss etc.)
- (assumption) Tier proposals follow the source category of who stands behind the work (FR-TST-02 definitions); the strength of each individual verdict is carried separately in the basis column (data/citation/assertion).
- (assumption) Spikes 1.2–1.4 = epic tickets id 2 (SV/EN editions), 3 (other languages), 4 (SMHI series & precipitation).
- (event) Output folder overrides run_folder_pattern per user; main report file named similar-work.md
- (claim) ref=[13] status=unverified class=verdict pub=2026-12 — Swedish Sjusovardagen is in July (27 Jul; SMHI lists it among July rules) while DK Syvsoverdag/DE Siebenschläfer are 27 June; foreign verdicts do not transfer
- (event) Synthesis complete: survey-table.md, verdict-table.md, leads.md, summary.md, similar-work.md written 2026-12-23
- (claim) ref=[10] status=unverified class=verdict pub=2026-12 — LoC Everyday Mysteries: red sky has a scientific basis and holds within limits (search summary of correct URL under /categories/)
- (claim) ref=[13] status=overturned class=verdict pub=2026-12 — Day-name/date point withdrawn at builder's request: day names are irrelevant to weather
- (claim) ref=[10] status=verified class=verdict pub=2024-06 — LoC Everyday Mysteries (Science Reference Section, pub 2019-11-19, upd 2024-06-04): red sky true within limits; physical explanation, no data; read from page text supplied by builder
- (decision) 2026-12-23 builder asked to follow up the LoC page's reading list: round 3 with 2 researchers (books; websites)
- (source) Round 3: Garriott 1903, Whitman 1948, Spencer NWS/NCDC, NOAA GML red sky, SciAm/Sienkiewicz, AOPA, BoM blog, Almanac; 8 LoC-listed books profiled (mostly loan-only); wxdude unreachable; digests loc-books-r3-1, loc-web-r3-1
- (claim) ref=[26] status=unverified class=verdict pub=1903-01 — Garriott/US Weather Bureau 1903 rejects long-range, moon, animal, saints'-day lore; supports physical signs; no statistics
- (claim) ref=[27] status=unverified class=verdict pub=1948-01 — Whitman 1948 jury: 153 proverbs vs physical principles, 87 true / 23 false / 17 undecided / 26 n.a.
- (claim) ref=[28] status=unverified class=verdict pub=2005-01 — Spencer NWS (1954, NCDC 2005): Groundhog and St Swithin no basis; wind sayings location-dependent
- (claim) ref=[29] status=unverified class=verdict pub=2026-12 — NOAA GML: red sky valid only in westerlies 30–60°
- (source) Round 4: Garriott 1903 second half (full), Humphreys 1911 PSM article (full, Wikisource); Humphreys 1923/1934 book loan-only; digest humphreys-garriott-r4-1
- (claim) ref=[30] status=unverified class=verdict pub=1911-05 — Humphreys 1911 justifies red/grey sky, halo, corona, twinkling, mackerel sky by physics; rejects moon (records), groundhog and saints' days
- (claim) ref=[26] status=unverified class=verdict pub=1903-01 — Garriott read in full: no red-sky verdict, no conclusion; ~130 station entries are instrument/cloud signs with rough observer tallies (no n)
- (decision) Owner sign-off given in chat 2026-12-23; summary.md status set to signed-off
