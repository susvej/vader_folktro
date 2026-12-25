# extract-inwards-1898-b: notes

- Source: `corpus/inwards-1898/inwards-1898.gemini.txt`, pages 53-104 (labels 37-88), read in full.
- Rows: 608. Figurative: 7. With a month: 170 (110 with a fixed day). Precision: none 370, day 108, movable 63, month 58, season 9.
- Month spread of dated rows: Jul 26, Aug 27, Sep 31, Oct 17, Nov 29, Dec 35, Mar 3, Apr 1, May 1 (the range starts at July: Jan-Jun are in slice a). Feast-day rows with month null are movable feasts (Shrovetide to Whitsun, weekday and moon-day rules) or rules tied to the equinoxes.
- Content map: pp. 53-56 end of the months calendar (Jul-Sep); 57-62 Oct-Dec, All Saints, Martinmas, Christmas and the twelve days, equinox; 63-64 movable feasts (Shrove Tuesday to Whitsun); 65-66 months generally and days of the week; 67 day/night/hours; 68-70 plant, flower and bird calendars (tables, not extracted); 71-79 Sun; 79-93 Moon and Stars (Aratus verses in Lamb's translation, Bacon, Theophrastus); 93-95 comets, meteors, aurora, St Elmo's fire; 95-104 Wind.
- Pages with no rows: 68 (plant dates table), 70 (bird arrival table). Page 69 gives one row for the flower opening/closing rule only; its time table is not extracted. Also excluded: the phases-by-hour table (p. 88), sailing instructions (p. 97), and the author's meteorological explanations (Dove's and Ballot's laws, cyclone notes, pp. 100-101, 104).
- Garbled pages: none unusable. Pages 98, 100 and 104 are tesseract fallback: rows from them carry a note. Doubts: p. 98 "Bodjham Hole" (OCR '1 Bodjham', spelling uncertain; place Ashford Vale, East Kent); "z.e." read as i.e. In p. 81 "A dim or pale moon ... red moon indicates wind," the text ends with a comma, as printed.
- Images opened: none.
- Conventions:
  - `origin`/`place` hold only places or peoples (country, county, "Zuñi Indians", "Nautical", "Latin proverb", "From the Latin"). Named authorities (Bacon, Aratus (J. Lamb), Theophrastus, Fitzroy, C. L. Prince, Shakespeare, etc.) are put in `note` as `attrib: ...`.
  - Long Aratus/Virgil verses are split into one row per distinct sign where the verse clearly separates them; otherwise one row.
  - Literary quotations (Shakespeare, Gay, Chaucer, Longfellow, Ballad of Sir Patrick Spence) are included with a note "literary".
  - St Luke's little summer (p. 58) and Hollantide (p. 59): Hollantide has no day (month only).
  - Dates with no printed number: Margaret 20 Jul and Vincent 19 Jul follow the printed margin lines; vernal equinox set to 21 Mar (conventional); St Thomas / shortest day set to 21 Dec (source gives 21st for St Thomas). Processus and Martinian: printed "14th (O.S., July 2nd)", kept as 14 Jul with the Old Style note. Dog-days printed "July 3rd to Aug. 11th".
  - Old Style: only the Processus entry; Old Candlemas (14 Feb) mentioned in the Martinmas wind rule.
  - Sailing/West Indies hurricane months rhyme (p. 102) left with month null (months 6-10 in one rhyme).
- Skipped as not weather: shepherd's remark on Pentland Hills, Lucy light (shortest day), St Giles walnuts, St Matthew's days-and-nights, "Dry your barley in October", sowing and gardening advice, the Michaelmas moon rising-time rhyme, `Holy-Cross Day vineyards are gay`, antelope/September sun, rose fading on 22 Jul, Isidorus epitaph, Windy Cap anecdote.
- Surprising: the Sun/Moon/Stars/Wind sections are almost entirely undated (370 rows with precision none), so they add volume but not calendar days. The dated yield of this slice is mostly Jul-Dec feast days (St Swithin, Bartholomew, Michaelmas, Martinmas, Christmas) plus the Christmas-Easter and Easter-Whitsun movable material.
- Rows were authored via a helper script in the scratchpad; text was copied from the transcription and line breaks joined with " / ". Validator: 608 rows, 0 problems.
