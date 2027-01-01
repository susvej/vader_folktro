# Test sheet: the 28 February sayings (story 4.8)

Drafted by Claude, 2027-01-01, for the owner's approval. Nothing has been computed and no
series has been read for these rules. The rules go into `tests-february.toml` and are
committed before any result.

## Shared rules (as January)

- T = daily mean, R = daily precipitation. hi / lo = top / bottom third of the 30 surrounding years.
- Rain: R >= 0.1 mm. Snow: R on a day with T < 0. Frost day: minimum <= -0.1. Thaw: maximum >= 0.0.
- SMHI spring: first of 7 days with T > 0.0, at the earliest 15 February.
- Two verdicts: today (Sweden, from 1961, at least 50 years) and historically (where said:
  se Uppsala / Stockholm, de Potsdam, en HadCET). Two Holm families of 12.
- Same alpha, minimum effect, verdict rule and period comparison as January.
- Variant "old calendar date" (+11 days) for fixed-date sayings.

## Testable (12)

| Day | Saying | Land | If | Then | Other variants | Judgement |
|---|---|---|---|---|---|---|
| 1 | Lark sings before Candlemas, is silent as long after | se | T 15 Jan-1 Feb hi | T 3 Feb-end of Feb lo | | Lark stands for mild weather (as mosquitoes did in January); "as long" set to the rest of February |
| 2 | Roof drips at Candlemas, early green | se | thaw on 2 Feb | SMHI spring starts early (lo) | Uppsala daily mean from 1722 | Green stands for spring |
| 3 | Blasius clear, warm summer | se | no rain 3 Feb | T Jun-Aug hi | | Clear = no rain |
| 4 | Ansgar rain-free, a fine year | se | no rain 4 Feb | R Apr-Sep lo | T Apr-Sep hi | "Vackert år" = dry summer half-year |
| 8 | Mosquitoes dance in February, lock up the fodder | de | T Feb hi | T Mar-Apr lo | spring starts late | Fodder lock-up = cold spring |
| 10 | Snow on Ash Wednesday, 40 more snowfalls | de | snow on Ash Wednesday | snow days, next day to 31 Dec, hi | at least 40 snow days (yes/no) | Movable feast; Tyrolean saying, Potsdam stands in |
| 11 | February cold and dry, hot August | de | T Feb lo and R Feb lo | T Aug hi | cold only; dry only; T Jun-Aug hi | Rare sign, expect a weak test |
| 14 | On Valentine's Day spring is near | de | (every year) | SMHI spring has started by 14 March, in more than half the years (exact binomial against 50 %) | 31 March | "Near" = within four weeks; this number decides the answer |
| 15 | Sigfrid: such weather for six weeks | se | T 15 Feb lo | T 16 Feb + 42 days lo | mild -> mild; rain -> wet | Same form as Karl (28 January) |
| 17 | Thaw in early February, a long spring | se | T 1-10 Feb hi | days from SMHI spring to SMHI summer hi | summer starts late (hi) | A mild February can start spring early and so lengthen it by itself |
| 24 | Rainy February, glorious summer | de | R Feb hi | R Jun-Aug lo | T Jun-Aug hi; Potsdam sunshine Jun-Aug hi | Glorious = dry |
| 25 | Freezes on Matthew's day, freezes for a month | en | frost day 24 Feb | frost days 25 Feb + 30 days hi | 25 Feb | Read as Matthias (24 Feb), as the existing verdict does. Historically needs HadCET daily minimum |

## Not testable (16)

| Day | Saying | Reason |
|---|---|---|
| 5 | The fox does not walk on the ice after Candlemas | Nothing measures whether ice bears; any frost or thaw limit would decide the answer |
| 6 | Agata: water in the channel, milk in the kettle | Outcome is milk yield; no data |
| 7 | Many drops in February, many buds in May | Outcome is plant growth; no data |
| 9 | Long icicles at Shrovetide, long flax | Outcome is the flax harvest |
| 12 | Sun on Eulalie, many apples and cider | Harvest |
| 13 | Dry Lent, good year | Harvest |
| 16 | Sun on Juliana, the peas ripen | Harvest |
| 18 | Strong north winds, blessing in the barns | Harvest; no wind direction |
| 19 | The lark must be on the heath in February | About the bird's arrival; no phenology |
| 20 | February: "had I January's power..." | A figure of speech; classed not testable |
| 21 | No north wind in February, it comes in March | No wind direction. A cold stand-in would repeat the 4.4 test mild February, cold March |
| 22 | At Petri chair the stork and swallows come | No phenology (keeps its external verdict) |
| 23 | Thunder in February, throw the barrels on the dungheap | No thunder data; outcome is the wine harvest |
| 26 | After Matthew's no fox will run over the ice | As day 5 |
| 27 | February fog, May frost | No fog data |
| 28 | February not wet, grass everywhere | Outcome is grass growth |

## New compared with January

| New | Why | Note |
|---|---|---|
| Movable feast | day 10 | Easter computed (Gregorian) |
| SMHI summer (5 days with T >= 10.0) and spring length | day 17 | Definition checked at smhi.se |
| Share test on a date (spring started by) | day 14 | Form of Saint Prisca |
| HadCET daily minimum, 1878- | day 25 | Met Office, Open Government Licence, as the mean series |
| Potsdam sunshine hours | day 24, variant only | Already in the imported file |

Snow depth is not used: the only snow saying is about snowfall, counted as in January.

**Foreign series:** none needed for France, Spain or Poland. The three French sayings (days 6, 12,
23) are not testable, and February has no Spanish or Polish saying scheduled.
