# extract-isof-ifgh-forms notes

- Input: `corpus/isof-ifgh-forms/sayings.jsonl`, 348 rows; 7 rows with `duplicate_scan` true skipped (input indices 214, 222, 301, 307, 309, 331, 334). All 341 others read and converted; 341 rows out.
- Figurative: 0. No images opened (record input only). Garbled rows: none unusable; 39 rows carry "uncertain reading (IFGH transcriber)".
- "not weather": none; all rows are weather sayings or weather signs (household, dream and body signs included).
- Same saying appears in several records (Sjusovare, Erik/Olof, Peter Katt, Anders, weekday rhymes etc.): kept as separate attestations, as the contract asks. Many rows are copies of the same form text in different parishes.
- Dates: text-stated date used when present; otherwise the conventional date.
  Assumptions (flagged in `note`): Korsmäss = 3 May (row text "3 maj"); gamla vårfrunatten = 5 Apr (from another row); Mats/Matteus/Mattes = Mattias 24 Feb; Petri (Petri i tång) = 29 Jun; Sigfrid = 15 Feb; 40 martyrer = 9 Mar; Erik 18 May; Bartolomeus 24 Aug (text says "early August"); third day of Christmas = 27 Dec; Botvid = 28 Jul (day after Sjusovare).
  Ranges (Luddrer/Naddar/Korsmäss spell 28 Apr–3 May; Jämnätterna 14–16 Apr) use the first day.
  Left undated: Britmässa, Krimfolkevecka, Tor/Tore, Bönesöndag (movable), relative jul/midsommar rules.
- Month-tied rows without a fixed day use precision `month`; weekday rules (Mon–Sun) and påsk/pingst/långfredag rules use `movable`.
- `gloss` texts are ASCII-simplified English; feast names have Swedish letters restored.
