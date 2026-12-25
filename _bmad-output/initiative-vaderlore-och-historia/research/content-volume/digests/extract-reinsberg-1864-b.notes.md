# extract-reinsberg-1864-b notes

- Slice: reinsberg-1864, scan pages 78–154 (labels 77–153), all read in full.
- Rows: 753. Figurative: 5. Month set: 676 (of which 323 have a fixed day; 62 precision `movable`; 77 with no month). Validator: 0 problems.
- Pages 78–154 are the month-by-month section (January from the end of p.78, February p.92, March p.109, April p.124, May p.139, June p.152 to p.154). Footnotes carry many variants; each footnote saying is its own row.
- Images opened: 0. No page was too garbled to use. Source typos kept as printed (e.g. `Psluk`, `sanste`, `Reise` for Reife, `(d.` unclosed, `ein grand pissard`).

## Choices to know
- `lang`: German-printed foreign sayings are `de` with the region in `origin`. `nds` is used for Plattdeutsch/Westphalian items, and `it`, `fr`, `la`, `es`, `nl`, `sc` (Sardinian) and `en` where the original is printed. The source's German gloss goes in `translation`.
- The source's dialect abbreviations (m., v., b., t., sic., d., cz., etc.) are kept in `text`. `origin` is my expansion of them (Milan, Venice, Bergamo, Tuscany ...). The few I could not resolve are flagged in `note`: (m.), (t.), (K.), (Eis.), (andl.).
- Rows that print `—,` for a repeated opening ("Wenn es am Himmelfahrtstage regnet", p146) have the text as printed and a note.
- Prose folk rules in the running text (Lombard Endegaro, Estonian Georgi, Maas winegrowers, etc.) are rows with `text` as a quoted fragment of the prose.
- Dates: stated in the text where given (e.g. Julian 27 Jan, Paulus Eremit 15 Jan, Eudokia 1 Mar, Vital 28 Apr, Mokij 11 May). Otherwise conventional dates: Matthias 24 Feb (the English proverb says 25 Feb, noted), Gregor 12 Mar, Georg 23 Apr, Urban 25 May, Medardus 8 Jun. The 40 Martyrs use 10 Mar (Roman; Russian 9 Mar noted). Pankraz/Servaz/Bonifaz are given as 12 May or 13 May, noted.
- Month-only rows (e.g. "Februar kurz und bitter") have `precision` `month`, and `observable` false when they are bare statements.

## Left out (not weather, or no weather)
- Calendar-only lines: "Dreißig Tage hat November…", "Heute Februar und morgen Lichtmeß", "Februar erscheint und St. Maria ist da".
- The Slovene moon/prices rule at Epiphany (p83), the Russian saints' nicknames (Halbwinterer etc.), "An Weihnachten die Hälfte Brod…" (p84), the Estonian "In 7 das Schwein…" farming schedule (p102), the Low German "Marieken pustet dat Licht uth" lamp rule (p122–123), Pfingsten/grain-price lines and the beans/poppy line (p139), and May hunger and price lines (Venetian "Mai gierig", Japanese cobbler, Portuguese wheat advice, p140).
- Vine-pruning advice with no weather (p118), "Fieber im Mai" health belief (p144), "Käse und Brache im Mai", "Komm heiliger Geist" price lines, and the St Nicholas hay advice (p148).
- Winter-midpoint provisioning rules (p83–84, Lichtmeß/Valentin "half bread, half hay") ARE included (observable false), as they are seasonal lore. Drop them if you want strictly weather.

## Boundary
- The last row (p154, French Medardus rhyme "Im Juni an St. Medarditag…") is cut off at the end of the slice and continues on p155, which is outside this slice. The next slice may hold the rest of the same rhyme.
- Not seen: the opening lines of p145 footnote 1–2 body text, which are not in the transcription (only the footnotes appear).
