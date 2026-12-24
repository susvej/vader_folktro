---
title: 'Domain research: which history seeds hold up, and on what sources (RT-10)'
type: domain
topic: 'Weather that changed history: verification of history seeds'
decision: 'Which history seeds story 2 (E6) writes up, with date precision, evidence type, climate context and first-hand sources'
ticket: spike-which-history-seeds-hold-up-and-on-what-sources (id 1)
source: native run (6 researcher digests in digests/)
status: complete
preset: standard
validation: normal
created: '2026-12-23'
updated: '2026-12-24'
---

# Which history seeds hold up, and on what sources?

**The decision this serves:** which history seeds story 2 writes up. For each seed it also fixes:
- the date and its precision (FR-HIS-02);
- the evidence type (FR-HIS-06);
- climate context, only where a source supports it (FR-HIS-03);
- first-hand sources to store as attestations (FR-HIS-05).

Companion files:
- [seed-sheet.md](seed-sheet.md): one row per seed or example, with a blank "confirmed by" column.
- [summary.md](summary.md): the fixed list for story 2, and the sign-off line.
- [claims.md](claims.md): the ledger.
- [digests/](digests/): the raw researcher notes.

**About the tiers.** Every tier in this report is a *proposal*, with the reason in the source appendix. The builder confirms each one (FR-TST-02).

**About the sources.** Several sources were seen only through search results (*snippet*) or as an abstract. The appendix marks them, and any claim resting on them has low or medium confidence.

## Executive summary

**The four named seeds all survive. None survives as popular history tells it.**
- **The Belts, 1658: confirmed, with the story corrected.**
  - The army did not cross the open Great Belt. It island-hopped via Langeland, Lolland and Falster.
  - Dahlbergh's heroic role rests on his own later writings.
- **Armfeldt, 1718–19: revised.**
  - Men died of cold before the storm.
  - The death toll depends on what is counted.
  - The sources mix calendars.
- **The famine years, 1867–69: revised.**
  - The record cold was regional.
  - Weather triggered the famine, but poverty decided who died.
  - The link to emigration is weaker than legend says.
- **D-Day, 1944: confirmed.** The Blacksod lighthouse report and the Stagg–Krick duel need careful framing.

**The open seeds turn up few cases where weather *decided* a battle.** Reliable sources support weather that *enabled* or *shaped* events, not weather that decided them. The best examples:
- **Frost:** the Russian crossing of the Kvarken ice in March 1809. It is the only example inside the instrumental era (after 1722).
- **Frost:** the Great Frost of 1708–09, framed as weakening the Carolean army, not as losing Poltava.
- **Fog:** Lützen 1632. The fog shaped the king's death, not the battle's outcome.
- **Little Ice Age:** two strong Finnish cases share one open-access peer-reviewed paper: 1601 after the Huaynaputina eruption, and the famine of 1695–97 [43]. The farms lost to Jostedalsbreen around 1750 are vivid, but their chronology is being revised [46].

**Beyond battles (added 2026-12-24), weather often *is* the event, and the evidence is stronger.** Seven non-military seeds hold up:
- **Disasters:** the Baltic storm surge of 1872, still the reference flood for coastal protection; Storm Gudrun in 2005; the Gävle snowfall of 1998.
- **Hunger:** Laki and Iceland's famine of 1783–85, framed as volcano, weather and hunger together; the Swedish famine of 1771–73.
- **Exploration and science:** Andrée's balloon in 1897, where weather plus technology brought it down; the start of the Uppsala series in 1722.

Six of the seven fall in the instrumental era. The 1912 Olympic marathon waits on a temperature check in our own pipeline.

**The biggest caveat is the calendar.** Every event before 1753 carries a calendar trap:
- Denmark and Norway changed to the Gregorian calendar in 1700.
- Sweden used the Julian calendar (with a deviation in 1700–12) until 1753.
- Russia used the Julian calendar.
- Story 2 must store each date with its calendar, and convert explicitly.

**Climate-period context has a source for only six events:** 1601, 1658, 1695–97, 1708–09, Jostedalsbreen and Laki 1783 (volcanic forcing). For all the others it is "none".

## 1. Karl X Gustav's march across the Belts, 1658

**Weather facts**
- The severe winter of 1657–58 froze the Danish straits. That let an army without a fleet reach Zealand. Neumann argues this in the peer-reviewed meteorology literature [1] (abstract only, confidence medium).
- Bengtsson back-calculates the loads: the army needed ice at least about 20 cm thick. The king's sleigh broke through at about 17 cm [2].
- Bengtsson's model gives the yearly chance of such ice as:
  - about 1 % since 1949;
  - about 18 % in the mid-1600s. This figure rests on a 1 °C cooling that he calls somewhat arbitrary [2].
- **Route:** the army crossed the Little Belt to Funen. The Great Belt ice was too weak, so it went south via Langeland, Lolland and Falster [2][3].
- **Losses:** Bengtsson says a fair number of soldiers drowned [2]. Wikipedia names two cavalry squadrons lost at the Little Belt [5] (T3; confidence low).

**Legend vs fact**
- "They marched across the Great Belt" is wrong: they avoided the open Great Belt.
- Dahlbergh as the man who persuaded the king rests on his own diary. A signed encyclopaedia article calls this doubtful [4], and historians since 1921 have doubted it [5]. Write it as "Dahlbergh later claimed…".
- The idea that the Maunder Minimum caused the winter appears only in journalism [3]. Bengtsson says proxies cannot give a single winter's temperature [2].

**Date and precision:** exact day, Julian (old style). Wikipedia's calendar note [5] confirms that the article's dates are Julian, and the conversion is +10 days.

| Stage | Julian | Gregorian |
|---|---|---|
| Little Belt crossing | 30 Jan 1658 | 9 Feb 1658 |
| Army reaches Zealand | about 11 Feb | about 21 Feb |
| Treaty of Roskilde | 26 Feb | 8 Mar |

