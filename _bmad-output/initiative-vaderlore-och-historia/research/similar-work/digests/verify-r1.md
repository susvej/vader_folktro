# Verification digest: spot-checks of load-bearing claims

Accessed 2026-12-23. Validation level: normal (load-bearing claims only). Each check was a fresh page read by a separate fetch, not a reuse of the researchers' digests.

## V1. SMHI "Kuriosa om väder": complete article list
- The rendered hub page lists 8 articles. The "Ladda fler artiklar" button is client-side and cannot be followed.
- The SMHI sitemap (https://www.smhi.se/sitemap1.xml.gz, unpacked locally) lists **10** articles under /kunskapsbanken/meteorologi/kuriosa-om-vader/:
  1. anders-slaskar-julen-braskar
  2. bondepraktikan
  3. fruntimmersveckan
  4. ger-en-kall-var-en-varm-sommar
  5. ger-en-kall-vinter-en-varm-sommar
  6. hur-blir-sommarvadret-aret-efter-en-dalig-sommar
  7. om-ordet-vader
  8. red-sky-at-night---sailors-delight
  9. trettondagsblida-och-marknadsblida
  10. vadret-per-veckodag
- Article 10 was not read in round 1 or round 2. It was read in this check (V4).
- Status: **verified**. The series is closed at 10 articles as of 2026-12-23.

## V2. SMHI "Anders slaskar, julen braskar"
- Re-read: Norrköping-Sörby, daily mean temperature and snow cover, 30 Nov vs 24 Dec, 1961–1991.
- Result: 11 years match, 12 do not, 8 unclear. The verdict is that the saying is unreliable as a forecast.
- The page also makes a qualitative claim about Falsterbo: the first half holds about 9 in 10.
- No author, date or licence is shown. Photos are credited "Bildbyrå".
- Status: **verified**. It matches digest sv-r1-1.

## V3. SMHI "Trettondagsblida och marknadsblida"
- Re-read: Jokkmokk, daily maximum temperature, 1961–2006. Days with Tmax ≥ 0 °C on 5–7 Jan are compared with neighbouring 3-day windows. The market week is compared with the weeks before and after.
- Result: no support. 5–7 Jan had 14 mild days (about 10 %), against 127 in the comparison windows.
- Status: **verified**. It matches digest sv-r2-1 and resolves that digest's unclear "127".

## V4. SMHI "Vädret per veckodag" (new in this check)
- Belief tested: weekends are rainy and weekdays sunny.
- Data:
  - Sunshine hours per weekday at Norrköping, Växjö and Umeå, 1983–2005.
  - Precipitation per weekday and month at Stockholm, 1961–2012, with counts of days ≥ 1 mm.
- Result: no significant weekday effect. One outlier is consistent with chance at two standard deviations.
- No author or date is shown. Tables are credited "Bild: SMHI".
- Status: read directly, single source. As an SMHI data page it is classed the same as V2/V3.

## V5. SMHI terms of use for website content
- Page: https://www.smhi.se/om-smhi/om-webbplatsen/upphovsratt-pa-smhis-webbplats (updated 2025-04-25).
- What it says, paraphrased:
  - Text and images are protected by copyright.
  - Photos are generally **not** free to use.
  - Charts and maps produced solely by SMHI may be reproduced unedited, credited "Källa: SMHI".
  - Linking is allowed.
  - Facts and quotes may be reused with "källa: SMHI", headline and date.
- Open data terms: https://www.smhi.se/data/om-smhis-data/villkor-for-anvandning (updated 2026-06-15). Open data is CC BY 4.0, with source named and changes stated. This covers open data only, not website text or photos.
- Status: **verified**. It confirms the brief's NFR-LIC-02 reading (no copying of text or photos; facts and short quotes with attribution).

## V6. Matczak et al. 2020, abstract
- Source: Semantic Scholar API record for DOI 10.1175/WCAS-D-19-0086.1. The abstract text was returned in full.
- Title: "Temperature Forecast Accuracies of Polish Proverbs", *Weather, Climate, and Society*, 2020.
- Authors: Matczak, Graczyk, Choryński, Pińskwar, Takács.
- Method: more than 2,000 proverbs collected; 28 temperature proverbs with concrete predictions analysed. Tested against 20 stations in Poland and neighbouring countries, 1951–2012, using Tmin/Tmax/Tmean. Predictions coded 0/1 and scored with the Heidke skill score and share fulfilled. Generalized linear mixed models for space and time.
- Result: the best proverbs are fulfilled in up to 79 % of cases. Accuracy decreases over time and increases toward the east and north. The authors link this to post-war border shifts and migration.
- Access: closed according to Semantic Scholar. Cited by 3 papers according to Semantic Scholar.
- Status: **verified** for the abstract-level claims. The "3 of 28 above 50 %" and "St Matthew about 83 %" figures come only from secondary snippets and conflict with the abstract's 79 %. They stay **unverified** and are not used.

## Not verifiable this run
- Library of Congress Everyday Mysteries (red sky, groundhog). Every automated route failed: 403 on loc.gov, 404 on the json and memory variants, and the Wayback Machine was unreachable. **The builder needs to read it in a browser.**
- DWD's percentages for Siebenschläfer and Schafskälte. Three DWD articles read directly state them, but none names a station, period or source. They are recorded as "DWD states". They are not verified as data.
- Met Office "no 40-day St Swithin spell since 1861". On the Met Office page itself it is an unsourced "since records began"; the 1861 figure comes only from press quotes.
