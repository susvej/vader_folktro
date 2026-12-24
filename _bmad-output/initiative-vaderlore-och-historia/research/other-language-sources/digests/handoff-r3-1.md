# Digest handoff-r3-1: spike 1.3 open agent items 1–3 (lead, after handoff)

Done on 2026-12-24 by the agent that took over spike 1.3. Everything was fetched with curl or the MediaWiki API and read from raw text by script; no summarising tool was used.

## 1. Adalberg on Polish Wikisource: Medard and Siedmiu Śpiących
- **Siedmiu Braci Śpiących.** https://pl.wikisource.org/wiki/Strona:Samuel_-_Adalberg_-_Księga_przysłów.djvu/549 (wikitext via API, revision of 2025-06-07). The headword is "'''Siedmiu Braci śpiących''' (10 lipca).", followed by entries 1–2 with variants, for example "Gdy siedmiu braci śpiących kropla dżdża porosi, na siedmiotygodniową wilgoć się zanosi." and "Jaka jest pogoda w dzień siedmiu braci śpiących, taką będzie przez następujących siedm tygodni. Wierzb. 173." Page status: `<pagequality level="2" user="Zetzecik" />`. On Wikisource, level 2 is "problematic", meaning neither proofread (3) nor validated (4).
- **Medard.** A full-text search of the book's Strona: pages finds "Medard" only on the index pages djvu/774 and djvu/778 (Skorowidz: "Medard św. 5 (w)" and "Medard św. 3"). No transcribed entry page contains it.
- **Why:** the transcription is partial. The API list of existing pages (allpages, prefix "Samuel - Adalberg - Księga przysłów.djvu/") returns **331** pages. Between djvu/321 and djvu/548 only djvu/437 and djvu/469 exist, and the M headwords fall in that range (djvu/320 has "Lisieck.", "Lisko."). So the Medard entry is **not transcribed** and must be read from the scan.
- **Scan.** https://commons.wikimedia.org/wiki/File:Samuel_-_Adalberg_-_Księga_przysłów.djvu (wikitext via API, revision of 2026-06-24). Licence template `{{PD-old-70-1923}}`; "author=Samuel Adalberg (1868-1939)"; source "Wielkopolska Biblioteka Cyfrowa" (http://www.wbc.poznan.pl/dlibra/doccontent?id=18873).
- The djvu page number of the Medard entry was not found. It lies between djvu/321 and djvu/548.

## 2. *Eesti vanasõnad* on folklore.ee: calendar-day sayings
- The edition is served as PDFs (https://www.folklore.ee/rl/pubte/ee/evs/evs1.html … evs4.html). Volume IV, "Lisad", has the contents line "Lisa 1: Sõnaregister 5" (word index), file https://www.folklore.ee/rl/pubte/ee/evs/eestivanas6nad_IV_1.pdf (31 MB, 260 pages, text layer extracted with pypdf).
- Index hits on lines (stem, case-insensitive): küünla- 64; jaanipäev 36; jaani 63; mihkli 57; mardi 33; madisep 29; jüri 91; lauritsa 26; kadri 33; paastu 18. Example index lines: "küünlapäeva 5235 külm 2341 külmad"; "valge küünlapäeval 13288"; "val lumi 6230 madisepäeval lumest puh-"; "6402 mihklipäeval vanatont kuivatab"; "hoog: jaanipäevaaegset vihma 14063". The numbers are type numbers in volumes I–III.
- **Finding:** *Eesti vanasõnad* holds many calendar-day weather sayings (Candlemas, Midsummer, Michaelmas, Martinmas, St Matthias, St George, St Lawrence, St Catherine). The saying texts themselves (for example types 5235, 6230) were not opened. They are in volumes I–III, each about 100 MB.
- The index page shows rights only as "© Algne kaanekujundus Paul Luhtein" (gloss: original cover design © Paul Luhtein) and the credits "Digitaliseerinud: Tallinna Ülikooli akadeemiline raamatukogu" (digitised by Tallinn University Academic Library) and "EKM Teaduskirjastus 2016". No licence is shown.

## 3. Wiedemann scan: Google front matter
- https://archive.org/stream/ausdeminnerenun00wiedgoog/ausdeminnerenun00wiedgoog_djvu.txt (live): the Google notice is present. "+ Make non-commercial use ofthefiles We designed Google Book Search for use by individuals, and we request that you use these files for personal, non-commercial purposes." "+ Maintain attributionTht GoogXt "watermark" you see on each flle is essential for informingpcoplcabout this projcct …" (OCR spacing and errors as in the source.)
- Status: **read**, no longer presumed. Under owner decision 1 (non-commercial project) it does not block use.

## Cross-spike note (1.2)
- The IA Terms of Use snapshot (Wayback 2024-01-01) also says: "Access to the Archive's Collections is provided at no cost to you and is granted for scholarship and research purposes only." Spike 1.3 quotes this sentence; spike 1.2's H-IA did not. 1.2 has been aligned.

## Claims
| claim | source URL | publisher | pub_date | accessed | confidence | class |
|---|---|---|---|---|---|---|
| Adalberg "Siedmiu Braci śpiących (10 lipca)" entry with weather sayings is on djvu/549, page quality 2 (problematic) | pl.wikisource Strona …djvu/549 | Wikiźródła | 2025-06 | 2026-12-24 | high | content |
| Adalberg's Medard entry is not transcribed on Wikisource; 331 pages exist, almost none in djvu/321–548 | pl.wikisource API allpages + search | Wikiźródła | 2026-12 | 2026-12-24 | high | content |
| Adalberg scan on Commons carries PD-old-70-1923, source WBC Poznań | commons File:Samuel - Adalberg - Księga przysłów.djvu | Wikimedia Commons | 2026-06 | 2026-12-24 | high | rights-scan |
| *Eesti vanasõnad* word index lists many calendar-day weather sayings (küünla- 64 lines, mihkli 57, jüri 91 …) | folklore.ee eestivanas6nad_IV_1.pdf | Eesti Kirjandusmuuseum | 2016 | 2026-12-24 | high | content |
| The Wiedemann Google scan carries Google's usage guidelines (read) | IA ausdeminnerenun00wiedgoog djvu text | Google / IA | n/a | 2026-12-24 | high | host-terms |
