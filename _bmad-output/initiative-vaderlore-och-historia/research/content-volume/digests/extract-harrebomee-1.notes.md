# extract-harrebomee-1 notes

- Read: whole file `corpus/harrebomee-1/harrebomee-1.gemini.txt` (5781 lines), pages 99, 131, 136, 174, 185, 226–230, 235, 255, 256, 260, 270, 343, 344, 348, 378–380, 386, 412, 416, 417, 419, 421, 423, 444, 462, 463, 471, 472, 508/509, 540, 556–559.
- Rows: 145. Figurative: 59. Rows with precision other than `none`: 42. Rows with a fixed month and day: 16 (Lichtmis 2 Feb ×2, Matthijs 24 Feb, Nieuwjaar ×2, Lucie 13 Dec ×4, Johannes 24 Jun, Andries 30 Nov, Kersmis 25 Dec ×6 incl. "Kersmis" frost/snow rules).
- Validator: 145 rows, 0 problems.
- Images opened: none.
- Tesseract-fallback pages (two columns interleaved, lines run together): 131 (APRIL), 230 (DAG), 256 (DONDER), 509 (KERSMIS). Rows from them carry a `note`. Page 509 is marked label 508 but the running head says p. 396; I used the marker as the brief says.
- Page 131 (April) is a two-column page whose column order was partly reconstructed; the March/April/May rules may have neighbours that were lost in the interleaving.
- Source cross-references "(Zie X.)" print a saying again under another headword. I made a separate row for each repeat (about 20 rows; they say "cross-reference" in `note`). A lead who wants unique sayings should de-duplicate on `text` prefix (e.g. "Wast de dag", "Zoo menige vorst in Maart", "Van Sinte Lucie tot Kersmis", "Met Nieuwjaar", "Waar rijst er ooit", "Hij is den donder ontloopen", "De donder moet binnen drie dagen", "Verrot mijn hooi").
- Variants of one saying (Mei koel en nat / koel en wak / Maart droog en April nat) are 3 rows.
- Skipped on purpose: the many "donder" idioms where donder = devil/expletive (De donder tegen zijne moeder, Hard tegen hard zei de donder, etc.); similes of speed or looks (snel als de bliksem, zoo blaauw als de hemel); non-weather cuckoo/cock/crow proverbs; "'s Morgens bont, 's Avonds stront" (AVOND, unclear if weather); day-length rules are kept (calendar theme, marked daylight lore) though not strictly weather.
- Dated sayings in this slice are mostly Candlemas, Matthias, Andrew, Lucy, John, Christmas, and March/April/May month rules. The dictionary's own source lists carry date stamps (e.g. "2 Febr."), those are Harrebomée's source-reference dates, not saying dates, and were ignored.
- Several sayings have the explanatory gloss in [brackets]; I put the saying and the bracketed folk-gloss in `text` when the gloss states the weather rule (Lichtmis, dagen lengen, vorst heeft een gat, regen/zon-kermis in de hel).
- Page 462 starts mid-entry (a proverb about colds and the 1740/1828 winters); the saying itself is on page 461 which isn't in the slice, so it was not extracted.
