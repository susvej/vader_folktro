# extract-harrebomee-2 notes

- Read: all 40 scanned pages of `corpus/harrebomee-2/harrebomee-2.gemini.txt` (page markers 59, 134-135, 143-145, 162, 170-171, 226, 236, 242, 269, 308-309, 318, 322, 344, 362-367, 370, 374-375, 406, 430, 446-447, 502, 539-541, 565-568, 570, 574, 593, 602-603, 611). Selected weather pages from Harrebomée deel II (L-Z), many non-weather entries skipped.
- Rows: 316. Figurative: 151. Dated (precision not none): 100 (28 day, rest month/season/movable).
- Many rows are cross-reference entries ("(Zie ...)"): the dictionary reprints a saying under every key headword (e.g. Maart/April/Mei, Regen/Wind/Weder/Zon). Per the one-row-per-attestation rule these are separate rows, so the number of distinct sayings is much lower (roughly 120-150). The lead should de-duplicate on `text` if distinct sayings are needed. Cross-reference rows are flagged in `note`.
- Page 59 (label LI) is an introductory list of proverbs by headword (L/M), repeating some entries.
- Garbled / cut text: p. 143 and 502, 318, 593 are tesseract fallback with interleaved columns; p. 143 verified against the image (one image opened: `corpus/.cache/harrebomee-2/img/0143.jpg`; confirmed "Een ster, digt bij de maan, Kondigt wel eens storm aan" and the kring-om-de-maan/zon rhymes). p. 308-309 have left-edge cuts (marked `[?]` or in note); p. 170, 226, 236, 362, 367 have right-edge cuts. p. 502 and 593 (VORST, ZEIL) only partly legible; only entries clearly readable were taken.
- Skipped: pure non-weather proverbs, nautical idioms using "wind"/"zeil" with no weather meaning, bird/animal proverbs without weather sense.
- Feast dates not stated in the text were taken as conventional: Maria's geboorte 8 Sep, Sint Pieters banden 1 Aug, Sinte Lucie 13 Dec, Sint Andries 30 Nov (noted in `note`).
- Images opened: 1 (p.143).
