# extract swainson-1873-b notes

- Range read in full: pages 105-208 (corpus/swainson-1873/swainson-1873.gemini.txt, lines 3706-7657).
- Rows: 629. Figurative: 0. Precision day: 361; month: 112 (473 dated by day or month); the rest are movable (weekday/Christmas-weekday/moon-weekday) or undated (sun, moon, stars).
- Validator: 629 rows, 0 problems.
- Garbled pages: none unusable. Page 178 is a Tesseract fallback (Christmas/Easter proverbs, "Fina a Nadal", Christmas weekday rhymes): rows flagged in `note`. No page images opened.
- Page labels equal page numbers throughout (label = page).
- Structure: pp.105-109 May and June-May months; 109-186 days by month (May-Dec with feasts), 183-184 agricultural day rules (sowing; skipped), 185-187 days of the week; p.188-190 blank / "Part II" title; 191-197 sun (red sunrise/sunset); 198-208 moon (new moon, halo, aspect, change-of-moon weekday); p.208 starts stars and meteors (only 1 saying read before range end).

## Judgement calls
- Skipped as non-weather: sowing/harvest-timing advice by saint's day (St Didier, St Gengoult etc.), pure feast lists (pp.183-184), daylight-length rhymes (St Lucy, St Thomas), wine-tasting at Martinmas, goose lore, moon-and-sowing rules (pp.204-206), Husbandman's twelve-day sun list days 4-12 (only days 1-3 kept; outcomes are not weather).
- Skipped literary and classical quotations (Virgil Georgics, Shakespeare, Decker, Gospel of Matthew, Lydgate, Hudibras): not folk sayings. Latin proverbs credited to Buchler/Bucelinus/Brand were kept.
- Kept ~15 low-confidence rows (obscure weather link, e.g. "St Urban ... dernier marchand de vin", "La lune est perilleuse") with a `note`.
- A few rows are prose beliefs in the author's words (Albania, Flanders, Belgium glass of water, Pennant's Highlanders): kept as sayings per brief.
- Multi-clause rhymes covering several dates (Morbihan 5 May/15 Jun/St Barnabas; Gard and Milan Laurence/Assumption/Bartholomew; Loire Medard/Barnabas) are one row when printed as one rhyme, split only for Morbihan. Date field is the first feast named.
- Christmas-weekday poem (Brand, MS Harl. 2252) kept as one row per weekday with only the weather lines.
- Day and month tags for the "day after Holy Cross" (4 May), "Eve" rows (e.g. 28 Jun, 23 Jun, 18 Jun) follow the eve/day offset; "mi-Mai" = 15 May (approximate).
- Month sayings that also name another month (May-June, July-January, etc.) are tagged with the first month.
- Weekday sayings (Sunday-Saturday, moon change on weekday) have precision `movable`, month/day null.
