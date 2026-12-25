# Raw downloads: Folke, Korp and the ISOF forms (2026-12-24)

**Moved:** the data now lives in `corpus/` (owner, 2026-12-24), so spike 6 and story 3.1 read it with the other source texts: `corpus/isof-folke-weather/`, `corpus/korp-fragelistor-weather/`, `corpus/isof-ifgh-forms/`. The folder paths in the table below are where the files were first written.

This folder holds raw text downloads for story 3.1, made after the owner approved them on 2026-12-24. Nothing here is split into sayings yet: each row is a whole archive record (Folke) or one sentence (Korp). 

| File | What | Rows | Licence / credit |
|---|---|---|---|
| `folke/folke-weather.jsonl` | ISOF Folke: every **transcribed** record matching väderleksmärke(n), väderlek, märkesdag(ar), väderspådom(ar) or väder | 691 records with text (706 found) | Per record (`licence` field): 117 CC BY 2.5 SE, the rest blank. Credit: "Institutet för språk och folkminnen (Isof), Folke, <record id>" |
| `korp/korp-fragelistor-weather.jsonl` | Språkbanken Korp `FRAGELISTOR` (Nordiska museet questionnaire answers): every sentence containing a weather word in NM 72, 8, 21, 27, 28, 41, 212, ULMA 25 and ULMA M 150 | 10,764 sentences | CC BY 4.0. Credit: "Etnologiska frågelistor, Nordiska museet, via Språkbanken Text (DOI 10.23695/4WTF-AP88)" |
| `ifgh-forms/` | The 138 untranscribed ISOF forms (232 page images), read by Claude from the images: `forms.jsonl` (the list), `batches/`, `text/<id>.txt` (one transcription per record), `sayings-batch1-4.jsonl`. Merged into `corpus/isof-ifgh-forms/`: 348 sayings, 7 repeats from duplicate scans, 39 marked uncertain. One random saying checked against its image: exact | 138 records | ISOF; licence per record in `forms.jsonl` |
| `scripts/` | folke_harvest.py, korp_harvest.py, folke_untranscribed.py (lists the untranscribed forms), merge_forms.py, jsonl_meta.py and build_text_corpus.py (write the corpus entries). Re-run with `uv run --no-project python -I scripts/<name>.py <out_dir>` | | |

## Folke fields

`id`, `url` (record page), `title`, `year`, `parish`, `harad`, `province`, `lat`/`lon`, `archive`, `collector`, `informant`, `licence`, `transcribed_by`, `found_by_terms`, `images` (page-image paths under `https://www4.isof.se/Folkminnen/Svenska_sagor_filer/`) and `text`.

- **Core weather records:** 296. These are not found only by the bare word "väder". Together they hold about 278,000 characters.
- **Found only by "väder" but with a weather-like title** (`weather_title` true): 98.
- **Found only by "väder", any other title:** 297. These are mostly legends and songs. Filter on `only_bare_vader` and `weather_title`.
- Provinces (core): Värmland 100, Västergötland 53, Halland 37, Dalsland 33, Bohuslän 21.

## Korp fields

`topic_id`, `topic_name`, `topic_year`, `document_id`, `page`, `sentence_id`, `match_word` and `sentence`.

- The text is tokenised (spaces around punctuation) and carries OCR noise from the 1980s transcripts, such as "010" and "411".
- Korp has no place field. The informant's place is written in the answer text, usually at the start of a document.
- A rough pattern ("blir det", "bådar", "betyder", or a sentence starting "Om/När/Då/Är … ,") finds about **950 saying-like sentences**. NM 72 has 243 and NM 212 has 196. Neither the precision nor the recall of that pattern has been checked.

Sample sentences (NM 72, verbatim from Korp):
- "Är Mårtensdagen mulen hela dygnet om , blir det en obeständig vinter , med millor och blidväder titt och tätt , är dagen däremot klar , blir den en skarp vinter , med sträng köld och mycket snö ." (p. 106)
- "Vädersolar bådar storm eller väderombyte ." (p. 68)
- "Då norrskenet svävar och fladdrar , blir det också kallt ." (p. 76)

## Next step (not done)

Split the records and sentences into single sayings, keeping source, page or record id, place and year for each. Then remove duplicates within and across the two sources.