**Evidence type**
- Documentary (contemporary accounts, Dahlbergh's diary, Pufendorf).
- A physical model of the ice [2].
- **No instrumental series exists.** Bengtsson states that no temperature data exist for the 1600s [2], and the Uppsala series starts in 1722.

**Climate context**
- Peer-reviewed: Little Ice Age, with the mid-1600s especially cold, roughly 2 °C colder than today. This comes from Bengtsson [2] citing Luoto 2013; we have not read Luoto ourselves.
- The uncertainty is large: proxies mostly reflect summers.

**First-hand sources**
- *Erik Dahlberghs dagbok* (Lundström's edition, 1912), digitised at GUPEA [6]. The text is public domain by age. GUPEA's licence was not visible because the site blocked us.
- Pufendorf, *De rebus a Carolo Gustavo gestis* (1696, Latin), public domain [7]. Where it is digitised was not checked.
- Danish contemporary letters were not identified.

**Verdict: confirmed** (with the route and Dahlbergh corrected).

## 2. Armfeldt's Carolean army, 1718–19

**Weather facts**
- SNL documents the sequence [8]:
  - Temperatures fell in late December, and soldiers without tents or proper clothing began dying.
  - At Aune, deep loose snow broke morale.
  - The climb toward Blåhammeren began on 11 January.
  - By midday a severe snowstorm hit the open fell, where there was no fuel. Men burned musket stocks and sledges.
  - The vanguard reached Handöl on 14 January.
- English Wikipedia instead puts the storm on the afternoon of 12 January (Gregorian), after a mild winter with little snow [9] (T3, thinly sourced). No independent source supports 12 January.
- **Death toll: not settled.**
  - SNL gives 4,273 dead for the whole campaign, including about 900 later frostbite deaths [8].
  - The same article also gives "about 3,000" for the retreat [8].
  - Other figures circulate in local sources: about 2,300 on the march plus 1,400 later (a Trondhjems Turistforening yearbook) and "over 3,700" (the Duved monument). Both were seen only as search snippets (T3).

**Legend vs fact**
- The popular version is "3,000 froze to death in one blizzard". The sources show a longer sequence: cold deaths from late December, supply failure after the harvest failures in Jämtland in 1718, the storm, and then deaths from frostbite [8].
- SNL itself has a probable error: it says Armfeldt learned of the king's death on "7 Dec". The king died on 30 Nov (Julian), which is 11 Dec (Gregorian).

**Date and precision**
- **Precision:** exact day for the storm, but its start is disputed: 11 or 12 January 1719 (Gregorian).
- **Calendars:**
  - Norway was Gregorian from 1700 [9]. Sweden was Julian, which is 11 days behind.
  - "New Year's night" in Swedish tradition [10] is therefore 11–12 January Gregorian. That is our conversion; Jamtli's text was seen only in snippets.
  - SNL appears to mix calendars [8].
- Store both the Julian and the Gregorian date.

**Evidence type**
- Documentary only: military records and muster counts.
- No instrumental data (before 1722).
- No reconstruction for January 1719 was found.

**Climate context:** none.

**First-hand sources**
- No named diary or letter has been found yet.
- Leads:
  - Hedin's 1986 annotated bibliography.
  - The Hälsinge regiment's order book, used by Norrby in 1982.
  - Parish death registers, for example Mattmar's for January 1719 [11]. These are public domain by age.
  - Armfeldt's reports in Krigsarkivet (not verified).
- SNL's article text is marked free reuse [8]. We still copy no text.

**Verdict: revised.** Frame it as cold, hunger and the storm together, give the toll as a range with what each figure covers, and store dates in both calendars.

## 3. The famine years, 1867–69

**Weather facts** (instrumental, from SMHI)
- **May 1867:** the coldest May on record at all 27 Swedish stations then running [12].
  - Stockholm's monthly mean was +3.3 °C.
  - On 13 May 1867 Stockholm reached −6.5 °C and Uppsala −11.8 °C. Both are still May records [12].
- **Ice:** at Haparanda the Torne River ice broke up on 9 June 1867, the latest date in records since 1693 [12].
- **Cause:** a blocking high over the Norwegian Sea gave persistent north to north-east winds [12].
- **Frost:**
  - The first frost in southern Lapland came on 18 July 1867.
  - A severe frost hit Norrland in early September.
  - Sea ice stopped relief ships in the autumn [13].
- **Summer 1868:** exceptionally warm and dry, and still the warmest on record in Östergötland and Småland [13]. Its drought hit parts of Småland, Älvsborg county and Norrland hardest [14].
- **Peer-reviewed analysis:** Jantunen & Ruosteenoja 2000 analyses the spring of 1867 [15]. Only its title has been seen.

**Legend vs fact**
- **The cold was regional.** It was concentrated in eastern Norrland and Svealand, and western Sweden's summer was near normal [13].
- **1868 was a different problem:** drought rather than cold, hitting the south and Norrland alike [13][14].
- **Weather was the trigger, not the whole cause.**
  - In Finland, inequality amplified the death toll (Voutilainen [16], abstract).
  - SMHI also names poor infrastructure and the blocked relief shipping [13].
- **"People ate their shoes"** is hearsay, even in SMHI's own text [13].
- **Emigration:**
  - Forsberg argues the famine's effect through emigration was larger than its effect on deaths. But the emigrants came mainly from the south, not from the north where the harvests failed [17].
  - SCB gives no figures for 1867–69 [18]. The primary tables are in the 1868 BiSOS A volume [19], which we have not yet read.
  - **Safe wording:** "the famine years coincided with, and fed, the first big emigration wave". Give no number until BiSOS has been read.

**Date and precision**
- Exact day for the extremes (13 May, 9 June, 18 July 1867).
- Month for the cold May.
- Season for the drought of 1868.
- Years for the famine itself (1867–69 in Sweden; 1866–68 in Finland).
- Gregorian calendar throughout.

**Evidence type**
- **Instrumental:** 27 stations, including the Stockholm and Uppsala series.
- **Documentary:** the ice-break-up record, harvest reports and newspapers.

**Climate context:** none. No source links 1867 to the end of the Little Ice Age. SMHI explains it by blocking and sea ice [12].

**First-hand sources**
- **Kronoberg harvest report and bailiff's report:** the Kronoberg agricultural society's harvest report for 1868, and a crown bailiff's report of July 1868. SMHI cites both [13]. They are public domain by age; where they are held was not verified.
- **Contemporary newspapers:** on KB's Svenska tidningar, papers more than 100 years old can be read freely from anywhere [20].
  - KB's licence for reusing the scans is on a separate page, which we have not read.
  - Until then: link to pages, and copy no scans.
- **Official statistics:** BiSOS A, public domain [19].

**Verdict: revised** (regional cold, several causes, emigration framed carefully).

## 4. The D-Day forecast, 1944

**Weather facts**
- **The decision:** the landing was set for 5 June 1944. Stagg advised that 5 June was too poor, and Eisenhower postponed. Stagg judged 6 June "marginal but sufficient" [21].
- **The reanalysis** broadly reproduces Stagg's charts [23]:
  - On 5 June: a real storm, with waves of 2–3 m in the Channel.
  - On 6 June: partial cloud and waves above 1 m.
  - A re-forecast from 3 June would have supported postponing.
  - No forecast caught the North Sea low on 6–7 June.
- **The teams:** on 3 June the three forecast teams split 2–1 for postponing [23]. A ship report on 4 June helped reveal the window [24].
- **The Enigma advantage:** German charts were nearly blank over Britain, while the Allies could read German observations through Enigma [21][22].

**Legend vs fact**
- **Stagg vs Krick:** the disagreement is documented [22]. In reality three teams in different places talked by phone; it was not a two-man duel. The Norwegian Sverre Petterssen worked at Dunstable [22][27].
  - The claim that Stagg credited Petterssen's unit rests only on T3 summaries. It needs checking against Stagg's 1971 book.
- **Blacksod:** the Met Office calls the Blacksod observations "crucial" [22]. They were still one input among many, not "the forecast that saved D-Day" [26].
- **The sources disagree on the Blacksod details:**
  - A peer-reviewed paper says the lighthouse keeper sent the report on 4 June [25].
  - The Met Office and the Irish press say Maureen Flavin, on 3 June [22][26].
- **German forecasters:** they "missed" the gap because of sparse data, not incompetence [21][22].

**Date and precision**
- Exact day: 6 June 1944, Gregorian. The postponement was from 5 June.
- The final go decision was taken at about 04:30 on 5 June [24]. The time zone was not verified (British Double Summer Time or GMT).

**Evidence type**
- Instrumental synoptic observations and charts [21].
- Modern reanalysis [23].
- Documentary: Stagg's diary.

**Climate context:** none. "Unseasonably stormy" describes the weather, not a climate period [22].

**First-hand sources**
- Stagg's 1944 diary and the Met Office synoptic charts for 4–6 June, in the Met Office archive [21].
  - They are Crown Copyright, under the Open Government Licence according to the page. The diary scans carry no item-specific statement.
- The German weather service's (DWD's) charts are not under that licence: link only.
- Two books are cite-only, because both are still in copyright:
  - Stagg, *Forecast for Overlord* (1971).
  - Petterssen, *Kuling fra nord* (1974) [27].

**Verdict: confirmed** (Blacksod and Krick framed as above). Petterssen gives a Nordic angle.

## 5. Battles decided by fog, storm or frost (open seed)

**An overall finding:** no Nordic candidate shows weather *deciding* a battle on reliable sources. What holds is weather that *enabled* an operation or *shaped* a key moment. We recommend renaming the seed "battles where the weather played a part".

### 5a. Frost: the Russian crossing of the Gulf of Bothnia ice, March 1809 — keep
- **The crossing:** Barclay de Tolly's column crossed the Kvarken ice and took Umeå. A second column crossed via Åland [30] (T3).
- **The date:** the best-supported is 22 March 1809, Gregorian (10 March Julian/Russian). Sources conflict by a day or two [30].
- **The winter:** Bengtsson says Stockholm data show winter 1808/09 on a par with the war winters of the 1940s [2]. No second source has confirmed this.
  - The Stockholm daily series exists [31], so **this is checkable against instrumental data.** It is the only frost example where that is true.
- **Legend:** "the ice cost Sweden Finland" overstates it. The ice made the threat to the Swedish coast possible; it did not decide the war.
- **Climate context:** none.
- **First-hand sources:** not identified. Leads: Krigsarkivet, and Russian reports.

### 5b. Frost: the Great Frost of 1708–09 and the Carolean army — keep, framed as "weakened"
- **The winter:** a peer-reviewed multi-proxy reconstruction makes 1708/09 Europe's coldest winter since 1500 [32] (seen second-hand).
- **The ranking is contested:** a 2024 paper says 1739/40 rivals it [34].
- **Effect on the army:** Anusik argues that nature (weather and terrain) weakened the army before Poltava [35]. The abstract does not separate frost from the other factors.
- **Legend:** troop-loss figures come only from T3 sources [36]. "The frost lost Poltava" is legend.
- **Date:** season precision (winter 1708–09). Poltava's exact date is not converted here.
- **Evidence:** proxy and documentary reconstruction. **No Swedish instrumental series exists.**
- **Climate context:** the Late Maunder Minimum (1675–1715), as framed by Luterbacher et al. 2000 [33] (seen second-hand).
- **First-hand sources:** none identified this run. Skåne parish registers record the cold, as reported by Granrot (2003) via Bengtsson [2]. *Karolinska krigares dagböcker* (1901–18, public domain) is a lead only: no volume has been checked for 1708–09.

### 5c. Fog: Lützen, 6 Nov 1632 (Julian) = 16 Nov (Gregorian) — keep, framed narrowly
- **What the signed source says:** in thick fog, Gustav II Adolf became separated from his cavalry and was shot [37] (T2, restricted reuse: cite only).
- **Mist and smoke:** morning mist delayed the battle, and smoke is named alongside fog [39].
- **Archaeology:** Schürger's PhD thesis tests the written accounts against battlefield finds [38]. We have not read it, because the server timed out.
- **Legend:** "the fog decided the battle" is wrong. The Swedes won; the fog shaped the king's death.
- **Date:** exact day. It is the date of Gustav Adolfsdagen.
- **Evidence:** documentary and archaeological. No instrumental data.
- **Climate context:** none.
- **First-hand sources:** contemporary pamphlets and reports exist (all public domain by age). Which ones has not been verified; Schürger lists them.

### 5d. Frost: Battle of Lund, 4 Dec 1676 (Julian) — deferred
- **What is documented:** the Swedes crossed the frozen Kävlingeån at about 04:00 [28].
- **Weak points:**
  - Danes drowning when the ice broke is uncited [29].
  - No scholarly source was found.
  - No source mentions fog or extreme cold.
- **Reopen if** an SBL, NE or Lund University source is found.

### 5e. Storm: Öland 1676 and the loss of Kronan — dropped as a weather story
- The state maritime museum blames the turn: sail not reefed and gunports open. It mentions no wind [42].
- The Kalmar museum gives no cause [41].
- "Strong gale" appears only on Wikipedia [40] and on a tourism site.
- It could return as a seamanship story, not a weather story.

### 5f. Other candidates
- **Dropped for lack of evidence:**
  - Køge Bay 1677 and Svensksund 1790: no source shows the wind was decisive.
  - Winter War 1940: no data from the Finnish Meteorological Institute were retrieved.
  - Vasa 1628: not a battle, and the cause was a design flaw.
  - Peipus 1242: not Nordic.
- **Non-Nordic fallbacks:**
  - **Spanish Armada, 1588:** a weather role is supported by Lamb's synoptic reconstruction [47] (bibliographic record only) and by Royal Museums Greenwich [48]. Keep as a fallback only.
  - **Napoleon, 1812:** DNA evidence points to disease, so "General Winter" overstates the cold [49]. Dropped.
  - **Kamikaze typhoons:** the 1281 storm is supported by sediment evidence [50]. One deposit has since been reinterpreted [51]. Dropped, because it is non-Nordic and contested.

## 6. Little Ice Age events (open seed)

**About Little Ice Age dates:** the period is dated differently by source and region. Huhtamaa et al. say only that the early modern period "overlapped with" it [43]. Each story must give the dates its own source uses.

### 6a. Finland, 1601, after the Huaynaputina eruption — keep
- **Cooling:** tree rings show summer 1601 about 2.7 °C cooler than normal [43].
- **Harvests:** so poor that no tithes were collected that year [43].
- **Other causes:** the paper also blames war (an uprising and Russian raids). It does not call 1601 a famine.
- **Date:** season (summer 1601).
- **Evidence:** proxy (tree rings) plus documentary (tithes). No instrumental series.
- **Climate context:** the overlap with the Little Ice Age, and the volcanic forcing [43].
- **First-hand sources:** tithe and account books in Riksarkivet and Kansallisarkisto, public domain by age.
- **Rights:** the paper is CC BY 4.0. We cite and link it, and copy nothing.

### 6b. The great famine of 1695–97 (Finland and Sweden) — keep
- **Cooling:** about 1.8 °C in 1695 [43].
- **Harvests:** more than 56 % below normal.
- **Other factors:** a cold winter and a late ice break-up.
- **Deaths:** more than a quarter of Finland's population [43]. Prefer this to the popular "one third", which comes from Wikipedia.
- **The volcanic link is uncertain:** the 1695 eruption is unidentified.
- **Weather diaries** are used by Holopainen & Helama [44] (abstract only).
- **Date:** years 1695–97, with summer 1695 the cold one. Julian calendar.
- **Evidence:** proxy and documentary. No instrumental series.
- **Climate context:** the overlap with the Little Ice Age, with an uncertain volcanic contribution [43].
- **First-hand sources:** parish registers and tithe records, public domain by age. Which weather diaries [44] uses has not been verified.

### 6c. Jostedalsbreen at its maximum, about 1750: farms lost — keep, conditionally
- **The event:** the glacier reached a maximum around 1750. Nigardsbreen destroyed the farm Nigard, and Brenndalsbreen destroyed Tungøyane. Eyewitness accounts and paintings survive [45].
- **The revision:** Gjerde, Hoel & Nesje show that the usual onset date of about 1710 rests on records nobody checked, and that the advance rates were overstated [46] (abstract only).
- **Condition:** read [46] before writing this story.
- **Date:** decade (around 1750). A glacier advance reflects decades of climate, not one weather event.
- **Evidence:** documentary (farm and tax records) plus geomorphological dating.
- **Climate context:** the Little Ice Age maximum around 1750 [45].
- **First-hand sources:** tax-reduction and court-inspection records at Arkivverket (a lead, not verified), public domain by age. Images: link only.

### 6d. Other candidates
- **The Great Frost of 1708–09:** this doubles as a Little Ice Age event; see 5b.
- **Not pursued:** Laki 1783 and the winter of 1740 (no sources retrieved).

## 7. Events where the weather played a part, beyond battles (added 2026-12-24)

This section was added on request: history is not only battles. It covers three themes: disasters and extreme weather, hunger and volcanic years, and exploration, culture and science. All candidates are Nordic.

**What sets this group apart from the battle seeds:**
- Most events fall after 1753, so there are no calendar traps.
- Most fall after 1722, so instrumental evidence exists.
- In several cases the weather *is* the event (a storm surge, a storm, a snowfall), so the gap between fact and legend is smaller.

### 7a. Backafloden: the Baltic storm surge, 12–14 Nov 1872 (peak 13 Nov) — keep

**Weather facts**
- **How it built up:**
  - About a week of westerlies piled water up in the eastern Baltic.
  - The wind then turned north-east to east at hurricane strength and drove the water into the funnel-shaped south-western Baltic [52][53].
- **Reconstruction:** German researchers have built synoptic maps from archived pressure data. Their model reproduces the extreme water levels [56] (seen only in snippets).
- **Water levels:**
  - Ystad, about 2.0 m above normal sea level, measured at the harbour; Falsterbo, about 2.4 m [55].
  - Denmark, 3–4 m [53].

**Consequences**
- 1872 is still the reference flood for coastal protection on much of the western Baltic coast [56] (snippet; confidence medium).
- The Lolland–Falster dikes were built afterwards [53].

**Legend vs fact: the death toll differs by source**
- About 300 dead in total across Sweden, Denmark and Germany [54][55].
- At least 23 dead in Sweden (5 on land, 18 at sea) [55]. That figure goes back to a Lund-affiliated paper, so it may share an upstream source with [54].
- Theilgaard gives about 100 dead on land plus at least 250 seafarers for Denmark alone [53].
- **Write "several hundred" and attribute each figure.**

**Date and precision:** exact day, Gregorian.

**Evidence type:** instrumental and documentary.
- Water levels were read against harbour gauges. The Ystad lighthouse master Enebuske recorded his reading in his diary.
- Pressure observations exist.
- Sweden's national weather service did not yet exist: its predecessor, Meteorologiska Centralanstalten, was founded in 1873.

**Climate context:** none. Sources discuss future sea-level rise, but that is not context for the event.

**First-hand sources**
- Enebuske's lighthouse diary (where it is held is a lead).
- Colding's report and weather maps (Danish).
- *Illustreret Tidende* and *Die Gartenlaube*, 1872.
- All are public domain by age. *Illustreret Tidende* is digitised by the Royal Danish Library; the other copies were not located. Copy no images.

**Verdict: confirmed.** This is the strongest new seed.

### 7b. Storm Gudrun, 8–9 Jan 2005 — keep

**Weather facts**
- Central pressure about 960 hPa [57].
- Hanö: 33 m/s mean wind and a 42 m/s gust, with the lighthouse station about 55 m above sea level [57][58]. The "Sturup 42 m/s" sometimes quoted appears to belong to a different storm in 1983 [58] (snippet).
- In the worst-hit area, the storm's return period was more than 50 years [57].
- 7 dead; 415,000 households without power at peak [57].
- About 75 million m³ of forest felled [59]. Some texts say about 70 million; prefer Skogsstyrelsen's figure.

**Legend vs fact**
- SMHI attributes the damage to gusts of about 30 m/s acting on vulnerable forest: old spruce on unfrozen ground [57]. It was not "a record wind" everywhere.
- SMHI makes no climate attribution.

**Date and precision:** exact day.

**Evidence type:** instrumental.

**Climate context:** none.

**First-hand sources**
- SMHI station data (open data; the licence was not verified for these files).
- Skogsstyrelsen's report [59] (a public document).
- Survivor testimony in SR and SVT archives (a lead).

**Verdict: confirmed.**

### 7c. The Gävle snowfall ("snökanonen"), 4–7 Dec 1998 — keep

**Weather facts**
- A slow-moving low on a southerly track produced a band of snow over Gävle (the "snow cannon") [60].
- Snow depth in Gävle went from 1 cm to 131 cm, with about 107 mm of precipitation. Hedesunda reached 132 cm [60].
- The city was cut off on 6 December [60].
- No deaths [61].

**Legend vs fact:** popular claims of "one and a half metres" slightly exceed the measured 131–132 cm. SMHI estimated more than 140 cm in the city centre (snippet).

**Date and precision:** exact day.

**Evidence type:** instrumental.

**Climate context:** none.

**First-hand sources:** SMHI station data; the local press (*Gefle Dagblad*) and Länsmuseet Gävleborg (a lead).

**Verdict: confirmed.**

### 7d. Laki 1783 and Iceland's famine (Móðuharðindin) — keep, revised

**Weather facts**
- **Population loss:** Iceland's population fell from about 49,600 (start of 1783) to about 40,400 (start of 1786) [65].
  - About 8,000 excess deaths came in 1784–85, with none in 1783 [65].
  - The uncertainty comes from missing parish registers, migration and possible under-registration [65].
- **How people died:** of hunger and disease after livestock died from fluorine-laden ash and haze. Direct fluorine poisoning of humans is weakly supported [65].
- **Weather made it worse:** harsh winters in 1781–83, sea ice in spring 1784, and a wet hay summer in 1784 [65].
- **Southern Scandinavia:** it had a severe drought in 1780–83 [66], which began *before* the eruption [67].
  - A 2026 preprint discusses Laki's share of the Scandinavian crisis. Its referee warns against attributing too much to Laki [67].

**Legend vs fact**
- "Laki poisoned the Icelanders" is wrong: the deaths came through livestock and famine.
- "A quarter of the population died" (26 %) is Vasey's older estimate, cited by [68]. The newer demographic figure is about 8,000 excess deaths out of about 49,600 [65].
- In Sweden and Denmark, Laki is one factor in a compound shock, and its share is contested.

**Date and precision**
- The eruption: June 1783 (month precision) [68].
- The famine: years 1784–85.

**Evidence type:** documentary (registers, reports) plus instrumental in Europe. The Stockholm series runs from 1756 [66].

**Climate context:** volcanic forcing combined with natural variability. The European weather link is uncertain [65][67].

**First-hand sources**
- Jón Steingrímsson's account (1788).
- Ólafur Stephensen's report (1785).
- Icelandic parish registers (Þjóðskjalasafn).
- All public domain by age; digitised editions were not checked.

**Verdict: revised** (frame it as a volcano, weather and hunger together).

### 7e. Swedish harvest failure and famine, 1771–73 — keep

**Weather facts**
- **1771:** a very dry summer, then heavy rain at harvest. Crop failures continued in 1772 [68].
- **Prices:** the 1771 rye price was about 35 % above trend, the largest deviation in 1750–1875 [68].
- **Deaths:** they peaked in 1773 at about twice the normal death rate in central Sweden. About half the excess deaths that year were from dysentery [68].
- **Wider region:** Finland and eastern Norway were also hit [68].
- **Drought period:** documentary sources place 1771–73 in a drought period of 1771–76, with cold springs and hot, dry summers [66].
  - The Stockholm instrumental series shows those summers about 1 °C above the 1756–1816 mean [66].

**Legend vs fact**
- "The weather killed" is wrong: people died through prices and epidemics.
- "The famine caused Gustav III's coup in 1772" is not supported. It is a coincidence in time, and the famine was used in political argument (a Lund thesis, abstract only).

**Date and precision:** years 1771–73, and seasons (summer 1771).

**Evidence type:** documentary plus instrumental (Stockholm from 1756 [66], Uppsala from 1722 [79]).

**Climate context:** none for a volcanic or climate-period link. Leijonhufvud & Retsö state no volcanic cause [66], and Skoglund argues that 1770–1800 was less cold than earlier work suggested [69].

**First-hand sources**
- Tabellverket (population statistics) and county governors' reports at Riksarkivet.
- *Inrikes Tidningar* on KB's newspaper service [20].
- All public domain by age.

**Verdict: confirmed.**

### 7f. Andrée's balloon expedition, July 1897 — keep, revised

**Weather facts**
- **Launch and landing:** launch on 11 July 1897; landing on the pack ice on 14 July at 82°56′N 29°52′E [70].
- **Why it came down:** gas loss combined with moisture and ice on the envelope [70]. The Svalbard Museum independently confirms that rain and fog iced the balloon down [71].
- **The winds:** a reanalysis (20CR) concludes that the winds were unfavourable, so even a perfect balloon would not have reached the Pole [73] (seen only in a snippet).

**Legend vs fact**
- The weather caused the descent, but technical failures lay underneath:
  - about two-thirds of the drag ropes were lost at launch, so steering did not work;
  - the organisers had been warned about fog and weight [72].
- The men died months later on Kvitøya, and the cause of death is unknown. **"The weather doomed them" overstates it.**
- The fog bank, about 41 hours of dragging and a touchdown time of 20:11 GMT come only from popular sources. Attribute them, or check them against the diaries.

**Date and precision:** exact day, Gregorian.

**Evidence type**
- Documentary: diaries and meteorological notes, found on Kvitøya in 1930.
- Reanalysis [73].

**Climate context:** none.

**First-hand sources**
- The Andrée collection (diaries, notes, Strindberg's photographs) at Grenna Museum since 1944 [74]. Who owns it is unclear: Grenna names either the Swedish Society for Anthropology and Geography (SSAG) or Jönköpings läns museum. Ask the museum.
- The 1897 texts are public domain by age.
- Images on DigitaltMuseum carry per-item licence marks, some "contact owner", so link only.

**Verdict: revised** (weather plus technology; not "the weather doomed them").

### 7g. The start of the Uppsala series, 1722 — keep (as a story about the source itself)

**Facts**
- Professor Erik Burman began daily observations in 1722, with his student Anders Celsius. Celsius took sole charge from 1729 [78][80].
- The journals are at Uppsala University Library [78].

**Legend vs fact**
- "Celsius started the series" is wrong: it was Burman, with Celsius.
- "Uninterrupted since 1722" also overstates. SMHI says:
  - values before about 1860 are less certain;
  - gaps before 1773 are filled from other stations [79].

**Date and precision**
- **Year: 1722.** Uppsala University's 2022 news item gives 12 January [78]. No second source confirms the day, and its calendar is unresolved. A 1743 journal page is captioned as dated in the old calendar, according to the verification notes; this is not tied to [80].
- Write "1722" until Bergström & Moberg 2002 has been read.

**Evidence type:** instrumental (the series itself).

**Climate context:** none.

**First-hand sources**
- The Burman and Celsius journals at Uppsala University Library, public domain by age. Whether they are digitised (for example on Alvin) was not checked.
- SMHI's data page states no licence [79]; confirm before reuse.

**Verdict: confirmed.** This ties directly into FR-HIS-07 (the static story on temperature trends) and into the boundary at 1722 that every pre-1722 story must state.

### 7h. Reserve and dropped

| Candidate | Status | Why |
|---|---|---|
| Stockholm Olympic marathon, 14 July 1912 | **reserve, can be tested in our own pipeline** | 34 of 68 starters dropped out, and Lázaro died the next day [75]. The usual 32 °C is "unconfirmed" even in Olympedia [75]; others give 30 °C [76]. The cause of death is contested: heat [75], or suet coating, strychnine or sunstroke [77]; popular sources add an electrolyte imbalance. **The Stockholm daily series can settle the temperature.** If it confirms a hot day, keep the story, framed as "a hot day, and a death whose cause is still debated" |
| Västmanland fire 2014 / drought summer 2018 | reserve | Weather was an enabling condition; the ignition was human. SMHI's 2014 retrospective gives no weather data for the fire days [62]; 2018 is covered by other SMHI pages (snippets) |
| Tuve landslide, 1977 | reserve | SGI lists an unusually rainy November as one of seven factors [63]. "Rain caused Tuve" is legend |
| New Year's hurricane (Nyttårsorkanen), 1 Jan 1992, Norway | reserve | MET Norway: gusts of about 60 m/s at lighthouses [64]. Its damage and deaths were not checked |
| 1816, "year without a summer", in Scandinavia | reserve | A possible counter-story ("Scandinavia was spared"), but the key claim (Luterbacher & Pfister 2015) was seen only in a snippet. It is also in tension with regional crop failures [68] |
| 1740–43 | reserve | Excess deaths are documented [68]; no weather description was retrieved. Skoglund mentions "especially cold periods in the early 1740s" [69] |
| The Great Famine of 1315–17 in Sweden | reserve | Documentary only (a lost chronicle quoted in 1592); the volcanic link is speculative [68] |
| The Vega frozen in, 1878–79 | reserve | Nordenskiöld's own account is public domain [81]. It is about ice rather than a weather event, and the release date conflicts |
| Vasaloppet / Gustav Vasa, 1520–21 | **dropped** | No source says anything about weather. Peder Svart's chronicle is partisan |
| Summers of 1955 and 1992 | dropped | No sources |

## Cross-dimension insights

1. **"Enabled, not decided" is the honest frame across every seed.**
   - Ice enabled the crossings in 1658 and 1809.
   - Fog shaped the king's death in 1632.
   - Cold weakened the army in 1708–09.
   - The forecast picked a window in 1944.
   - Weather triggered the famines in 1601, 1695–97 and 1867–69, and poverty and war decided who died.
   - Every popular retelling we checked overstates the weather's role. This becomes a design principle for E6, not a reason to drop seeds.
2. **The calendar is a data-model requirement, not a footnote.** Six of the seventeen seeds kept fall before 1753 under mixed calendars. FR-HIS-02 needs a calendar field (Julian, Gregorian, or Swedish 1700–12) beside the precision field.
3. **The 1722 line splits the seeds into two evidence classes.**
   - Instrumental: 1771–73, 1783 (in Sweden), 1809, 1867–69, 1872, 1944, 1998 and 2005. 1722 itself is the boundary story.
   - Documentary or proxy only: 1601, 1632, 1658, 1695–97, 1708–09, 1718–19 and around 1750. Andrée (1897) rests on documents and reanalysis.
   - Only the instrumental group can be linked to the Uppsala and Stockholm series in E1 or E2. 1809 is the bridge: a frost story with a checkable series.
4. **The non-military seeds balance the list and fit the project better.**
   - The weather is the cause in the disasters (1872, 1998, 2005).
   - Station data exist for most of these seeds, so stories can link to E1/E2 series and FR-HIS-07.
   - The 1722 story explains why every earlier event has no measurements.
   - The legend risk moves from "weather decided it" to inflated numbers: 1.5 m of snow, "a quarter died", "32 °C".
5. **Climate context is rarer than the brief assumed.** Only 6 of the 17 events carry a sourced climate-period or volcanic link, and each of those links rests on a single peer-reviewed source, some of which we saw only in summary. "None" is the right default.

## Recommendations

1. **The seeds for story 2 (feeds E6 story 2):**
   - Belts 1658
   - Armfeldt 1718–19
   - the famine years 1867–69
   - D-Day 1944
   - Kvarken 1809
   - the Great Frost 1708–09
   - Lützen 1632
   - Finland 1601
   - Finland 1695–97
   - Jostedalsbreen around 1750 (conditional)
   - *Added 2026-12-24, beyond battles:*
     - Backafloden 1872
     - Storm Gudrun 2005
     - the Gävle snowfall 1998
     - Laki and Iceland 1783–85
     - the famine of 1771–73
     - Andrée 1897
     - the Uppsala series 1722

   Confidence for the added seeds: high for 1872, 2005, 1998 and 1771–73; medium for Laki (the Scandinavian share is contested) and Andrée (some details are popular-source only); medium for 1722 (the day is unconfirmed).

   Confidence is high for the four named seeds and for 1601 and 1695–97. It is medium for Kvarken, the Great Frost and Lützen, which rest on T3 dates or sources seen second-hand. It is conditional for Jostedalsbreen.
2. **Add a `calendar` field next to date precision** (feeds the E6 data model and FR-HIS-02). The cross-dimension evidence for this is strong.
3. **Show the toll as a range, with what each figure covers** (Armfeldt, 1695–97). Use "coincided with" wording for emigration in 1867–69.
4. **Before story 2 writes each story, read the sources marked "abstract only" or "snippet" on which that story's key claims rest.** These are the open questions below.

## Open questions

| Question | What would answer it |
|---|---|
| Did the Armfeldt storm start on 11 or 12 Jan (Gregorian)? Is there a named first-hand account? | Hansson's *Armfeldts karoliner* (2003); Hedin (1986); Krigsarkivet; the Mattmar parish register |
| What were the emigration figures for 1867–69? | BiSOS A 1868–70 tables [19]; Emigrantinstitutet |
| Was winter 1808/09 cold in Stockholm, as an independent check? | Monthly values from the Bolin Centre for Dec 1808–Mar 1809 [31] (can be computed in our own pipeline) |
| What does Schürger say about the fog at Lützen, and which eyewitnesses? | Retry [38], or a library copy |
| Is the Jostedalsbreen chronology revised? | Full text of [46] |
| Blacksod: 3 or 4 June, Maureen Flavin or Ted Sweeney? | Royal Irish Academy / National Archives of Ireland documents (ria.ie/node/98131) |
| What are the licences of GUPEA (Dahlbergh) and KB (newspaper scans)? | A manual browser check of both pages |
| Did Stagg credit Petterssen? | Stagg (1971), library copy |
| Is there a scholarly source on Lund 1676? | SBL, NE, Kulturen |
| How hot was Stockholm on 14 July 1912 (the marathon)? | The Stockholm daily series [31], in our own pipeline; the 1912 Official Report (LA84) |
| Did the Uppsala series start on 12 Jan 1722, and in which calendar? | Full text of Bergström & Moberg 2002 |
| Where are Enebuske's diary (1872) and Colding's report held? | Riksarkivet, Sjöfartsverket, the Royal Danish Library |
| Who owns the Andrée collection: SSAG or Jönköpings läns museum? | Ask Grenna Museum |
| Was Scandinavia spared in 1816? | Full text of Luterbacher & Pfister 2015; Uppsala and Stockholm values for 1816 |

## Source appendix

All accessed 2026-12-23. **Read:** ✔ = page read; *abs* = abstract or catalogue record only; *snip* = search snippet only. The tier is a proposal, and its reason names who stands behind the source.

| # | Supports | Publisher | Pub date | Read | Tier (proposed): reason | Confidence |
|---|---|---|---|---|---|---|
| [1] | Severe winter 1657–58 enabled the crossing | [Neumann, *Bull. Amer. Meteor. Soc.* 59(11)](https://doi.org/10.1175/1520-0477(1978)059%3C1432:GHETWS%3E2.0.CO;2) | 1978 | abs | T1: peer-reviewed AMS journal, meteorologist author | medium |
| [2] | 20 cm ice estimate; route; no 1600s data; Luoto LIA context; 1808/09 cold | [Bengtsson, *VATTEN* 73 (Lund)](https://www.tidskriftenvatten.se/wp-content/uploads/2017/09/19-24-Vatten-1-2-17_opt.pdf) | 2017 | ✔ | T1: reviewed water-science journal, Lund University hydrologist | medium |
| [3] | Island route; Maunder Minimum framing | [videnskab.dk (I. Petersen)](https://videnskab.dk/kultur-samfund/kan-svensken-komme-over-isen-igen/) | 2010 (upd. 2018) | ✔ | T3: science journalism, even though it quotes named experts from KU, DMI and AU | medium |
| [4] | Dahlbergh's role doubtful | [Den Store Danske, Frandsen & Beyer](https://lex.dk/Erik_Dahlbergh) | n.d. | ✔ | T2: signed national-encyclopaedia article | high |
| [5] | Calendar note; Dahlbergh historiography; losses | [Wikipedia, "March Across the Belts"](https://en.wikipedia.org/wiki/March_Across_the_Belts) | n.d. | ✔ | T3: Wikipedia; use only to chase citations | medium |
| [6] | Dahlbergh's diary, 1912 edition | [GUPEA, University of Gothenburg](http://hdl.handle.net/2077/44276) | 1912 (digitised n.d.) | snip | T1 as a primary source (edited diary); licence unseen | medium |
| [7] | Pufendorf's history (first-hand, Latin) | [Wikipedia citation of Pufendorf 1696](https://en.wikipedia.org/wiki/March_Across_the_Belts) | 1696 | snip | T1 as a primary source; held copy not located | low |
| [8] | Armfeldt sequence, dates, toll; free-reuse text | [Store norske leksikon, Teige & Lindgjerdet](https://snl.no/felttoget_i_Tr%C3%B8ndelag_1718-1719) | 2025-10-05 | ✔ | T2: signed encyclopaedia, academic and museum historians | high (facts); medium (dates) |
| [9] | Storm on 12 Jan; Norway Gregorian from 1700 | [Wikipedia, "Carolean Death March"](https://en.wikipedia.org/wiki/Carolean_Death_March) | n.d. | ✔ | T3: Wikipedia, tagged as needing more citations | low |
| [10] | Tydal departure on New Year's night; Julian dating | [Jamtli, Anders Hansson slideshow](https://www.jamtli.com/wp-content/uploads/2017/11/bildspel-_anders_hansson.pdf) | 2017 | snip | T2: county museum, its Carolean specialist; downgraded until read | low |
| [11] | Mattmar parish register Jan 1719 | [Bygdegårdarna Utkälen (local heritage sheet)](https://bygdegardarna.se/utkalen/wp-content/uploads/sites/563/2022/07/Karolinerna-passerar-Mattmars-socken-andra-ver.pdf) | n.d. | snip | T3: local heritage group | low |
| [12] | May 1867 records; Torne ice 9 June; blocking | [SMHI blog, M. Lundgren](https://www.smhi.se/blogg/blogg/2017-05-15-den-exceptionellt-kalla-majmanaden-1867) | 2017 (upd. 2026) | ✔ | T1: national weather service meteorologist, from station data | high |
| [13] | Regional cold; frosts; relief ships; first-hand reports | [SMHI blog, M. Lundgren](https://www.smhi.se/blogg/blogg/2017-05-15-nodaren-1867-1868) | 2017 (upd. 2024) | ✔ | T1: national weather service | high |
| [14] | 1868 drought | [SMHI Kunskapsbanken](https://www.smhi.se/kunskapsbanken/hydrologi/historiska-torrperioder/1868---ett-av-nodaren) | n.d. (after 2019) | ✔ | T1: national weather service | high |
| [15] | Analysis of spring 1867 | [Jantunen & Ruosteenoja, *Geophysica* 36](https://archive.geophysica.fi/pdf/geophysica_2000_36_1-2_069_jantunen.pdf) | 2000 | abs | T1: peer-reviewed geophysics journal | — (unread) |
| [16] | Inequality amplified Finnish famine deaths | [Voutilainen, *Economic History Review* 75(2)](https://doi.org/10.1111/ehr.13095) | 2022 | abs | T1: peer-reviewed | medium |
| [17] | Emigration effect larger than mortality; emigrants from the south | [Forsberg, *Scandia* 89(1)](https://journals.lub.lu.se/scandia/en/article/view/25210) | 2023 | ✔ | T1: historical journal (Lund); it is a debate article, so check its review status | medium |
| [18] | No 1867–69 figures; early counts incomplete | [SCB](https://scb.se/hitta-statistik/artiklar/2013/sa-paverkade-utvandringen-till-amerika-sveriges-befolkning) | 2013-08-28 | ✔ | T2: national statistics agency's secondary overview article | high |
| [19] | Primary population and emigration tables 1868 | [SCB, BiSOS A Befolkning 1868](https://share.scb.se/ov9993/data/historisk%20statistik/BISOS%201851-1917%2FBISOS%20A%20Befolkning%201851-1910%2FBefolkning-A-1868.pdf) | 1868–70 | abs | T1: official contemporary statistics | — (unread) |
| [20] | Papers more than 100 years old free to read | [Kungliga biblioteket, Svenska tidningar](https://tidningar.kb.se/om-tjansten/about-svenska-tidningar) | n.d. | ✔ | T1: the holding institution on its own service | high |
| [21] | Postponement; "marginal but sufficient"; archive holdings, OGL | [Met Office Library & Archive](https://www.metoffice.gov.uk/research/library-and-archive/archive-hidden-treasures/d-day) | n.d. | ✔ | T1: national weather service on its own archive | high |
| [22] | Teams, Krick, Petterssen, Blacksod "crucial" | [Met Office blog](https://www.metoffice.gov.uk/blog/2026/how-accurate-was-the-movie-pressure) | 2026-09-24 | ✔ | T2: a popular blog without academic references (the researcher's proposal); T1 arguable, as the national weather service | medium |
| [23] | Reanalysis of 5–6 June; team splits | [ECMWF, "D-Day Analyses"](https://www.ecmwf.int/node/20967) | 2014-06-06 | ✔ | T1: intergovernmental weather centre's own reanalysis | high |
| [24] | Ship report on 4 June; go decision 04:30 on 5 June | [Royal Meteorological Society, MetMatters](https://www.rmets.org/metmatters/how-weather-forecast-made-history-d-day-landings) | n.d. | ✔ | T2: learned society's outreach page, unsigned, with references | medium |
| [25] | Blacksod report on 4 June by the keeper | [Sweeney, *Weather* 69(1) (MURAL)](https://mural.maynoothuniversity.ie/9221/1/JS_Weather%202014.pdf) | 2014-01 | ✔ | T1: peer-reviewed, but only a passing remark | medium |
| [26] | Maureen Flavin Sweeney; "saved D-Day" framing | [Irish Times](https://www.irishtimes.com/ireland/2023/12/18/irishwoman-whose-weather-forecast-changed-d-day-landing-date-dies-aged-100) | 2023-12-18 | snip | T3: news | medium |
| [27] | Petterssen biography; *Kuling fra nord* | [Store norske leksikon, "Sverre Petterssen"](https://snl.no/Sverre_Petterssen) | n.d. | snip | T2: signed encyclopaedia | medium |
| [28] | Lund 1676: frozen Kävlingeån crossed at 04:00 | [Kulturportal Lund, I. André](https://kulturportallund.se/en/th-battle-of-lund-december-4-1676/) | 2014 (upd. 2019) | ✔ | T3: municipal heritage portal, named author but no sources | medium |
| [29] | Lund: Dahlbergh's ice report; drowning (uncited) | [Wikipedia, "Battle of Lund"](https://en.wikipedia.org/wiki/Battle_of_Lund) | n.d. | ✔ | T3: Wikipedia | low |
| [30] | Kvarken and Åland crossings; dates | [Wikipedia, "Crossing the Gulf of Bothnia"](https://en.wikipedia.org/wiki/Crossing_the_Gulf_of_Bothnia) | n.d. | ✔ | T3: Wikipedia | medium |
| [31] | Stockholm daily series 1756–; data | [Bolin Centre (Moberg et al., *Climatic Change* 2002)](https://bolin.su.se/data/stockholm-historical-temps-daily) | 2002 | abs | T1: peer-reviewed series and university data centre | high (that the series exists) |
| [32] | 1708/09 the coldest European winter since 1500 | Luterbacher et al., *Science* 303:1499–1503 (URL not retrieved; seen via search summaries) | 2004 | snip | T1: peer-reviewed reconstruction | medium |
| [33] | Late Maunder Minimum 1675–1715 frame | Luterbacher et al., *Int. J. Climatology* 20:1049–1066 (URL not retrieved; seen via snippet) | 2000 | snip | T1: peer-reviewed | medium |
| [34] | 1739/40 rivals 1708/09 | [*Climate of the Past* 20:2219](https://cp.copernicus.org/articles/20/2219/2024/) | 2024 | snip | T1: peer-reviewed open access | medium |
| [35] | Nature weakened the army before Poltava | [Anusik, *Przegląd Nauk Historycznych* 19(1)](https://www.czasopisma.uni.lodz.pl/pnh/article/view/7113) | 2020 | abs | T1: peer-reviewed university journal (CC BY-NC-ND) | medium |
| [36] | Popular loss figures for 1709 | [Wikipedia, "Great Frost of 1709"](https://en.wikipedia.org/wiki/Great_Frost_of_1709) | n.d. | snip | T3: Wikipedia | low |
| [37] | Gustav II Adolf separated in fog and shot | [Den Store Danske, L. Jespersen](https://lex.dk/Slaget_ved_L%C3%BCtzen) | 2012-11-06 | ✔ | T2: signed national-encyclopaedia article (restricted reuse) | medium |
| [38] | Archaeology tests the Lützen accounts | [Schürger, PhD thesis, University of Glasgow](https://theses.gla.ac.uk/6508/) | 2015 | snip | T1: examined doctoral research with primary data | — (unread) |
| [39] | Mist delayed the start; smoke; weak eyewitness record | [Wikipedia, "Battle of Lützen (1632)"](https://en.wikipedia.org/wiki/Battle_of_L%C3%BCtzen_(1632)) | n.d. | snip | T3: Wikipedia | medium |
| [40] | Kronan: "strong gale", turn, open gunports | [Wikipedia, "Kronan (ship)"](https://en.wikipedia.org/wiki/Kronan_(ship)) | n.d. | ✔ | T3: Wikipedia, well referenced | medium |
| [41] | Kronan capsized, exploded, more than 800 dead | [Kalmar läns museum](https://kalmarlansmuseum.se/the-royal-ship-kronan/) | n.d. | ✔ | T2: the museum that holds the excavation | high |
| [42] | Kronan: turn without reefing; no wind mentioned | [VRAK, Statens maritima och transporthistoriska museer](https://www.vrak.se/en/explore/dive-deep-among-the-wrecks/1600-talet/1676-kronan) | n.d. | ✔ | T2: state maritime museum | high |
| [43] | 1601 and 1695–97 cooling, harvests, deaths; LIA overlap | [Huhtamaa, Stoffel & Corona, *Climate of the Past* 18](https://cp.copernicus.org/articles/18/2077/2022/) | 2022-09-09 | ✔ | T1: peer-reviewed, CC BY 4.0 | high |
| [44] | Weather diaries and rye records, LIA Finland | [Holopainen & Helama, *Human Ecology*](https://doi.org/10.1007/s10745-009-9225-6) | 2009 | abs | T1: peer-reviewed | medium |
| [45] | Jostedalsbreen maximum about 1750; Nigard and Tungøyane | [Jostedalsbreen nasjonalparkstyre](https://jostedalsbreen.no/en/historical-usage/) | n.d. | ✔ | T2: public national-park authority | high |
| [46] | Jostedalsbreen chronology revised | [Gjerde, Hoel & Nesje, *The Holocene* 33(11) (BORA)](https://bora.uib.no/bora-xmlui/handle/11250/3085972) | 2023 | abs | T1: peer-reviewed | medium |
| [47] | Armada storms reconstructed | [Douglas, Lamb & Loader, CRU RP6](https://a.storyblok.com/f/185167/x/ab9a1623f0/cru_rp6.pdf) | 1978 | abs | T1: university climate-research unit report by named climatologists | medium |
| [48] | Armada wreck timeline | [Royal Museums Greenwich](https://nmm.ac.uk/stories/topics/spanish-armada-history-causes-timeline) | n.d. | snip | T2: national museum | medium |
| [49] | Napoleon 1812: disease in the Vilnius grave | [EurekAlert release on Raoult et al., *J. Infect. Dis.*](https://www.eurekalert.org/news-releases/522535) | 2006 | snip | T3 relaying a T1 paper | medium |
| [50] | Kamikaze overwash deposits | [Woodruff et al., *Geology* (UMass PDF)](https://websites.umass.edu/woodruff/files/2018/01/23.pdf) | 2015 | snip | T1: peer-reviewed | medium |
| [51] | One deposit reinterpreted as river-borne | [Ladlow, Woodruff et al., *Natural Hazards* 99](https://ideas.repec.org/a/spr/nathaz/v99y2019i2d10.1007_s11069-019-03777-z.html) | 2019 | abs | T1: peer-reviewed | medium |
| [52] | 1872: weather sequence | [SMHI blog, J. Öberg](https://www.smhi.se/blogg/blogg/2022-11-11-150-ar-sedan-backafloden---katastrofen-som-odelade-skanes-kust) | 2022-11-11 | ✔ | T1: national weather service oceanographer | high |
| [53] | 1872: Denmark 3–4 m; Danish deaths; dikes | [Den Store Danske, J. Theilgaard](https://lex.dk/stormfloden_den_13._november_1872) | n.d. | ✔ | T2: signed encyclopaedia article by a meteorologist | high |
| [54] | 1872: about 300 dead in total; Falsterbo dikes | [Lund University](https://www.lu.se/artikel/backafloden-den-bortglomda-stormfloden-som-kan-lara-oss-framtiden) | n.d. | ✔ | T2: university outreach article | medium |
| [55] | 1872: Ystad about 2.0 m, Falsterbo 2.4 m; ≥23 dead in Sweden | [Hallin et al., *Water* 13(12):1697](https://www.mdpi.com/2073-4441/13/12/1697/html) | 2021 | ✔ | T1: peer-reviewed, CC BY | high (levels); medium (toll, possibly the same upstream as [54]) |
| [56] | 1872: synoptic reconstruction; reference flood | [Rosenhagen & Bork / Bork & Müller-Navarra, MUSTOK final report](https://www.bau.uni-siegen.de/fwu/wb/forschung/projekte/mustok/abschlussbericht_1_3_bork_muellernavarra.pdf) | 2009–2010 | snip | T1: research-project report and *Die Küste* paper by named oceanographers | medium |
| [57] | Gudrun: pressure, winds, return period, 7 dead, power cuts | [SMHI Kunskapsbanken](https://www.smhi.se/kunskapsbanken/meteorologi/stormar-i-sverige/gudrun---januaristormen-2005) | n.d. | ✔ | T1: national weather service | high |
| [58] | Gudrun: Hanö gust 42.4 m/s (read); Sturup belongs to 1983 (snippet) | [SMHI wind records, January](https://www.smhi.se/kunskapsbanken/meteorologi/svenska-vindrekord/hogsta-vindhastigheter-i-januari) | n.d. | ✔ | T1: national weather service | high |
| [59] | Gudrun: about 75 million m³ felled | [Skogsstyrelsen, "Rapport efter Gudrun"](https://www.skogsstyrelsen.se/globalassets/bruka-skog/skogsskador/rapport-efter-gudrun.pdf) | 2006 | snip | T1: national forest authority report | medium |
| [60] | Gävle 1998: 131 cm, 107 mm, city cut off | [SMHI Kunskapsbanken](https://www.smhi.se/kunskapsbanken/meteorologi/omfattande-snofall/snofallet-i-gavle-4-7-december-1998) | n.d. | ✔ | T1: national weather service | high |
| [61] | Gävle 1998: no deaths | [Sveriges Radio](https://www.sverigesradio.se/artikel/20-ar-sedan-snokanonen-lamslog-gavle) | 2018 | snip | T3: news | medium |
| [62] | Västmanland 2014: the fire area; no weather data for the fire days | [SMHI blog](https://www.smhi.se/blogg/blogg/2017-07-31-tre-ar-sedan-skogsbranden-i-vastmanland) | 2017-07-31 | ✔ | T1: national weather service | medium |
| [63] | Tuve 1977: rain one of seven factors | [SGI, Tuveskredet](https://www.sgi.se/vara-expertomraden/skred-ras-och-erosion/skred-och-ras/skred-i-sverige/tuveskredet) | n.d. | ✔ | T1: national geotechnical authority | high |
| [64] | Nyttårsorkanen 1992: gusts about 60 m/s | [MET Norway, "Vind over land"](https://www.met.no/vaer-og-klima/ekstremvaervarsler-og-andre-farevarsler/vaerfenomener-som-kan-gi-farevarsel-fra-met/vind-over-land) | n.d. | ✔ | T1: national weather service | high |
| [65] | Laki: Iceland population, excess deaths, mechanisms, weather | [Wieners & Hálfdanarson, *NHESS* 24:2971](https://nhess.copernicus.org/articles/24/2971/2024/) | 2024 | ✔ | T1: peer-reviewed, CC BY 4.0 | high |
| [66] | Drought 1780–83 before Laki; drought 1771–76; Stockholm summers | [Leijonhufvud & Retsö, *Climate of the Past* 17:2015](https://cp.copernicus.org/articles/17/2015/2021/) | 2021 | ✔ | T1: peer-reviewed, CC BY 4.0 | high |
| [67] | Laki's share in the Scandinavian crisis; referee caution | [Collet et al., EGUsphere preprint](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-5137/) | 2026 | ✔ (page and review) | T2 for now: preprint under major revision | low |
| [68] | 1771–73 sequence, prices, deaths; Vasey's 26 %; 1740–43; 1315–17; 1816 regional | [Dribe, Olsson & Svensson, Lund Papers in Economic History 138](https://lup.lub.lu.se/record/8001054) | 2015 | ✔ | T2: university working paper, not peer-reviewed | medium |
| [69] | 1770–1800 less cold; "cold early 1740s" | [Skoglund, *Climate of the Past* 18:405](https://cp.copernicus.org/articles/18/405/2022/) | 2022 | ✔ | T1: peer-reviewed, CC BY 4.0 | medium |
| [70] | Andrée: dates, position, gas loss plus icing | [Lantz, *Polar Record* 55(6)](https://www.cambridge.org/core/product/A2AC379FC918B2F0C37DA46F29B4A1AE/core-reader) | 2019 | ✔ | T1: peer-reviewed, CC BY 4.0 | high |
| [71] | Andrée: rain and fog iced the balloon down | [Svalbard Museum](https://svalbardmuseum.no/en/the-andre-expedition) | n.d. | ✔ | T2: museum | high |
| [72] | Andrée: fog warning; drag ropes lost | [Store norske leksikon, "Salomon August Andrée"](https://snl.no/Salomon_August_Andr%C3%A9e) | n.d. | snip | T2: signed encyclopaedia | medium |
| [73] | Andrée: reanalysis shows unfavourable winds (gist from a snippet; page blocked) | [Etling, *Meteorologische Zeitschrift* (DOAJ record)](https://doaj.org/article/be91602b94c14f1088980cece2dc00a6) | 2017 | snip | T1: peer-reviewed | medium |
| [74] | Andrée collection at Grenna since 1944 and SSAG ownership (DigitaltMuseum snippet); the page read names Jönköpings läns museum | [Grenna Museum](https://www.grennamuseum.se/en/?p=7965) | n.d. | ✔ | T2: the holding museum | medium |
| [75] | 1912 marathon: 34 of 68 dropped out; Lázaro; "unconfirmed" 32 °C | [Olympedia](https://www.olympedia.org/results/56648) | n.d. | ✔ | T2: an Olympic historians' database with named sources (one researcher proposed T3) | high |
| [76] | 1912 marathon: 30 °C | [AIMS, *Distance Running*](https://aims-worldrunning.org/documents/2012.e3.33-38.Stockholm.pdf) | 2012 | ✔ | T3: association magazine | low |
| [77] | Lázaro: competing theories on the cause of death | [Diário de Notícias](https://www.dn.pt/arquivo/diario-de-noticias/a-morte-ao-sol-de-francisco-lazaro-o-atleta-que-virou-lenda-11414142.html) | n.d. | snip | T3: news | low |
| [78] | Uppsala series: Burman and Celsius; 12 Jan 1722; journals at UUB | [Uppsala University](https://www.uu.se/institution/geovetenskaper/nyheter/2022/2022-01-11-celsiusjubileum-2022---300-ar-av-vadermatningar) | 2022-01-11 | ✔ | T2: university news item | medium |
| [79] | Uppsala series: uncertain before 1860; gaps before 1773 filled; no licence stated | [SMHI, Uppsala's temperature series](https://www.smhi.se/data/temperatur-och-vind/temperatur/uppsalas-temperaturserie) | n.d. | ✔ | T1: national weather service | high |
| [80] | Burman started, Celsius assisted; journals in old calendar | [Uppsala University, H. Bergström](https://celsius.met.uu.se/default.aspx?pageid=31) | n.d. | ✔ | T2: university page by the series' co-author | medium |
| [81] | Nordenskiöld's own account of the Vega (Norwegian translation) | [Runeberg, *Vegas reise*](https://runeberg.org/vegasreise/) | 1881 (digitised n.d.) | snip | T1 as a primary source; public domain | medium |

## Staleness map

These are historical claims, so most do not age. What ages is:
- **rights and access**: licence pages and archive terms;
- **revisions in the research literature**: the Jostedalsbreen chronology, rankings of cold winters, the D-Day reanalysis.

**How the dates were computed:** by `recon_kit.py staleness` from the ledger, with these windows:
- rights: 12 months;
- legend and climate context: 60 months;
- date and weather role: 120 months.

| Re-check by | Class | Claim |
|---|---|---|
| overdue (2009-03) | climate context | [32] 1708/09 the coldest winter since 1500: a 2004 source, already contested by [34]; re-check against the latest reconstructions before writing |
| overdue (2022-11) | weather role | [37] the fog at Lützen: an encyclopaedia text from 2012; read Schürger [38] |
| overdue (2024-01) | date | [25] Blacksod 3 or 4 June |
| overdue (2024-06) | weather role | [23] the D-Day reanalysis of 2014: check for newer ERA5 or C3S work |
| 2027-09 | weather role, climate context | [2] Bengtsson's ice and 1808/09 claims; [43] Huhtamaa |
| 2027-12 | rights | [20] KB Svenska tidningar terms |
| 2028-01 | legend | [17] Forsberg on emigration |
| 2029-11 and later | various | the remaining claims |

The earliest re-check date has already passed. Four claims are flagged as overdue, because their sources are older than the windows allow. None is wrong: they are flagged for a check against newer work before story 2 relies on them.
