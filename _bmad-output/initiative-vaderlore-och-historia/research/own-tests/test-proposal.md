# Proposal: which sayings get our own tests (story 4.4, OQ-05)

Written 2026-12-27, before any result has been computed. Nothing below has been run.

## Do we have the data?

Yes. `data/derived/` holds only calendar-day means, but `data/raw/` holds every day of every
year, and `src/vaderlore/series.py` already reads it. No new download is needed.

| Series | Days | Note |
| --- | --- | --- |
| Uppsala temperature | 1722-01-12 to 2025-12-31, none missing | Before about 1800 some days come from other stations, many from Stockholm, so the two series are not independent then |
| Stockholm temperature | 1756 to 2026-12-23, 7 missing | |
| Uppsala precipitation | 1836 to 2026-08-31, none missing | A "day" runs 06 to 06 UTC |

## Candidates

"Earlier verdict" is what the sources we have recorded say.

| | Saying | Testbart (short) | Data, about how many years | Earlier verdict |
| --- | --- | --- | --- | --- |
| **A** (chosen) | Om februari är mild, kan man vänta många frostnätter | After a warm February, March is cold more often | Temperature, 300 | Spencer: partly; others: no |
| **B** (recommended) | Var det regn sjusovaredan, blev det regn sju veckor | Rain on 27 July, then more rain days than normal in the next 7 weeks | Precipitation, 190 | Yr, TV 2: no (no data shown) |
| **C** (recommended) | Om Anders braskar, så slaskar julen | Cold 30 November, then warm 24–26 December | Temperature, 300 | SMHI: no (1961–1991, opposite form) |
| **D** (recommended) | Kalter Winter, heißer Sommer | Cold Dec–Feb, then warm Jun–Aug | Temperature, 300 | SMHI, SVT: no |
| E | Om det frös på vid Knut … | Frost from 13 January with no thaw to 2 February, then late spring frost | Temperature, 300 (daily means only, so "frost" is a stand-in) | wetter.de: partly |
| F | Petri stol | Frost on 18 January, then 40 cold days | Temperature, 300 | wetter.de: partly |
| G | Dry January gives a wet summer | As worded | Precipitation, 190 | none looked up |

"Går sjusovaredan in med regn går den ut med regn" (one record, 1926) is not the seven-week
rule: read literally it is about the same day. We hold one rain total per day, so it cannot be
tested (owner, 2026-12-27).

Not offered: rowan berries and snow, groundhog and sunshine, "rain before seven" (no series
for berries, sunshine or hours). These keep their recipes. Bird and tree sayings need arrival
and leafing dates that we do not hold.

**Recommendation: A, B, C, D.** B is the story's own acceptance check. C is the best-known
Swedish one, and our series is about ten times longer than SMHI's test. D is spread across
languages. All four reuse one engine. E and F depend on a stand-in for frost.

E, F and G are also among the January rules below (13, 18 and 29 January).

## The January tests

`january-test-design.md` has 17 testable rules.

**Extra work**
- 17 Testbart claims and thresholds, each fixed and checked before computing.
- Each rule in up to eight variants: today's or original date, then or now, Sweden or origin.
- Checking the calendar of every series, and computing new moons (rule 11).
- Two new datasets: parser, dataset description, checksum, credit text for each.
- 17 verdicts and Testbart lines in Swedish, and their review.

My estimate: two to three times the size of story 4.4 with A–D.

**Extra data** (checked by one web search each, not downloaded)

| Series | Found | Not verified |
| --- | --- | --- |
| England temperature, [HadCET daily](https://hadleyserver.metoffice.gov.uk/hadobs/hadcet/data/download.html) | From 1772; Open Government Licence 3.0 on the [CEDA record](https://catalogue.ceda.ac.uk/uuid/b621ef77b07d3c8e116b5b31fd5eb92b/) of an earlier version | Licence of the current version |
| England precipitation, HadEWP daily | Nothing | Start (I believe 1931) and licence. If 1931 is right, English "wet" rules have no "then" period |
| Germany, [DWD daily station data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/DESCRIPTION_obsgermany-climate-daily-kl_en.pdf) | CC BY 4.0; temperature and precipitation | How far back each station goes |

**Recommendation: a story of its own after 4.4.** 4.4 is high risk and needs an expert to read
the method first. Better to have the method accepted on four tests before using it on 17.

## Who does what

| Part | Options | Quality risk | Saving and recommendation |
| --- | --- | --- | --- |
| Statistics, per-year tables | Script | Low | **Script.** Claude never reads the data |
| Testbart, thresholds, verdict rule | Claude; Gemini second opinion; local model | Claude low–medium; Gemini medium; local high | **Claude**, you approve. Small amount of text |
| Code (engine, importer, pages, tests) | Claude (Sonnet); local model; Gemini | Sonnet low–medium; others high | **Claude Sonnet.** This is the main usage |
| Numbers in verdict and page text | Script from templates; Claude | Script low | **Script**: no copying mistakes, no usage |
| Swedish analysis and Testbart wording | Claude; Gemini draft; gemma4 | Claude low; Gemini medium; gemma4 high (weak Swedish) | **Claude**, a few sentences per test |
| Method sheet for the expert | Claude with script-filled numbers; Gemini | Claude low; Gemini medium | **Claude**, one sheet (test A) |
| Extra check before publishing | Expert reader; Gemini critique (small cost, no Claude usage); Claude reviewer agents (high usage) | Expert low; Gemini medium; agents low–medium | **Expert**, plus Gemini on the method sheet if you want. No reviewer agents unless you say |
| Other sayings with the same claim | Existing motif links (script); bge-m3 proposals | Script low | **Script**; no new matching |
