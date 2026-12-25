# extract-wander-3b notes

Source `wander-1873-v3`, file `imports/filtered/wander03_1873.f.txt`, lines 2102-4862 (Mond to end). All read in full.
DTA image pages 370 (Mond, label 356) to 831 (label 817); `page` = DTA image number, `label` = printed page.

- Rows: 463. Figurative: 120. Dated (day set): 95. Month/day/movable-tied (month set or movable): 191.
- Headwords covered: Mond, Morgenroth, Nebel, Neujahr, Neumond, Nikolaus, November, October, Ostern, Pankratius, Peter, Pfingsten, Philipp, Regen (Subst.), Regenbogen, Regentag, Regnen, Reif (Subst.). Reif (Adj.), Reif(en) and Regen (Verb.) hold nothing relevant.
- No garbled pages; no images opened.

## Choices
- Skipped: all foreign-language comparison lines (Frz., Engl., It., Holl., Lat., Poln., Böhm., Welschtirol Italian-dialect lines such as "Nogota rossa de mattina ...").
- Skipped all asterisk (*) Redensarten (idioms) under Mond, Nebel, Regen, Regnen, Reif; only proverbs/rules extracted. Many Regen/Regnen idioms ("Es regnet wie mit Kannen", "Aus dem Regen in die Traufe") are thus not counted.
- Skipped non-weather uses: Mond (Kleid, Hunde, lunar sowing/felling), Nebel as delusion, Nikolaus gift-bringer lore, Peter/Paul names, Peter und Paul crop-timing sayings (Wurzel faul etc.), Ostern/Pfingsten non-weather sayings, Reif = ripe / hoop.
- Commentary rules quoted by Wander (Reinsberg, Orakel) under Mond, Morgenroth, Regen were extracted as separate rows, noted in `note`; origin put in `origin`.
- Regen/Regnen "Sunday/mass" rules are `movable` (weekday-based) with no feast.
- Dates: where Wander gave none, conventional dates used and flagged in `note` (Gorgon 9 Sep from his own commentary at Regnen 124; Johannistag 24 Jun, Jakobi 25 Jul, Margaret 13 Jul as stated in-text, Petronella 31 May, Vitus 15 Jun, Gallus 16 Oct, Dionys 9 Oct). Walpurgis day 1 May / night 30 Apr.
- Peter rows: Sünte Peiter / Sanct Peter sayings dated Petri Stuhlfeier 22 Feb by convention (source states no date); "Hat Sanct Peter das Wetter schön" left undated.
- Regen figurative flag: set true where Wander's gloss or the form is a metaphor for human affairs (small rain/wind, rain-after-sunshine, coat/umbrella, etc.); literal rain-lore false. Judgement calls; the lead may re-filter.
- Regnen 97 commentary: three jocular pseudo-Bauernregeln invented by Munich artists (1871) are included, flagged "jocular" in `note`; consider excluding.
- Not extracted: Regen 9 / Regnen "'T will regnen, de Emders kommen" (jocular, not weather sign); Nikolaus "Sanct-Niklas spült die Ufer ab" (Czech, no weather).
- Possible OCR/obscure: Morgenroth 27 "Obechot", Regnen 98 "se de Niete allêne", Regen Philipp "Der Lippe muss flicke" (footnote explains).
- Field-order slip in my first helper script was corrected by swapping month/day for rows 19-156; validator passes (0 problems).
