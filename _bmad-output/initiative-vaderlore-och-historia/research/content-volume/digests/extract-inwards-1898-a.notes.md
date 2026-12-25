# extract-inwards-1898-a notes

- Source: inwards-1898 (Inwards, Weather Lore, 3rd ed. 1898), pages 1–52 (file lines 1–2614) read in full.
- Pages 1–16: front matter (title, intro, contents) and plates: no sayings. Page 17–19 ("Weather in General"): only a handful of general/figurative sayings extracted; the rest is quotation/essay. Page 20–21: intro to Times and Seasons.
- Sayings begin p. 21 (Year), then Seasons (pp. 22–26), Winter, then month-by-month January–July 1 (pp. 26–52), with feast-day entries.
- Rows: 617 (see final count by `wc -l`); figurative: 16.
- Page 52 ends at "July 1st" (mid-July section); the next slice must start at page 53.
- Images opened: none. Tesseract fallback pages (17, 28, 40, 47): noted in `note`; text was readable, p. 40 and 47 had a few garbled headers (e.g. "Crclioo" = Cuckoo, "Lrg amp." = Damp), reconstructed.
- Conventions: month-name feast field blanked; plain month sayings use `precision: month`, `day: null`. Margin date labels with ranges (e.g. "17th to 23rd") kept as month-only. Marginal labels were sometimes separated from their saying by the OCR (pp. 41, 50): mapped by order.
- Oddities: p. 50 "Storms from E/SE between 17th and 23rd of March (Old Style)" sits in the May section, probably a misprint for May; copied as printed, month set to 5 (uncertain). Old Style notes recorded in `note` (borrowing days, 19–21 May). Cuckoo calendar rhymes (p. 46) are borderline weather; included with a note.
- Author's explanatory prose (Dunstan legend, borrowing-day tale, Erman meteors, flowering notes) was included as rows only where the folk belief itself predicts weather; flagged in `note`.
- Sayings in the margin "Moon / Mists / March and other months" on p. 41 are single-label lists, treated as month sayings.
