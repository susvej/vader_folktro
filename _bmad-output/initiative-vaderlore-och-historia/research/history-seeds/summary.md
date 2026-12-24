---
title: 'RT-10 summary: which history seeds hold up, and on what sources'
ticket: spike-which-history-seeds-hold-up-and-on-what-sources (id 1)
date: 2026-12-23 (extended 2026-12-24)
status: signed-off
---

# Summary: which history seeds hold up?

**The short answer: all four named seeds hold up, but none in the form popular history tells it.** In both open seeds the sources support weather that *enabled* or *shaped* events, not weather that *decided* them. Every popular retelling we checked overstates the weather's role.

**Beyond battles (added 2026-12-24),** the weather often *is* the event: a storm surge, a storm, a snowfall, a harvest failure. These seeds rest on stronger evidence, and most of them on station data.

Full details:
- [seed-sheet.md](seed-sheet.md): verdicts, sources with proposed tiers, dates, evidence, climate context, first-hand sources and rights, and a blank "confirmed by" column.
- [history-seeds.md](history-seeds.md): the full report, with legend-vs-fact notes per seed and 81 numbered sources. Section 7 covers the non-military events.

## The seed list for story 2

Story 2 writes up these seventeen seeds. Ten are wars, famines and the Little Ice Age; seven are other events:

| # | Seed | Verdict | Date precision | Evidence | Climate context |
|---|---|---|---|---|---|
| 1 | Karl X Gustav's march across the Belts, 1658 | confirmed | exact day (Julian) | documentary + ice model | Little Ice Age (Bengtsson citing Luoto) |
| 2 | Armfeldt's Carolean army, 1718–19 | revised | exact day, ±1 day (Julian and Gregorian) | documentary | none |
| 3 | The famine years, 1867–69 | revised | day / month / season / year | instrumental + documentary | none |
| 4 | The D-Day forecast, 1944 | confirmed | exact day | instrumental + reanalysis | none |
| 5 | Frost: the Russian crossing of the Kvarken ice, March 1809 | confirmed | exact day (Gregorian and Russian Julian) | instrumental + documentary | none |
| 6 | Frost: the Great Frost of 1708–09 and the Carolean army | revised | season | proxy + documentary | Late Maunder Minimum (Luterbacher) |
| 7 | Fog: Lützen, 1632 | revised | exact day (Julian) | documentary + archaeology | none |
| 8 | Little Ice Age: Finland 1601, after Huaynaputina | confirmed | season | proxy + documentary | Little Ice Age + volcanic (Huhtamaa 2022) |
| 9 | Little Ice Age: the great famine of 1695–97 | confirmed | years / season | proxy + documentary | Little Ice Age, volcanic link uncertain (Huhtamaa 2022) |
| 10 | Little Ice Age: Jostedalsbreen about 1750, farms lost | confirmed, conditional | decade | documentary + geomorphology | Little Ice Age maximum (park authority) |
| 11 | Disaster: Backafloden, the Baltic storm surge, 13 Nov 1872 | confirmed | exact day | instrumental + documentary | none |
| 12 | Disaster: Storm Gudrun, 8–9 Jan 2005 | confirmed | exact day | instrumental | none |
| 13 | Disaster: the Gävle snowfall, 4–7 Dec 1998 | confirmed | exact day | instrumental | none |
| 14 | Hunger: Laki and Iceland's famine, 1783–85 | revised | month / years | documentary + instrumental (Europe) | volcanic forcing, uncertain (Wieners & Hálfdanarson 2024) |
| 15 | Hunger: the Swedish famine, 1771–73 | confirmed | years / season | documentary + instrumental | none |
| 16 | Exploration: Andrée's balloon, July 1897 | revised | exact day | documentary + reanalysis | none |
| 17 | Science: the start of the Uppsala series, 1722 | confirmed | year (day unconfirmed) | instrumental | none |

**Seed 10 is conditional.** It goes ahead only after Gjerde et al. 2023 has been read, because that paper revises the glacier's chronology.

**In reserve:**
- Lund 1676 (frost; T3 sources only).
- The Spanish Armada 1588 (storm; non-Nordic fallback).
- **The Stockholm marathon of 1912.** Keep it if our own Stockholm daily series confirms a hot day; the cause of Lázaro's death is contested.
- The Västmanland fire 2014 and the drought of 2018, Tuve 1977, the New Year's hurricane 1992, 1816, 1740–43, 1315–17 and the Vega.

**Dropped:**
- **Kronan / Öland 1676:** the museums blame seamanship, not wind.
- **Køge Bay 1677, Svensksund 1790, the Winter War 1940:** no evidence of a weather role.
- **Vasa 1628:** not a battle.
- **Peipus, Napoleon 1812, Kamikaze:** non-Nordic, overstated or contested.
- **Vasaloppet / Gustav Vasa 1520–21:** no source says anything about weather.

## What changes for story 2

1. **Frame weather as "enabled, not decided"** in every story. In particular:
   - the island route in 1658, and Dahlbergh's role as "he later claimed";
   - cold, hunger and the storm together in 1719;
   - poverty and blocked relief alongside weather in 1867;
   - Blacksod as one important observation in 1944;
   - the fog shaping the king's death, not the battle, in 1632.
2. **Store the calendar beside the date.** Five of the ten seeds fall before 1753 under mixed calendars (Sweden Julian, Denmark and Norway Gregorian from 1700, Russia Julian). We suggest adding a `calendar` field to the FR-HIS-02 date model.
3. **Give tolls as ranges, saying what each figure covers.** This applies to Armfeldt (about 3,000 vs 4,273) and to 1695–97 ("more than a quarter", not "a third").
4. **Use "coincided with" wording for emigration in 1867–69.** Give no number until the BiSOS tables have been read.
5. **Rename the open seed** to "battles where the weather played a part". Add a theme, "events where the weather played a part", for the seven non-military seeds.
6. **Watch inflated numbers in the non-military seeds.** These include "1.5 m of snow" (measured: 131 cm), "a quarter of Iceland died" (newer figure: about 8,000 excess deaths), "32 °C at the marathon" (unconfirmed), and "Celsius started the series" (it was Burman, with Celsius).
7. **Nine seeds have instrumental evidence:** 1771–73, 1783 (in Sweden), 1809, 1867–69, 1872, 1944, 1998 and 2005, plus 1722 itself. These can link to the E1/E2 series. 1809 and the 1912 marathon can be checked against the Stockholm series in our own pipeline. Everything before 1722 is documentary or proxy only.

## Before writing each story

Read the sources that story's key claims rest on, where we saw only an abstract or snippet. The open questions are listed in the full report:
- Armfeldt: Hansson (2003) and a first-hand account.
- 1867–69: the BiSOS emigration figures.
- Lützen: the Schürger thesis.
- Jostedalsbreen: Gjerde (2023).
- D-Day: Blacksod, 3 or 4 June.
- 1872: where Enebuske's diary is held.
- 1722: the start day and calendar (Bergström & Moberg 2002).
- Andrée: who owns the collection (ask Grenna Museum).

## Sign-off actions for the builder

1. Confirm or change each proposed tier in seed-sheet.md, and fill in "confirmed by".
2. Check by hand in a browser the licences of GUPEA (Dahlbergh's diary) and KB Svenska tidningar (scan reuse). Both blocked automated reading.
3. Accept or change the seed list above. Seventeen seeds may be more than story 2 needs, so trim if you like.

---

**Sign-off:** I have reviewed the proposed tiers, the seed sheet and this summary. x Approved ☐ Approved with changes (noted in seed-sheet.md)
Builder: Susanne  Date: Dec 24 2026
