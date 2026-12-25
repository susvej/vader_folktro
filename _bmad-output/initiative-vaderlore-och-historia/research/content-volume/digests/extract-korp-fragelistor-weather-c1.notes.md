# extract-korp-fragelistor-weather-c1 — notes

Source slice: `imports/filtered/korp-c-1.txt` (Korp FRAGELISTOR, Nordiska museet questionnaire answers, OCR).
Read all of it: corpus index 1–1709 (Nm_072 answers, year 1943, lines 1–1302; Nm_008 answers, year 1928, lines 1303–1709).

## Counts
- Sentences: 1709; 571 marked `[done]` (spike 6; not used for rows), 1138 unmarked.
- Unmarked sentences kept: 452 (423 distinct `record` ids, plus 29 follow-on sentences joined into the row of the sentence before; their ids are in `note`). Skipped: about 686 unmarked sentences (farm work, almanac notes, diary weather records, fragments without a saying, sowing-wind rules).
- Rows: 463 (some sentences hold 2–3 sayings and gave 2–3 rows). Rows with a month: 248; with a fixed day: 141. Figurative: 1 ("man skall klä sig i godt väder så man står sig i dåligt väder").
- 1943 rows: 440; 1928 rows: 23. Nm_008 (1928, lines 1303–1709) is mostly flax, threshing and slash-burn descriptions, with few sayings.

## Conventional dates supplied (76 rows, note "conventional date supplied")
Trettondagen 6 Jan; Karl-dagen 28 Jan; Polykarpus 26 Jan; Kyndelsmäss 2 Feb; Sigfrid 15 Feb; Petrus Cathedra / Petter Katt 22 Feb; Mattias 24 Feb; Perpetua 7 Mar; 40 martyrer 9 Mar; Gregorius 12 Mar; Vårfrudagen 25 Mar; Tiburtius 14 Apr; Urban 25 May; Eskil 12 Jun; Margareta 20 Jul; Sara 19 Jul; Fredrik 18 Jul; Sjusovaredagen 27 Jul (Swedish); Botvid 28 Jul; Lars 10 Aug; Egidius 1 Sep; Mikael 29 Sep; Brittmäss 7 Oct; Gallus 16 Oct; Allhelgona 1 Nov; Anders 30 Nov; Nikolaus 6 Dec; Lucia 13 Dec; Jul 25 Dec; Marie besökelsedag 2 Jul. Ansgar row left with day null (OCR ambiguous, '4').
Week or period sayings (fruntimmersveckan, Saraveckan, järnnätterna, Brittsommar, rötmånaden) get month only, `precision` "month", unless the source names a start day.

## Conventions and oddities
- Text: tokeniser spaces before , . ; : ? ! ) and after ( removed; OCR noise kept (e.g. stray "010", "411", "410"); noted per row where it matters.
- Archive numbers at the start of a sentence ("EU 24809", "EU 25039" etc.) and informant/place prefixes ("Ekeby sn Boxholms bruk", "SMÅLAND Karl Fur, Urshult ...") were dropped from `text` and named in `note`; `place` left "" as instructed.
- 41 rows say "day not named": sayings like "Sådant vädret var då, sådant ... i sju veckor" whose day was named in an earlier sentence outside the slice or in a [done] one. Kept with month/day null and a guess in `note` only.
- A few unmarked sentences only complete a [done] saying (e.g. c71db5af, c71fc43d, c71d1ad1, c7146eae, c7172f7b). These were skipped to avoid a half-duplicate. Exception: c717985d+c7134506 (Margareta nut rain) adds a new rule and was kept.
- Sowing rules by wind (peas in north wind get hard) and fishing/hunting-wind rules were skipped as not weather lore. Almanac zodiac-sign weather beliefs (Fiskarna = rain etc.) were kept.
- Many repeats of standard sayings (Sjusovare 7 weeks, 40 martyrer, Mattias "blida skägg", April snö = fåragö, April våt och maj kall): one row per attestation as the contract asks.
- No images opened (Korp text only).
