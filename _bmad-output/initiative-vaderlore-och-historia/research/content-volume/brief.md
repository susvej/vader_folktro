# Spike 6 brief: weather-saying extraction

Run folder: `_bmad-output/initiative-vaderlore-och-historia/research/content-volume/`
Approved plan gate: 2026-12-24 (see `claims.md`, first decision line).

## Decision this serves

How many traditional **weather sayings** do the vetted sources hold in total (owner priority 1, decided 2026-12-24), and of those, how many are tied to a calendar date, month or season, and how are they spread over the year? This answers assumption A-03 ("there is enough dated content to fill 365 days") and leads to a fill-or-shrink recommendation for the year schedule.

**The date does not decide whether a saying counts.** Extract every weather saying. When it is tied to a date, record the date.

## Extractor contract (every extraction subagent follows this)

You get one slice of source text (a file, or a page range of a file). Read **all** of it: use Read with offset/limit and go through it to the end. Don't stop at a sample. Extract every weather saying in it.

### What counts as a weather saying

A traditional saying, rhyme, rule, proverb, sign or belief that predicts, describes or explains weather or the seasons' weather. This covers:

- wind, rain, snow, frost, thunder and lightning, hail, fog and dew, clouds, sky colour (morning or evening red), rainbows, halos, sun, moon, stars, northern lights
- animal and plant signs (birds, insects, cattle, cats, frogs, blooming, the tree in leaf), and signs in the household or in the body (aching corns, soot falling)
- seasons, and the weather of a month or of the twelve days of Christmas
- calendar and feast-day lore (märkesdagar, Lostage, saints' days, "if it rains on St Swithin's day …")
- weather to harvest or crop rules ("a wet May …"), when the weather is the subject

**Include** short weather rules stated by the source author as folk tradition, even in prose ("The peasants say that if the cuckoo calls before the trees are in leaf, the year will be dry"). Give the text as it stands in the source.

**Mark `figurative: true`** (still extract) for proverbs that use weather only as a metaphor for human affairs ("Make hay while the sun shines", "Efter regn kommer solsken").

**Exclude:** the author's own scientific explanation, astrological day-by-day forecasts for one particular year, tables, and pure lists of saints' days with no weather in them.

### One row per attestation

One JSON object per line (JSONL), UTF-8. One saying as printed once in your slice is one row. If the same saying is printed twice in your slice (e.g. in two chapters), make two rows. If one entry holds two different sayings, make two rows. If a source gives a saying in its original language **and** a translation, make **one** row with the original in `text`, and put the translation in `translation`.

Fields (all keys present in every row; use `""` or `null` when empty):

| key | value |
|---|---|
| `source` | the source id you were given (e.g. `inwards-1898`) |
| `page` | integer page number N from the `=== page N ...===` marker (1-based scan position); for records use `null` |
| `label` | the printed page label X from the marker `(label X)`, or `""` if `-` or none |
| `record` | archive record id or Korp `topic|document|page|sentence_id`; `""` for books |
| `place` | place given for the saying (parish, province, region, country the source names, e.g. "Scotland", "Halland, Morup"); `""` if none |
| `year` | year of recording for archive records, else `null` |
| `text` | the saying **verbatim** as in the transcription, original spelling. Join line breaks with ` / `. Keep `[?]`. Don't modernise or correct. Drop surrounding quotes only. |
| `lang` | ISO code of `text`: sv, en, de, nl, da, no, fr, la, et, pl, fi, is, it, es, … (Inwards and Swainson often print foreign sayings in English: then `lang` = `en` and `origin` = the country) |
| `origin` | the country or region the source attributes the saying to, if it says so (e.g. "Italy", "Scotch", "Westphalia"); `""` otherwise |
| `translation` | translation printed by the source itself, verbatim; else `""` |
| `gloss` | your short English gloss (≤ 20 words) |
| `theme` | one of: `calendar`, `rain`, `wind`, `snow`, `frost-cold`, `heat-drought`, `thunder`, `clouds-sky`, `sun-moon-stars`, `animals`, `plants`, `seasons`, `crops-harvest`, `general` (pick the main one) |
| `feast` | the date name as the saying or source gives it (e.g. "Medardus", "Kyndelsmässa", "St Swithin", "Candlemas", "Mårtensdagen", "Jul", "Easter"); `""` if none |
| `month` | 1–12 if the saying is tied to a month or a fixed day; else `null` |
| `day` | 1–31 if tied to a fixed calendar day; else `null`. Use the date the source states. If the source states none, use the conventional fixed date of the feast (Candlemas 2 Feb, Medardus 8 Jun, St Swithin 15 Jul, Siebenschläfer/Sjusovare 27 Jun or 27 Jul as the source's tradition has it: Swedish Sjusovare = 27 Jul, German Siebenschläfer = 27 Jun; Michaelmas 29 Sep; Martinmas 11 Nov) |
| `season` | `winter`, `spring`, `summer`, `autumn` if the saying is tied to a season; else `""` |
| `precision` | `day` (fixed calendar day), `movable` (Easter-based or weekday-based: Easter, Shrovetide, Ascension, Whitsun, Ash Wednesday, "Christmas falling on a Monday"), `month`, `season`, or `none` |
| `observable` | `true` if it predicts from something you can watch or measure (sky, animals, the weather on a given day); `false` if it is a bare statement ("April is showery") or advice |
| `figurative` | `true` / `false` (see above) |
| `strand` | always `"saying"` |
| `note` | OCR doubts, corrections from a page image, or anything odd; `""` otherwise |

Long s (ſ) and `*italic*` asterisks may appear in the text: copy the text as it stands, and the lead will normalise it.

### OCR checks

The text is good OCR but not perfect. If a saying is clearly garbled where it matters (a date, a feast name, the key weather word), and the page's metadata has an image, you may open the cached page image with Read: `corpus/.cache/<id>/img/NNNN.jpg` (N zero-padded to 4 digits). Do this for **at most 5** pages per slice, and record what you saw in `note` (e.g. "image: 'Medardus' not 'Mcdardus'"). Pages marked `tesseract fallback` are machine-read by Tesseract: watch for misreadings.

### Writing your output (files first)

- Write rows as you go, not at the end. Append each batch (about every 10–20 pages) to your output file with Bash: `cat >> <file> <<'EOF'` … `EOF` (one JSON object per line), so that nothing is lost if you stop.
- Output: `digests/extract-<slice>.jsonl` and `digests/extract-<slice>.notes.md`.
- When done, run the validator: `uv run --no-project python -I _bmad-output/initiative-vaderlore-och-historia/research/content-volume/scripts/validate_rows.py <your jsonl>`. Fix any line it reports.
- `notes.md` holds: the pages or records read (range), the row count, the figurative count, pages where the text was too garbled to use, images opened and what they showed, and anything surprising (e.g. "pp. 40–55 are a month-by-month calendar").
- Final reply to the lead: at most 10 lines with the row count, the dated-row count and anything the lead must know. **Not** the rows themselves.

### Rules

- Work only from the files named in your task. Don't browse the web. Don't read other project files.
- Don't write anywhere except your two output files.
- Never invent a saying, a page number or a date. If unsure of a date, leave `month`/`day` null and explain in `note`.
- Python is `uv run --no-project python -I` (not on PATH otherwise).
