# extract-adalberg notes

- Input: `corpus/adalberg/adalberg.gemini.txt`, all 62 page blocks read to the end (markers 323, 335–337, 341–346, 352–353, 355, 385, 400, 438–439, 452, 458, 470, 477, 495, 524–525, 552, 558–560, 584, 601, 610, 615–616, 618, 631, 636, 643, 646, 654–655, 657, 660, 668–670, 691–692, 699, 701, 703, 727, 733, 735–736, 740–743, 745, 750, 761–762).
- Rows: 397. Figurative: 54. With a month: 298 (day: 193). Movable-feast rows: 11 (Wielki Piątek, Wniebowstąpienie, Wstępna Środa, Zapustna Niedziela). Undated: the rest (general, seasons, incidental).
- Pages too garbled to use: none. Images opened: none.
- Page numbers are the file's block markers; a block often holds two printed pages, and some entries sit under the preceding block's marker (e.g. Medard is printed under marker 352, Marcin 29–34 under 342/343).

## Method / choices
- One row per numbered entry (or headword's unnumbered entry). Variant wordings listed under "Odm." / "..." are NOT separate rows; only the main wording is `text`. A few variants carry a distinct source reading in `note`. So the true count of printed wordings is higher than 397.
- Source abbreviations (Wierzb. 165, Kolb., etc.) are dropped; `place` is empty except "Kaszuby" for one Kashubian entry (inferred from the source siglum `Cen. Kasz.`). `origin` empty throughout (source gives none).
- Hyphenated line breaks were rejoined; other line breaks joined with a space, not " / " (prose entries).
- `feast`/date: the date printed in the heading ("Maciej św. (24 lutego)") is used. Where the heading is cut off by the page range or has no date (Marek, Wit-less entries under Piotr, Zofia, 40 Martyrs, Jerzy, Jakub supplement entries, Magdalena 22 Jul) a conventional date is given and flagged in `note`.
- Supplement ("Dodatki", markers 727–762) rows carry `supplement` in `note`. These duplicate many main-text sayings in other wording (e.g. Marcin, Wojciech, Wit, Marek, Wszystkich Św., Gromnica): kept as separate attestations.
- Included as `figurative: true`: weather metaphors in headwords Wiatr (13 rows), Słońce (5), Deszcz, Piorun, Pies (3), Pogoda, Zmienny, plus similes (Nadął się jak kura na deszcz, etc.).
- Included marginal "month/season" sayings with no explicit weather word (e.g. Marzec kills old men, Szymon i Juda babskie lato kona, Sierpień, Nowy rok day-length leaps) as month-tied sayings; the lead may filter on `observable`/`theme`.
- Excluded: sowing/field-work advice with no weather content (e.g. Marek, Urban barley, Teodor), daylight-length sayings (Łucja, Jan 'longest day', Martyna), Pies/Wiatr/Woda proverbs with no weather content, curses, and bare month rules without weather.

## Things to know
- Page 336 block ("Maciej" entries 12–16) also holds printed p. 281 (Magdalena, Maj starts in 337).
- Source heading oddities: "Magdalena św. (25 maja)" and "Marja Magdalena św (31 maja)" are printed as May dates (probably misprints for 22 July); recorded as printed, flagged in `note`.
- Piotr św. entries 4–6 (marker 458): heading lacks a date; entry 6 says "w lutym" (taken as 22 Feb), 4–5 as 29 Jun (conventional).
- `Rok przewłoczny` (524), `Gdy w styczniu macki grają` (omitted, sense unclear), `Marzec bierze narzecz`, `Marzec nie da sobie narzec`, `Jak w wilczym miesiącu` omitted as obscure / no clear weather content.
- OCR: gemini text good; one corrupt string noticed in supplement `Dawność` (irrelevant, not extracted).
