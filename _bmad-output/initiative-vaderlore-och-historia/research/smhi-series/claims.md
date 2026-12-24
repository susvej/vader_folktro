---
topic: SMHI long series (Uppsala 1722, Stockholm 1756) and regional precipitation series
type: technical
decision: Which SMHI long series and precipitation series to build on (FR-DAT-03, FR-TST-07), and whether licence A-01 holds (NFR-LIC-03)
preset: standard
created: 2026-12-23T17:39
---

- (decision) Plan approved via user's request: straightforward topology, inline (no researcher subagents), dimensions: D1 Uppsala series, D2 Stockholm series, D3 licence/attribution + A-01, D4 regional long daily precipitation; download samples to samples/; output folder fixed by user as research/smhi-series
- (decision) Plan gate not re-asked: the user's message carried scope and done criteria; ticket is hitl with owner sign-off at the end
- (source) D1 batch: SMHI Uppsala page, uppsala_tm_1722_2025.zip, celsius.met.uu.se, SMHI metobs API p2/p9
- (source) D2 batch: SMHI Stockholm page, Bolin collection + daily temp + SLP pages, CSV and SLP zip downloaded
- (source) D3 batch: SMHI villkor, FAQ, datapolicy, upphovsrätt page, CC BY 4.0 SE PDF, ODC-By summary
- (source) D4 batch: SMHI metobs parameter 5 station list and corrected-archive CSVs 97520/98210/98230; RMK 27 (1980)
- (claim) ref=[1] status=verified class=version pub=2026-11 — SMHI Uppsala zip uppsala_tm_1722_2025.zip: daily temperature 1722-01-12..2025-12-31, observed + urban-corrected columns, no gaps (verified by download)
- (claim) ref=[2] status=verified class=coverage pub=2026-01 — The SMHI Uppsala file holds no air pressure; FR-DAT-03 wording 'temperature and air pressure' is wrong for this file
- (claim) ref=[5] status=verified class=version pub=2020-01 — Bolin Stockholm daily mean temperature 1756-01-01..present (daily updates), raw/homo/adjust, ODC-By (verified by download, last 2026-12-22)
- (claim) ref=[6] status=verified class=coverage pub=2019-08 — Bolin Stockholm sub-daily SLP 1756-2012, hom and nonhom, ODC-By, not updated after 2012
- (claim) ref=[8] status=verified class=licence pub=2026-06 — SMHI open data is licensed Creative Commons Erkännande 4.0 SE (CC BY 4.0); copying, distribution, adaptations and commercial use are allowed; credit SMHI and state changes (SMHI terms + FAQ + data policy + licence PDF)
- (claim) ref=[8] status=verified class=attribution pub=2026-06 — SMHI prescribes no fixed credit sentence for open data; only 'ange SMHI som källa' plus 'ange om du har ändrat'
- (claim) ref=[1] status=unverified class=licence pub=2026-11 — The Uppsala zip (prepared by H. Bergström, UU) is covered by SMHI's CC BY 4.0 open-data terms; inferred from the smhi.se Data section + copyright page, not stated on the file or its page
- (claim) ref=[13] status=verified class=coverage pub=2026-12 — SMHI 97520 Uppsala daily precipitation 1836-01-01..present, gap-free in the corrected archive; the longest regional daily precipitation series available
- (claim) ref=[14] status=verified class=coverage pub=2026-12 — SMHI 98210 Stockholm daily precipitation 1859-01..2024-03, 1863 missing, station closed; 98230 does not continue precipitation
- (claim) ref=[15] status=unverified class=coverage pub=1980-08 — No digitised daily precipitation before 1836 is published for Stockholm (1785-) or Uppsala (1739-); only monthly analysis in RMK 27
- (assumption) Stockholm series in the brief = Bolin Centre 'Stockholm Historical Weather Observations' (SMHI links to it and hosts no download)
- (assumption) 'Usable' precipitation = daily, digitised, openly licensed, covering 27 July plus the following 7 weeks
- (decision) Staleness windows: version 12 mo, coverage 12 mo, licence 6 mo. The pack's 1-month versions bar is for software releases; these data files are re-issued yearly
- (event) Report assembled; citations check ok (17/17). Semantic citation check done by the lead against the fetched page text, not by a fresh subagent. HTML briefing and bmad-review polish skipped to keep the run lean (offer to the user)
- (decision) Owner decision 2026-12-23: the Uppsala zip is treated as covered by SMHI CC BY 4.0 (ref [1] licence claim accepted as an assumption, not verified)
- (decision) Owner decision 2026-12-23: assume no Uppsala daily pressure series from 1722 exists; Uppsala pressure is available only from 1961 (SMHI open data)
- (decision) Owner sign-off on the data sheet given in chat 2026-12-23 (ticket AC 4)
