# Notes: isof-folke-weather-b

- Input: `imports/filtered/folke-b.jsonl`, all 153 records read in full (index 0-152).
- Rows: 375 (`extract-isof-folke-weather-b.jsonl`), validator: 0 problems.
- Records with >=1 row: 102. **Records with 0 sayings: 51.**
- Figurative rows: 0. The March/April "skägg ... barnen" rhymes are marked `figurative: false` (literal weather).
- precision: day 164, movable 43, month 39, season 37, none 92. So 283 rows carry some date, month, season or movable anchor.
- Rows with "borderline" in `note`: 15.

## 0-saying records
- Summary-only records: the archive text is only a one-sentence description (mk-*/matkarta*/mk1339 etc., e.g. idx 8-14, 16-21, 23-30, 32, 152). No saying text to extract. idx 152 only carries a rule in its title, so it was not extracted.
- No weather saying in the text: idx 0, 7 (Tattare), 40 (letter), 54, 55, 59-61, 134-135, 138 (fmd dialect example sentences, not sayings), 80, 105, 109, 120, 126, 130, 131, 142, 143, 149-151, 103, 104 (omens only; one dining sign extracted), 57, 146 (wind-knot legends, no saying).
- Wind-knot / "Blås Kajsa" / tomte-flytting legends were mostly not extracted (magic, not a sign). Three tomte/narrative omens were extracted as borderline (idx 119, 136, 137).

## Judgement calls
- Dates: stated in text where given; else the Swedish conventional date and `note` says "conventional date, not in text". Added dates outside the brief's list: Polykarpus 26 Jan, Sigfrid 15 Feb, Petter Katt 22 Feb, Gregorius 12 Mar, Perpetua 7 Mar, Fyrtio martyrer 9 Mar, Eskil 12 Jun, Margareta 20 Jul, Jakob 25 Jul, Petri fäng 1 Aug, Tekla 23 Sep, Gallus 16 Oct, Brittmäss 7 Oct, Allhelgon 1 Nov, Anders 30 Nov, Sylvester 31 Dec. Check these if exact days matter.
- Left undated: Brynolf, Fredrik (before Fruntimmersveckan), "gamla vårfrunatt", Blenda, Tore (read as Torsmånad, month 1 approx.).
- New-moon sayings keyed to "nyårsnyet" are set to 1 Jan (approx.); Tiburtius lunar sayings are month 4 only.
- "Erik ger ax, ger Lars/Olof kaka" (many records) is a crop-timing rhyme, not weather: excluded. Urbanus sowing rules also excluded. Cuckoo-direction fortune sayings, magpie omens and wedding-weather omens excluded.
- Borderline rows kept (bird/plant signs for harvest, spleen method, a few unclear terms) are flagged "borderline" in `note`, so the lead can drop them.
- Year-specific forecasts (Kisa/Eneby/Tjällmo newspaper columns, Hahne spleen 1940-41) were not extracted except the general rules.
- Records with no place (idx 44, 82, 95, 133) have `place` "". Finland-Swedish records (idx 119, 136, 137) carry only the parish.
- Text with a page header or hyphen/line breaks is copied as it stands, with line breaks as " / ". Two rows (idx 124, 136) join two source fragments with a space; page header "Fredrik Jonsson Hösthalvåret 2." omitted (noted).
- Images/OCR: none opened (archive transcriptions, no page images). `###` lacunae occur at idx 33 (kept out of the span).
