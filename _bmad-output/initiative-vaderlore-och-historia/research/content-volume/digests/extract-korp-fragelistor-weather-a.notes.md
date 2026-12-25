# extract-korp-fragelistor-weather-a notes

- Input: imports/filtered/korp-a.jsonl, all 830 sentences read (indices 0-829; Nm_008 1928, Nm_021 1930, Nm_027 1930, Nm_028 1930, Nm_041 1931, Nm_072 1943).
- Rows written: 142 (validator: 0 problems). Distinct sentences kept: 131 of 830 (precision of pre-filter about 16%); 699 skipped. Eleven sentences yield two or more rows (several sayings in one sentence, e.g. idx 61 gives four).
- Figurative: 0. Dated rows (month set): 68 (56 precision `day`, 15 `movable`, rest `month`).
- Skipped: farm-work descriptions (drying, harvesting, frost-protection by smoke or rope), sowing-date advice, snow-melt sowing markers, truncated fragments with no conclusion (e.g. idx 122, 159, 473, 640).
- Text is verbatim except removal of spaces before , . ; : ? ! ) and after ( . Quote marks and OCR noise ("apr11", "1110 mars", "010") kept as is.
- Conventional dates not stated in the text, marked in `note`: Dorothea 6 Feb, Sigfrid 15 Feb, Anders 30 Nov, Jakob 25 Jul, Marta 29 Jul, Bartolomeus 24 Aug, Tomas 21 Dec, Peter Cath. 22 Feb, Erik 18 May, Sjusovare 27 Jul where unstated.
- Left undated: Elgomäss (local; 801, 808), S:t Calle/Galle (113, 123), fragments whose day is named in an earlier, missing sentence (127, 347, 430, 443, 501, 799, 800, 812, 818, 820, 825).
- Heavy duplication: Nm_008 repeats the same Mattias, Andersmäss, 40 Martyrer, Advent-fog and Christmas-weekday sayings across documents (idx 118/125, 116/126, 121/128, 119/129, 120/124); each counted as one attestation per its printing. The lead may want to dedupe for the total count.
- 586 (Erik ger ax, Olle kaka) is a borderline crop proverb; 760 (weather-house) is a device description; 154 reads "ska-dag" for påskdag (OCR).
- No images opened (Korp text only).
