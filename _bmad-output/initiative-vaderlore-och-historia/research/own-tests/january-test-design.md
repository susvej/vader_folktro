# Test design: the 31 January sayings (for story 4.4)

Drafted by Claude with the owner, 2026-12-27. A design in theory: no test has been run, and no rule or threshold has been checked against data. Fix every rule and threshold before looking at any result.

## Method

- Each saying becomes "if X, then Y" in numbers. Compare how often Y follows X with how often Y happens anyway.
- "Warm", "cold", "wet" and "dry" mean the top or bottom third against the normal of the surrounding 30 years, so that a warming climate does not decide the answer. Proposed: decide per test if another threshold fits the wording better.
- Where the data lack what the saying names (cloud, thunder, mosquitoes), a stand-in is used and the verdict says which.
- A single weak hit does not earn "Stämmer": with 17 tests and several variants each, some will look true by chance.
- Every verdict states method and uncertainty (NFR-RIG-01).

## Dates

For every saint's-day saying, run both:

- **Today's date** of the day.
- **Original day:** the Julian date as it falls in today's calendar, 10 days later before 1700 and 11 days later from 1700 to 1753 (13 January becomes about 24 January).

The recorded years (1859 to 1986, all 31 have one) show when a saying was written down, not how old it is. Check which calendar each data series uses before shifting. Some sources (Catholic countries after 1582) may already mean the Gregorian date.

## Periods

- **Then:** from the start of the series to 1900. **Now:** 1961 onwards.
- Require about 50 years in each.
- Mention a difference between them ("held then, not now", or the reverse) only when it passes a test of its own.
- Temperature starts in 1722 (Uppsala) and precipitation in 1836, so nothing can be said about earlier centuries.

## Country

- Test a saying **where it was said** and **in Sweden**.
- Use the region the source names; the language alone does not show the country ("German" includes Austrian wording; English entries in old collections may be translations). Do not test a likely translation on the translating country's weather.

## What is shown

- Main verdict, chosen in advance: Sweden, today's date, the recent period.
- For a foreign saying, the result where it was said always gets a line.
- Period and original-date results are mentioned only when they clearly differ.

## Testable with data in the project or its foreign counterparts (17)

| Day | Saying (source language) | If | Then |
| --- | --- | --- | --- |
| 1 | Rain on New Year (sv) | Rain on 1 and 2 January | Wet August and September (hard harvest) |
| 2 | Macarius (de) | Dry or wet on 2 January | Same in September |
| 4 | 4 January (en) | Warm or wet that day | Same in November |
| 6 | Snow at Epiphany (sv) | Precipitation below 0 °C before 6 January | About as much again afterwards |
| 8 | 8 January (en) | Warm or wet that day (the source splits forenoon and afternoon; daily data cannot) | Same in May and June |
| 11 | New-moon weather (sv) | Weather at the January new moon (computed) | Same at the next three new moons |
| 13 | Knut (sv) | Freezing from 13 January with no thaw before 2 February | Late spring frost |
| 15 | Mosquitoes at Habakkuk (de) | Mild 15 January | Long, cold late winter |
| 16 | The mole (de) | Mild January | Winter lasting to May |
| 17 | Thunder in January (de) | Mild January | Severe cold later |
| 18 | Petri stol (la) | Freezing on the day | Ice conditions for 40 days |
| 19 | Hindrik (sv) | Every year | 19 January finer than the days around it |
| 22 | Vincent and Lars (de) | Very cold 22 January | Very hot 10 August |
| 25 | Antonius and Paulus (de) | Freezing on 17 January | Thaw on 25 January |
| 26 | Polykarpus (sv) | Cold 26 January; also mild and wet | Warm summer; cold and dry summer |
| 28 | Karl (sv) | Weather on 28 January | Same kind of weather for 7 weeks |
| 29 | Dry January (sv) | Dry January (and the reverse: wet) | Wet summer (dry) |

## Not yet testable (14)

| Group | Days | Needed |
| --- | --- | --- |
| Thunder, fog, snow depth | 24, 30, 31 | Station observations; coverage not checked |
| Harvest ("a good year") | 10, 14, 23, 27 | Harvest statistics; not checked. Do not stand in weather for harvest |
| Skip | 3, 5, 7, 9, 12, 20, 21 | Storm damage, woodpecker, description, deaths, evening star, tree sap, wormy fruit |

## Data

- In the project: Uppsala temperature from 1722, Uppsala precipitation from 1836, Stockholm temperature from 1756 (`data/`).
- To research first (coverage and licence, not checked): long daily series from Germany's weather service, and an English daily temperature series from the 1700s. Germany and England cover all foreign sayings among the 17 except the Latin one, which is tested in Sweden only.
