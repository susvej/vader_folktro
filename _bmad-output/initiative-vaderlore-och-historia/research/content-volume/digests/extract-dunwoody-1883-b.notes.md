# extract-dunwoody-1883-b notes

- Source: Dunwoody, *Weather Proverbs* (1883), PG #74916. Slice: file lines **3771-7510**, read in full (Read tool, four passes). No scan pages exist, so `page` = file line of the saying's first line; `label` is empty throughout (no `[Pg N]` markers occur in this range).
- Sections covered: end of Insects/animals, Moon, Plants, Rain, Rainbows, Reptiles, Stars/Meteors, Snow, Sun, Thunder and Lightning, Trees, Wind, Years and Seasons, Months/Weeks/Days (incl. feast-day entries up to the first Saint Paul's day entries, line 7509). The entry for Saint Paul's day that starts at 7511 is outside the slice.
- **Rows: 866.** Figurative: 8. Dated (precision day/month/movable/season): 422 (day 115, month 185, movable 17, season 105).
- Images opened: none (no scan, e-text only). No lines too garbled to use.

## Method (honest caveat)
Rows were produced by a script over the verbatim text, with hand-written rules and overrides, then spot-checked against the full dated list:
- one paragraph = one row; verse lines joined with ` / `; **wrapped prose lines are joined with a space** (not ` / `), since the breaks are typesetting.
- A few paragraphs holding several sayings were split by sentence or by verse pair (e.g. 5358 sun/mock suns, 6776 ground-hog/Dorothea/cat, 6745 January 1st/2nd, 6725 Vincent/Paul, 7343/7348 Candlemas, 6933 May).
- `gloss` is a mechanical stub (heading + first words of the saying), not a written paraphrase. `theme`, `observable` and `season` are keyword heuristics from the section and text; treat them as approximate. `month`/`day`/`feast` were checked row by row.
- Attributions (`(Zuñi Indians.)`, `(German.)`, `(Scotch.)`, authors) went to `origin`; geographic ones (California, Kansas, Texas, Kent …) to `place`. Inline trailing attributions are also left in `text`; stand-alone attribution lines were removed from `text`. The Zuñi list of winds (lines 6013-6035) got origin "Indian (Zuñi …)" from the closing attribution.
- Season is set whenever a season word is in the saying, including when the season is the thing predicted ("expect a cold winter"). Filter on `precision` accordingly. A few rows (7184, 7125) take their month from the section heading only; `note` says so.
- `figurative` is only set for 8 clear cases (e.g. "make hay while the sun shines", "Marry the rain to the wind", "Winter finds what summer lays up").

## Excluded (no weather, or author's text)
Moon-planting rhymes (3896, 3908), moon table (4120-4147), NOTE paragraphs (4075, 5015), "Electricity" commentary (4684), cherry/pear/plum/nut-year rhymes (6337, 6433, 6450, 6456-6463), famine/harvest/earnings/sow proverbs (6377, 6389, 6418, 6488, 6502, 6510, 6518), "Winter Fire" (6671), "Do not abuse the year" (6573), Shakespeare curse (6206), comet-wine (5042). Line 4319 (berries) keeps the first sentence only; line 5370 (sun drawing water) first sentence only; 5329 (seamen's twilight rules) the four rules without the author's intro.

## Things the lead should know
- Heavy duplication inside this slice: the same saying recurs under several headings (Candlemas ×~12, Saint Paul's, Christmas/Easter, January grass, Martinmas SW wind at 7411 and 7482). Rows are kept per the one-row-per-attestation rule. Overlap with other Dunwoody slices (a, c) is likely at slice boundaries.
- Candlemas rows use 2 Feb, Michaelmas 29 Sep, Martinmas 11 Nov; Matthew's day taken as 25 Feb where the source says so (7476) and as 24 Aug at 7097 (printed under August, "(24th)"). "Dog days" has no fixed date and is `none`.
- Biblical (east wind, Luke xii) and Shakespeare/Virgil quotations are included with `origin` set; they are not folk sayings.
