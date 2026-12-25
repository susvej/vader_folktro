---
topic: Swedish weather sayings source sweep
type: domain
decision: Which Swedish sayings sources to mine first (sayings per hour) and which need OCR or a human
preset: standard
created: 2026-12-24T15:40
---

- (decision) Plan approved by owner 2026-12-24: 4 dimensions (ISOF; Nordiska museet; printed proverb collections; almanacs+dialect series+finders+SLS+modern), breadth-first, 4 assistants, standard preset (2 rounds, ~8 sources/round), normal validation, folder name per owner instead of research-* pattern; 1.2 rows S1-S10 cited not re-searched; no sources.toml edits, no Gemini.
- (source) ISOF r1 digest (isof-r1-1.md): Folke UI + open JSON API ull.isof.se/folkeservice/api/es, GitHub ISOF-ITD/sagenkarta_rest_api, 7 sample records
- (event) Lead spot-check: Folke API count search=väderleksmärken returned 735 total, 137 with transcriptionstatus=published (re-queried by lead 2026-12-24) — matches digest.
- (source) Series r1 digest (series-r1-1.md): SMHI bondepraktikan page (derivative of Hildebrandsson 1883), Wikiquote Svenska ordspråk, Svenska landsmål IA vols, Wigström 1881 IA, SAOB tests, OFMS/SLS finna blocked (403), Helsinki almanac archive
- (event) Proverbs r1 digest (proverbs-r1-1.md): Ordspråksboken 1865 (runeberg dsordspr), Rhodin 1807 (Gutenberg 56567), Wigström 1880 (runeberg wefolkdikt), Wigström 1881 (IA folkdiktningvis00wigsgoog), Hyltén-Cavallius (IA wrendochwirdar01hylt), Grubbe 1665 (Litteraturbanken GrubbeCL/PenuProverbiale), Libris records for Ström 1926, Granlund 1870, Holm 1964, Wahlund 1968
- (event) Lead spot-check: runeberg.org/wefolkdikt/0135.html is marked 'proofread at least once' and carries märkesdag lore (St. Påls dag klart väder → rikt år; åska under Torsmånad → god gröda) — matches digest.
- (source) Proverbs r1 digest (proverbs-r1-1.md) source batch — re-logged as type source; the preceding 'event' line for this batch was mistyped by the lead.
- (source) ISOF r2 digest (isof-r2-1.md): 20-record yield sample, archive breakdown, ULMA Frgl 4 'Himlavalvet och väderleken' (167 answers), image URL pattern www4.isof.se, API repo ISOF-ITD/sagendatabas_es_api
- (event) Lead spot-check: ISOF image URL ifgh03823_0027.jpg returns HTTP 200; count search=Himlavalvet returns 222 (all archives, unfiltered) — consistent with digest's 167 ULMA Frgl 4 answers being a subset; not filtered further.
- (source) Nordiska r1 digest (nordiska-r1-1.md): Språkbanken Korp corpus FRAGELISTOR (NM questionnaire answers 1926-1988, CC BY 4.0, JSON API), Nordiska museet Digitalt arkiv dokument.nordiskamuseet.se; 10 verbatim samples
- (source) Printed r2 digest (printed-r2-1.md): Ström 1926 Litteraturbanken StrömF/SvenskarnaSinaOrdspråk, Wigström 1881 IA image positions, Grubbe 1665 A-Ö ranges, Helsinki almanac PDFs 1660-1727, Litteraturbanken Herlitz 1628 / Forsius 1617 / 1784 perpetual almanac, Rietz runeberg dialektl, Henriksson 1889, Tellander 1891
- (event) Lead spot-check: Korp API returned empty / 502 twice (flakiness confirmed); spraakbanken.gu.se/en/resources/fragelistor confirms corpus of Nordiska museet questionnaires 1926-1988, CC-BY-4.0, Korp access — corpus existence and licence verified independently of the digest; NM 72 counts remain digest-only.
- (claim) ref=[1] status=verified class=quantitative pub=2026-02 — Folke: väderleksmärken 735 records, 137 published (lead re-query matched)
- (claim) ref=[1] status=unverified class=quantitative pub=2026-02 — Folke core weather union 2,175 records, 306 published, 257 distinct text records; ~800-1,150 sayings as clean text (3.15/record, n=20)
- (claim) ref=[3] status=verified class=gatekeeper-policy pub=2026-10 — Folke ES API open, no key, size/from paging; robots allows /api/es/documents/ (README + lead count calls)
- (claim) ref=[4] status=verified class=access pub=2026-12 — ISOF scan images are public JPEGs (lead HEAD 200)
- (claim) ref=[9] status=unverified class=quantitative pub=2026-02 — 167 ULMA answers to Frgl 4 Himlavalvet och väderleken in Folke, 2 published (lead: search=Himlavalvet 222 all archives, consistent)
- (claim) ref=[10] status=verified class=gatekeeper-policy pub=2022-11 — FRAGELISTOR = Nordiska museet questionnaire answers 1926-1988, CC BY 4.0, Korp (confirmed by lead on Språkbanken resource page; also researchdata.se [11])
- (claim) ref=[12] status=unverified class=quantitative pub=2022-11 — NM 72 Kalendern och dess märkesdagar 1943: 147 answers, 266,843 tokens; weather words 3,705 hits across 196 lists; NM 72 several hundred to 1,000+ sayings (low)
- (claim) ref=[15] status=verified class=text-quality pub=2023-12 — Wigström 1880 Runeberg proofread; weather block scans 0135-0136 (lead opened 0135)
- (claim) ref=[21] status=unverified class=quantitative pub=2021-11 — Ström 1926 on Litteraturbanken, ~30-40 weather sayings pp. 302-306, 315-319, 336
- (claim) ref=[20] status=unverified class=access pub=2011-06 — Grubbe 1665 LB facsimile only, no subject register, not searchable
- (claim) ref=[33] status=verified class=derivation pub=2026-12 — SMHI Bondepraktikan page cites Hildebrandsson 1883 (Antiqvarisk tidskrift 7:2 [34]) — derivative
- (claim) ref=[16] status=unverified class=quantitative pub=2012-10 — General proverb collections ~1% weather: Ordspråksboken 1865 ~30/3,160; Rhodin ~6-8 [17]
- (event) Report assembled; citations check ok; staleness computed from observation date 2026-12 (live-site claims), earliest re-check 2027-06-01. Ref [1] carries two claims (count verified, yield estimate unverified); last status unverified wins — conservative.
- (event) Semantic citation check (fresh-context verifier, 14 citations): 12 supported; [13] PARTLY — no 'check transcripts against originals' warning on the page: removed from [13], kept as low-confidence assistant reading under [12]; [33] PARTLY — SMHI cites Antiqvarisk tidskrift 1884-85 without naming Hildebrandsson and lists by month: wording corrected (derivation still holds via [34]); [7] record 54872 is a printed excerpt (Ahlberger 1988): noted in text.
- (claim) ref=[33] status=verified class=derivation pub=2026-12 — SMHI page cites Antiqvarisk tidskrift 1884-85 (the volume = Hildebrandsson 1883 per [34]); author not named on SMHI page
- (event) Finalize: doc_standards applied (bmad-review structure: 10 changes applied, 2 preserve; prose: 20 edits applied); citations ok; HTML briefing not rendered (owner asked for summary.md; offered instead). Run complete.
- (decision) Owner 2026-12-24: yes to Korp + Folke harvest (done: harvest/folke 691 records, harvest/korp 10,764 sentences); yes to handwriting test (done by Claude on 4 pages, handwriting-test.md: legible; IFGH forms worth reading, ULMA Frgl 4 mostly dialect vocabulary); Herlitz 1628 dropped after reading page images (one-year astrological forecasts, no sayings); no published collation of ISOF forms or Frgl 4 found (af Klintberg 1996 via Arvastson, Rig).
- (decision) Owner 2026-12-24: harvest data belongs in corpus/ for spike 6; Folke and Korp moved; 8 host-text books added; Grubb pilot, Berg 1846 and Grip 1917 OCR'd with Gemini on the owner's 'OCR them if needed'; summary.md signed off.
- (event) IFGH forms read by Claude: 138 records, 348 sayings (341 after duplicate scans), 39 uncertain; one random saying checked exact against vff01799_0061.jpg. Gemini: Grubb R section ~0 weather lore, Berg 1-2, Grip ~15 with parishes.
