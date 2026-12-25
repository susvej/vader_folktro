# extract-wander-12 notes

Slice: Wander, Deutsches Sprichwörter-Lexikon, filtered cuttings (weather, month, feast-day and weather-animal headwords).
- File 1 `wander01_1867.f.txt` (`wander-1867-v1`): read in full, lines 1–1479 (Abendroth … Glatteis, 35 headwords). 292 rows.
- File 2 `wander02_1870.f.txt` (`wander-1870-v2`): read in full, lines 1–2166 (Gregor … Laurentius). 259 rows.
- Total 551 rows; 84 `figurative: true`; 212 `observable: true`; dated (month, day, feast, season or movable) 394 rows, of which 134 have a fixed day.
- `page` = DTA image number, `label` = printed page, from each headword header or `=== page ===` marker.
- No images opened; no pages too garbled to use.

## Choices
- Skipped: starred (*) Redensarten, Wander's foreign-language comparison lines, comment paragraphs, and entries not about weather (religious Himmel proverbs, Hitze/Eis idioms about anger and trust where weather has no part, Gertrud/Georg farm-work calendar rules).
- Kept with a note, because they are date-tied season signs with no weather in them: cuckoo and swallow arrivals, storks, frogs, bees at Gertrud, Georg, Gregor, Jakobi (note says "no weather" or "season-calendar").
- Eis, Blitz, Donner, Hagel, Frost, Himmel, Gewitter, Hitze: many proverbs use weather only as a metaphor. They are kept and marked `figurative: true`. Eis, Blitz and Himmel hold the most such rows, so filter on `figurative` for the literal rules.
- Month rows that name no day get `precision: month`. `season` is empty on most of these (a slip in the extraction pipeline lost the season word; derive it from `month` if you need it).
- Entries printing two sayings in one line (e.g. 'Spater donner, früer hunger; früer donner, spater hunger') are one row.
- Gregor Amrum (Frisian) row has `lang: frr` and the printed German as `translation`.
- Wander's printed "Sanct-Jörgen (2. April)" in the Gregor entry is left as printed; Georg is normally 23 April.
- "Himmelfahrt" (Zu Himmelfahrt Sonnenschein …) is ambiguous (Christi or Mariä); marked movable without a day.
- Kunigunde/Cyprian thunder row uses 3 March (Cyprian 8 March in note). Virgilius frost row has no day (not given). "Märtyrertag" / "Vierzigritter" use 10 March, from Wander's note.

## Surprises
- Wander's text has the same sayings under several headwords (Hornung/Februar/Januar, Johannis/Johannistag, Jakob/Jakobi); each printed attestation is its own row, as the contract says.
- Whole-year farming rhyme (Elbing, Januar 16) kept as one row with month null.
