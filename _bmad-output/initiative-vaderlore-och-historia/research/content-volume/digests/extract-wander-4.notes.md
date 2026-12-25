# extract-wander-4 notes

- Source: wander-1876-v4 (Wander, Deutsches Sprichwörter-Lexikon vol. 4, filtered cutting `wander04_1876.f.txt`), read in full, lines 1-3071, DTA images 63-893.
- Headwords actually present: Schauer, Schnee, Schneien, Schwalbe, Sebastian, September, Servatius, Siebenschläfer, Simon, Sommer, Sonne, Sonnenschein, Sophie, Stern, Storch, Sturm, Tau (rope, nothing used), Thau, Thauwetter, Thomas, Trockenheit, Ulrich, Unwetter, Urban, Veit, Vitus, Vollmond, Walpurgis. **No Wetter, Weihnachten, Winter or Sonntag headwords are in this file** (it ends at Walpurgis).
- Rows: 299; figurative: 73; rows with a month, feast or season: 144 (month/day set on those tied to a date or month).
- Pages/images opened: none (OCR was clean where it mattered; unclear dialect readings are flagged in `note`).
- Selection policy: all numbered proverbs with a weather/season/crop-weather content; weather-as-metaphor proverbs (mostly Sonne, Schnee, Sturm, Sommer, Sonnenschein) kept as `figurative: true` where weather/sun/snow/storm is the image. Skipped: `*` idioms (Redensarten), pure moral work-ethic summer/winter proverbs ("who doesn't harvest in summer starves in winter"), sun-as-light/blindness/rising-sun-worship proverbs, stars-as-fate proverbs, stork birth/marriage lore, wine-saint drinking jokes, legal Sonnenuntergang rules, Ulrich (no weather), Tau (rope), Vollmond (sowing by the moon, no weather), Unwetter (a bare exclamation).
- Many Sommer/Sonne figurative entries were left out (roughly 150 entries); if the lead wants a maximal figurative count these can be added.
- Dating notes: Wander states Sophie = 25 May (brief says 15 May); I used the entry's 25 May. Simon und Juda: entry states 28 Oct in most entries but "Sanct Simon Jüd (18. Oct.)" in one (kept 18, noted). Vitus: Wander says 15/27 June; 15 used. Urban, Paulus, Lichtmess, Jakobi, Mariä Geburt/Himmelfahrt, Thomas use the conventional date when the entry gives none (flagged in `note`). Fastnacht, Altfassnacht, Himmelfahrt, "Fastweihnachtstag": movable, month/day null.
- Uncertain: two Siebenbürgisch-Saxon sun-set entries (Schuster 87/88) have dialect words I could not verify; marked in `note`.
- Dialect text copied verbatim; Wander's footnote digits attached to words (e.g. "Schûr1") were dropped from `text` in a few rows to keep the saying clean.
- Validator: 299 rows, 0 problems.
