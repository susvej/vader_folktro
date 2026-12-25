# extract-korp-fragelistor-weather-b notes

- Input: imports/filtered/korp-b.jsonl, all 831 lines (idx 0-830) read end to end.
- Rows: 429 (from 402 distinct sentences; 27 sentences hold two or three sayings and were split into several rows, with `text` cut to the part that states each saying).
- Kept 402 / skipped 429 of 831 input sentences, so pre-filter precision is about 48%. The skips were mostly 1980s essays about how people feel about weather, hay-making and work descriptions, almanac diary entries, and fragments with no weather rule.
- Figurative: 0.
- Dated rows: 278 (precision day 216, movable 38, month 24). 151 rows have no date or month (sky, animal, plant, wind signs and "that day" rules).
- Images opened: none (Korp has no images). Pages: null for all rows.
- `text` is verbatim apart from removing tokeniser spaces before punctuation (and inside brackets/quotes). OCR noise ("010", "_", ":" glued into words) is left as is; rows with heavy garbling say so in `note`.
- Undated-by-source rules ("that day", "då") are extracted with month/day null and a note. Where a feast is implied only by context (e.g. Persmäss, "vaffernatt" = Vårfrunatt, Karl = 28 Jan) the note says the date is inferred.
- The same rule (e.g. Sjusovare rain = seven weeks, Vårfrudag frost = 40 nights, Anders braskar / julen slaskar) is attested very many times: one row per attestation as the brief requires, so distinct sayings are far fewer than rows.
- Judgement calls: rows 224 (Christmas-weekday forecast, garbled), 373 (cuckoo/meat custom) and bare weather opinions were skipped.
