# extract-wander-3a notes

Source `wander-1873-v3` (Wander, Deutsches Sprichwörter-Lexikon vol. 3, 1873), lines 1-2101 of `wander03_1873.f.txt`, read in full: headwords Lenz (Name) through Michael (DTA images 31-341).

- Rows: 435. Figurative: 5. Rows with a fixed day: 274. Rows with month only: 153. Undated (no month): 8.
- Validator: 0 problems.
- Rows per headword: {'Lenz': 4, 'Lichtmess': 84, 'Lichtmesstag': 7, 'Lorenz': 5, 'Lucia': 1, 'Magdalena': 7, 'Mai': 65, 'Margarethe': 17, 'Maria': 39, 'Markus': 6, 'Martin': 37, 'Martinstag': 3, 'März': 91, 'Matthäus': 10, 'Matthias': 18, 'Medardus': 19, 'Michael': 22}
- Images opened: none. Pages too garbled: none.

## Method
Entries were parsed by script (numbered entries only); I chose which entries to keep and wrote the glosses by hand. `text` = the entry's first line with source references ("– Boebel, 28") and the trailing region removed; the region is in `origin` in parentheses (e.g. "(Westf.)"). `place` is empty. Cross-references like "(S. Donner 12 u. 17.)" were stripped. Wander's footnote digits (e.g. "Lerenz1") are kept in `text` and flagged in `note`. `note` always starts with "Wander <headword> <entry no.>" so rows can be traced.
`theme` and `observable` were set by keyword rules plus hand overrides; `observable` is false for bare characterisations ("März hat Gift im Sterz"), true for conditional/sign sayings. Treat both as soft; the lead may re-normalise.

## Dates
Fixed day = the date stated in the entry, else the conventional date. Exceptions: Martin 1 states 10 Nov (day 10); Martin 54 "alt Martini" = 21 Nov (per Wander's footnote); Margarethe 7/11 pair Margarethe (13 Jul) with Jakobi (25 Jul), day set to 13; Mai 96-98 are tied to 1 May (day 1); Lucia 4 uses 13 Dec. Maria entries carry feast by content (Verkündigung 25 Mar, Lichtmess 2 Feb, Himmelfahrt 15 Aug, Geburt 8 Sep, Heimsuchung 2 Jul, Opferung 21 Nov, Magdalein 22 Jul); entries with unspecified "Marien" (Maria 8, 9, 24, 57) have no date, and Maria 34/36/42 have an inferred date (see note). Lenz entries are season=spring, month null. Mai and März entries are month-level (precision "month").

## Skipped on purpose
- Not weather: name/laziness proverbs (Lenz Name, Lenz 2/3/7-13, Leonhard, Lorenz 3-5/9-10, Magdalena none), work/custom/payment entries (Lichtmess spinning, eating by day, service-ending; Martin goose/payment/legend entries; Michael payment, "deutscher Michel" and name-play entries), day-length-only sayings (Lucia 1-3, Lichtmess 49, Lichtmesstag 3, Matthäus 9), mortality "März nimmt alte Leute beim Sterz" family and "Was der März nicht will, nimmt der April" (März 5, 9-13, 15, 24, 25, 27, 41, 42, 73, 104-110, 113, 131, 132), Mai marriage/wedding sayings, sowing-date advice (Michael 2/26/39, Matthäus 12/16, Maria 3/52), calendar-only lines (Lichtmess 65, März 4).
- Wander's foreign comparison lines (Frz., Engl., Holl., It., Lat., Poln., Dän., Böhm., Span.) skipped as instructed. Also skipped: German-language renderings of foreign sayings inside his commentary paragraphs ("Die Basken sagen…", "In Venedig heisst es…", Reinsberg/Orakel digests), and dialect variants quoted inside notes (e.g. Lichtmess 34 "In Waldeck: …"). These hold a lot of additional weather lore (March/May/Candlemas especially) if the lead wants a second pass on commentary text.
- Borderline weather links skipped: Mai 6/8/31/40/68, Lichtmess 26/43/61/62/73, März 52/56/60/76.

## Surprises
- Lichtmess alone gives 84 rows, März 91, Mai 65.
- One entry often holds a two-way rule (bright/dark Candlemas); kept as one row.
- Mai 82/83/86 and Mai 56/99/111 (May as gardener/farmer) are the proverb-style entries; only 82/83/86 and März 116 marked figurative.
