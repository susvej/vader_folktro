---
title: 'RT-01 summary: how far others have already tested weather sayings'
ticket: spike-how-far-have-others-already-tested-weather-sayings (id 1)
date: 2026-12-23
status: signed-off
---

# Summary: how far has this work already been done?

**The short answer: very little of it.** Plenty of sources *explain* weather sayings. Very few *test* them against data, and nobody tests them systematically across a whole collection. The one exception is Malberg's German book, which no one involved here has read (the builder decided on 2026-12-25 not to pursue it).

Full details:
- [survey-table.md](survey-table.md): 43 works, tiers confirmed by the builder 2026-12-23.
- [verdict-table.md](verdict-table.md): about 85 sayings with external verdicts.
- [leads.md](leads.md): leads for the follow-up spikes.
- [similar-work.md](similar-work.md): the full research report with sources.

## What exists

1. **Data-based verdicts are few.** About 11 sayings have one.
   - **SMHI** has 7. Its "Kuriosa om väder" series has exactly 10 articles; 7 test a belief against named station series, and all 7 verdicts are *stämmer inte*. The beliefs: Anders slaskar, Fruntimmersveckan, cold winter → warm summer, cold spring → warm summer, poor summer → better summer, Trettondagsblida, weekend rain.
   - **NOAA** has 1 (Groundhog Day) and the **Met Office** has 1 (April showers).
   - **Matczak et al. 2020** is the one peer-reviewed study. It scored 28 Polish temperature proverbs on 20 stations over 62 years and found mostly low skill that declines over time.
2. **Malberg's *Bauernregeln aus meteorologischer Sicht*** (Springer, 3rd ed. 1999 / 4th ed. 2003) claims to compare more than 400 German rules with observations. It is the only systematic corpus test found, and it is probably the hidden source of the German "60–70 %" Siebenschläfer figures. Nobody has read it. Decision 2026-12-25: the builder chose not to pursue it, so no library copy will be sought.
3. **Expert-assertion verdicts are common.** Met Office, DWD, Yr/NRK (MET Norway meteorologists), SVT and the Norwegian, Danish and Finnish press rate about 45 more sayings. They give a physical explanation but no data.
   - Across languages the sources agree. Short-range sky, sea and animal signs (red sky, halo, "sol i sekk", swallows, pine cones) are rated *stämmer* or *stämmer delvis*.
   - Calendar-day and long-range rules are rejected.
4. **Older systematic work exists, but it is not data-based.** Following up the Library of Congress reading list found three such works:
   - Garriott's 1903 US Weather Bureau bulletin, which gives the weather service's official position.
   - Whitman's 1948 thesis, in which a jury judged 153 proverbs against physical principles: 87 true, 23 false.
   - Spencer's NWS sheet (1954, reissued by NOAA in 2005).
   - Humphreys' 1911 article: a Weather Bureau physicist's physical justification of about 30 sayings.

   They draw the same line as the modern sources: physical sky signs partly hold, while calendar and animal lore fails. None of them checks a saying against observations.
5. **What nobody has done:**
   - No Nordic weather service (DMI, MET, FMI) publishes an official verdict. The one DMI page is self-declared humour.
   - **No one has tested any single Swedish märkesdag rule against data.** That includes Sjusovardagen, Kyndelsmäss, Mattias and Larsmäss.
   - No app tests sayings.
   - No one has tested short-range signs such as red sky against observations. Even the Met Office only explains them.

## What this changes

**E3, collecting sayings**
- Spikes 1.2 and 1.3 do **not** shrink. No ready-made, verdict-bearing corpus exists in Swedish.
- The collections to use are Hildebrandsson, Bondepraktikan 1662, Inwards, Dunwoody and Hodne. These are primary lore sources, not verdict sources.
- Take sayings from these primary sources, not from SMHI's or anyone else's pages. This keeps us clear of NFR-LIC-02.
- Malberg and Nyberg are not pursued (builder's decision, 2026-12-25).

**E4, testing sayings**
- Prior work settles fewer sayings than the brief hoped.
  - **About 7 Swedish sayings** can take an SMHI T1 external verdict now (testability class 3). We would still show our own analysis first and then cite SMHI (FR-TST-12).
  - About 45 more have an expert-assertion verdict. Under FR-TST-03 a T1 or T2 assertion "can be enough", but we should record its basis as *assertion*.
- **The calendar-day rules are untouched ground, and our natural first own tests.** Sjusovardagen on 27 July is already the brief's example. The Uppsala and Stockholm series can do this.
- **Use Matczak 2020 as the method template.** Code each prediction 0/1, score it with Heidke skill or hit rate against climatology, and compare periods. This also directly supports FR-TST-10 ("held better then than now"), because Matczak found accuracy falling over time.
- Test **"Rain before seven, fine by eleven"**: the Met Office contradicts itself on it. Add **red sky** as an observation-protocol candidate, because no one has data on it.
- Store German "%" figures as "DWD states", with basis *citation*. Malberg will not be read (builder's decision, 2026-12-25).

**Sign-off actions for the builder**
1. Confirm or change each proposed tier in survey-table.md. Done 2026-12-23: all confirmed unchanged.
2. ~~Search LIBRIS manually for Nyberg's *Vädermärken att lita på*.~~ Dropped: the builder decided on 2026-12-25 not to pursue Nyberg or Malberg.

---

**Sign-off:** I have reviewed the proposed tiers and this summary. x Approved ☐ Approved with changes (noted in survey-table.md)
Builder: Susanne  Date: Dec 23 2026_
