# extract-swainson-1873-a notes

- Slice: `corpus/swainson-1873/swainson-1873.gemini.txt`, `=== page 1` to `=== page 104` (file lines 1-3705), read in full.
- Pages 1-16 are front matter, contents, list of works: no sayings. Sayings start at p.17 (The Year); the slice ends mid-May (p.104, "MAY. Cold").
- Rows: 590. Figurative: 12 (swallow/spring proverb versions plus a few general ones). Rows with a month: 409; with a fixed day: 186; movable (Easter/Shrovetide/Ascension/Whitsun/Trinity/Corpus Christi/"lune rousse"/weekday rules): 101; season-tied: 90.
- Images opened: 0. Page 41 is `tesseract fallback` (Digges New Year's Day-by-weekday rules); read text looked clean, no garbled dates.
- Pages unusable: none.

## Judgement calls
- One row per printed version: a proverb printed in several languages (e.g. swallow, "As the day lengthens", St Paul 25 Jan, Candlemas) gives one row per printed version. A foreign saying plus the source's own "i.e." translation is one row.
- Origins and places both filled from the source's attribution (`place` = `origin`).
- Left out as not weather: fruit/acorn/nut-year sayings, sowing and planting advice, day-length-only rules (cock's stride, Candlemas candles), cuckoo/swallow arrival dates, saint-day lists without weather, leap-year omens about animals, Egyptian days, tales (Andalusian Borrowing Days story).
- Kept (marked in `note`): a few day-length lines, e.g. "Um Neujahr hat der Tag einen Hahnenschritt gewonnen" (p.43); lead may drop.
- Digges 1596 New Year's Day-by-weekday forecasts (pp.41-42, 7 rows) are general weekday rules, not one year's forecast, so kept as movable (month 1, day 1, weekday-dependent); they mix weather with wars/disease.
- Lloyd's "Diall of Daies" prose rules (Jan 2/4/8/9/10/11/12 show other months' weather) kept as rows with the date.
- Multi-date sayings: only the first date recorded, others listed in `note` (e.g. Clement/Peter/Urban/Bartholomew; Antony-Sebastian-Blasius; Georget/Marquet/Phalet).
- Spanish San Matias saying gives 5 March (Spain) in the source, so dated 3/5; Swedish "Steel Nights" 20-28 Feb recorded as month 2 only; Faoilteach 11-15 Feb month 2 only.
- 'Day after Blasius' rows dated 5 Feb; Blasius 4 Feb per the book's heading (the Blaise row on p.65 is under 4 Feb). Old Lady-day (6 Apr) noted as old style.
- `feast` is blank for month-only rows. Rows with `[bracketed]` explanations or "i.e." text from the book are kept verbatim in `text` where they interrupt the saying.
- Page numbers = scan marker numbers; label equals page throughout this slice.
