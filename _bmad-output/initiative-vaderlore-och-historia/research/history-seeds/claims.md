---
topic: 'Weather that changed history: verification of history seeds'
type: domain
decision: Which history seeds story 2 (E6) writes up, with date precision, evidence type, climate context and first-hand sources
preset: standard
created: 2026-12-23T22:49
---

- (decision) Plan approved 2026-12-23: breadth-first, 4 researchers (Belts+frost; Armfeldt+storm/fog; famine+LIA; D-Day+non-Nordic fallbacks), depth 2, ~8 sources/round, validation normal, red team off, output folder research/history-seeds/ per user (overrides run_folder_pattern).
- (source) Belts+frost r1: Neumann 1978 (abs), Bengtsson 2017, videnskab.dk, lex.dk Dahlbergh, Wikipedia, Kulturportal Lund; digest belts-frost-r1-1
- (source) Armfeldt+storm/fog r1: SNL Trøndelag, Wikipedia (Death March, Kronan, Lützen), lex.dk Lützen, Kalmar läns museum, Jamtli (snip); digest armfeldt-storm-fog-r1-1
- (source) Famine+LIA r1: SMHI x3, SCB 2013, Huhtamaa 2022, Jostedalsbreen park, Voutilainen/Gjerde (abs); digest famine-lia-r1-1
- (source) D-Day+fallbacks r1: Met Office archive+blog, ECMWF 2014, RMetS, Sweeney 2014, Irish Times, SNL Petterssen, CRU RP6, Woodruff; digest dday-fallbacks-r1-1
- (source) Verify r2: SNL, KB Svenska tidningar, VRAK, Forsberg 2023, BiSOS A, Kulturportal Lund, Moberg/Bolin, Luterbacher 2004/2000, CP 2024, Anusik 2020; digests verify-r2-1, verify-r2-2
- (claim) ref=[2] status=verified class=weather-role pub=2017-09 — 1658: army island-hopped via Langeland–Lolland–Falster, not across open Great Belt; ice ≥ ~20 cm needed (Bengtsson; videnskab.dk agrees on route)
- (claim) ref=[4] status=verified class=legend pub=2026-12 — Dahlbergh's decisive role rests on his own writings; doubted (lex.dk signed; historiography via Wikipedia)
- (claim) ref=[5] status=unverified class=date pub=2026-12 — Belts dates Julian: Little Belt 30 Jan 1658 J = 9 Feb G; Roskilde 26 Feb J = 8 Mar G
- (claim) ref=[8] status=disputed class=date pub=2025-10 — Armfeldt snowstorm began 11 Jan 1719 (SNL) vs 12 Jan G (Wikipedia [9])
- (claim) ref=[8] status=disputed class=weather-role pub=2025-10 — Armfeldt toll ~3,000 (retreat) vs 4,273 (campaign incl. ~900 later), both in SNL
- (claim) ref=[12] status=verified class=weather-role pub=2026-09 — May 1867 coldest May at all 27 Swedish stations; Uppsala −11.8 °C 13 May; Torne ice break-up 9 Jun latest since 1693
- (claim) ref=[13] status=verified class=legend pub=2024-11 — 1867 cold regional (E Norrland/Svealand); weather trigger, poverty/relief decided deaths (Voutilainen [16] agrees for Finland)
- (claim) ref=[17] status=unverified class=legend pub=2023-01 — Famine emigration effect larger than mortality but emigrants mainly from south; no 1867–69 counts retrieved
- (claim) ref=[23] status=verified class=weather-role pub=2014-06 — D-Day: reanalysis shows real storm 5 Jun, marginal 6 Jun; postponement justified (Met Office [21] agrees)
- (claim) ref=[25] status=disputed class=date pub=2014-01 — Blacksod report 4 Jun by keeper (Sweeney) vs 3 Jun by Maureen Flavin (Met Office [22], Irish press)
- (claim) ref=[30] status=unverified class=date pub=2026-12 — Kvarken crossing: Umeå taken 22 Mar 1809 G = 10 Mar J; sources conflict 1–2 days
- (claim) ref=[2] status=unverified class=weather-role pub=2017-09 — Winter 1808/09 among most severe in Stockholm series (Bengtsson only; checkable via Bolin data [31])
- (claim) ref=[32] status=unverified class=climate-context pub=2004-03 — 1708/09 coldest European winter since 1500 (Luterbacher 2004, snip); contested by 1739/40 [34]
- (claim) ref=[37] status=unverified class=weather-role pub=2012-11 — Lützen: Gustav II Adolf separated in fog and shot (lex.dk signed); no T1 read
- (claim) ref=[42] status=verified class=weather-role pub=2026-12 — Kronan: museums attribute loss to turn under sail with gunports open, no wind mentioned (VRAK, Kalmar läns museum)
- (claim) ref=[43] status=verified class=climate-context pub=2022-09 — Finland 1601 ~−2.7 °C JJA, no tithes; 1695 ~−1.8 °C, harvest −56 %, >1/4 population died; LIA overlap (Huhtamaa 2022)
- (claim) ref=[46] status=unverified class=date pub=2023-11 — Jostedalsbreen onset ~1710 rests on unchecked records; chronology revised (Gjerde 2023, abs)
- (claim) ref=[20] status=verified class=rights pub=2026-12 — KB Svenska tidningar: papers >100 years free to read anywhere; scan reuse licence on separate page, unread
- (assumption) Verdict 'deferred' added beyond confirmed/revised/dropped for reserve examples (Lund 1676, Armada); user may fold into dropped
- (assumption) Tier proposals follow who stands behind the source; Met Office blog proposed T1 (national weather service) consistent with SMHI blog in RT-01; videnskab.dk T3 as journalism despite named experts
- (assumption) Luterbacher 2004/2000 links omitted: no URL retrieved this run; not inserted from memory
- (event) Report, seed-sheet.md and summary.md written; citations check ok (51 markers, 51 rows)
- (event) Semantic citation check: 6 issues (attribution [11], [13]/[14] split, 1868 drought framing, [36] read status, [2] Granrot attribution, [22] tier) corrected; staleness map added; HTML briefing and doc_standards review not run (offered to user)
- (decision) Deepen approved 2026-12-24 (user: history is not only battles): new dimension non-military weather events; 3 researchers (disasters/extremes; hunger/volcanic years; exploration/culture/science), depth 2, validation normal; same columns and rules; story-2 list to be updated
- (source) Non-military r1 disasters: SMHI (Backafloden, Gudrun, records, Gävle, Västmanland), lex.dk Theilgaard, Lund Univ, Bork NHESS (abs), Skogsstyrelsen, SGI, MET Norway, SR; digest nonmil-disasters-r1-1
- (source) Non-military r1 hunger/volcanic: Wieners & Hálfdanarson 2024, Leijonhufvud & Retsö 2021, Skoglund 2022, Collet preprint, Dribe et al. 2015; digest nonmil-hunger-volcanic-r1-1
- (source) Non-military r1 exploration/culture: Lantz 2019, Etling 2017 (abs), Grenna, Olympedia, Uppsala Univ, SMHI Uppsala series, Runeberg Vega, DN; digest nonmil-exploration-culture-r1-1
- (source) Non-military r2 verify: SMHI records, Skogsstyrelsen, celsius.met.uu.se, AIMS, Svalbard Museum, SNL Andrée, Hallin 2021 Water; digest nonmil-verify-r2-1
- (claim) ref=[55] status=verified class=weather-role pub=2021-06 — Backafloden 13 Nov 1872: Ystad ~2.0 m, Falsterbo ~2.4 m; ~300 dead total (SMHI [52], Lund [54] agree on total)
- (claim) ref=[55] status=disputed class=weather-role pub=2021-06 — 1872 death toll: ≥23 Sweden / ~300 total vs ~100 land + ≥250 seafarers Denmark alone (lex.dk [53])
- (claim) ref=[58] status=verified class=weather-role pub=2026-12 — Gudrun 2005 max gust 42.4 m/s at Hanö (not Sturup = 1983); SMHI [57] agrees
- (claim) ref=[59] status=verified class=weather-role pub=2006-01 — Gudrun felled ~75 million m³ forest (Skogsstyrelsen; SMHI agrees, some texts 70)
- (claim) ref=[60] status=unverified class=weather-role pub=2026-12 — Gävle 4–7 Dec 1998: snow depth 1→131 cm, ~107 mm; city cut off 6 Dec
- (claim) ref=[65] status=verified class=weather-role pub=2024-09 — Iceland 1783–86: ~49,600→~40,400; ~8,000 excess deaths 1784–85; hunger/disease via livestock; weather compounding
- (claim) ref=[66] status=verified class=climate-context pub=2021-08 — S Scandinavian drought 1780–83 predates Laki; 1771–76 drought period, Stockholm summers ~1 °C above 1756–1816 mean
- (claim) ref=[68] status=unverified class=weather-role pub=2015-01 — 1771–73: dry summer + harvest rain 1771, rye +35 %, mortality ~2× in 1773, ~half dysentery (Lund working paper)
- (claim) ref=[70] status=verified class=weather-role pub=2019-11 — Andrée 1897 came down from gas loss + moisture/ice on envelope; landed 14 Jul 82°56′N (Svalbard Museum [71] agrees)
- (claim) ref=[78] status=disputed class=date pub=2022-01 — Uppsala series started 12 Jan 1722 under Burman with Celsius; day and calendar unconfirmed by second source ([80] confirms Burman, year only)
- (claim) ref=[75] status=unverified class=weather-role pub=2026-12 — 1912 marathon: 32 °C 'unconfirmed'; 34/68 DNF; Lázaro cause of death contested
- (event) Deepen merged: section 7 (non-military), seed-sheet table, summary list extended to 17 seeds; citations check ok (81/81)
- (event) Section 7 citation check: 19 items (Bork→MUSTOK snippet, reference-flood attribution, [62] gloss, Lázaro causes, read statuses [72][73][77][58][74], Gävle wording, Laki month, Uppsala calendar attribution, [75] tier conflict) corrected
- (decision) Owner sign-off given in chat 2026-12-24: all proposed tiers confirmed, 17-seed list for story 2 accepted; summary.md status set to signed-off
