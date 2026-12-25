# Digest: printed sources, round 2 (part 1)

Accessed 2026-12-24. Round-1 sources are skipped (see the brief). Unless a row says otherwise, image positions were read from the Litteraturbanken `get_work_info` API (`pages[].imagenumber`) or from the IA `_djvu.xml` OBJECT order. IA `/page/n<N>` is 0-based.

## Sources

| title | author | year | size estimate + how | access route | text quality | URL opened | OCR-tool ref (kind, id, image positions) | terms |
|---|---|---|---|---|---|---|---|---|
| Svenskarna i sina ordspråk jämte sju tusen svenska ordspråk | Fredrik Ström | 1926 | About 7,000 proverbs in all (title). Weather-relevant: **about 30–40**. How: I read the PDF text layer for the contents page (printed p. 351) and for the chapters "Om tid och årstid, om helg och fest" (pp. 302–306), "Om sol, måne och stjärnor" (pp. 315–319) and "Väder och vind" (p. 336), and counted the weather lines by eye | Litteraturbanken facsimile with a PDF export (375 MB) that has a text layer | Good modern OCR (antikva, 1926), not proofread (`proofread: false`) | https://litteraturbanken.se/api/get_work_info?lbworkid=lb1192030 ; PDF https://files.litteraturbanken.se/live/faksimil/lb1192030.pdf (via litteraturbanken.se/export/faksimil/lb1192030.pdf) | Litteraturbanken, `StrömF/SvenskarnaSinaOrdspråk`. **Image = printed page + 7.** Weather pages: images 309–313 (pp. 302–306), 322–326 (pp. 315–319), 343 (p. 336). The text layer is usable as it is, so re-OCR is only optional | LB `license: pd` for this work |
| Folkdiktning … Andra samlingen: visor, folktro, sägner, och en svartkonstbok | Eva Wigström | 1881 | Weather and season signs are scattered through the folktro section: **about 15–25**. How: grep of the IA djvu text for regn/väder/frost/åska, then reading each hit | IA scan (Google-digitised), with a full-text djvu.txt | Raw OCR, fair (fraktur-free antikva). Usable with light correction | https://archive.org/metadata/folkdiktningvis00wigsgoog ; https://archive.org/download/folkdiktningvis00wigsgoog/folkdiktningvis00wigsgoog_djvu.txt | IA `folkdiktningvis00wigsgoog`, 437 images. **Image n = printed page + 14.** Weather pages: n148 (p. 134), n149 (p. 135), n169 (p. 155), n176–177 (pp. 162–163), n288 (p. 274), n299 (p. 285). Suggested range n145–n300 | IA, public domain (1881) |
| Penu proverbiale | Christofer Larsson Grubbe | 1665 | Whole book: 915 printed pp. of A–Ö sections. Weather count **unknown**. There is **no thematic register**: the LB parts list holds only a dedication, "Then gunstige Läsaren", letter sections A–Ö, Errata, and two appended poems (Quærela, Ållderdoms Tröst). Weather proverbs can only be found under their headwords, e.g. R (pp. 681–705), S (pp. 705–789) and W (pp. 840–884) | Litteraturbanken facsimile only | **Scan only**: `searchable: false`, no text layer, fraktur | https://litteraturbanken.se/api/get_work_info?lbworkid=lb10176839 | Litteraturbanken, `GrubbeCL/PenuProverbiale`. Image = page + 16 (pagename "1" = imagenumber 17). Candidate ranges: R images 697–721, W images 856–900, S images 721–805 | LB pd |
| Svenska ordstäv eller vad prästen sa om nattvardsgästerna … | Fredrik Ström | 1929 | The "Svenska ordstäv" part runs pp. 49–296. Weather content **not checked** | Litteraturbanken facsimile | OCR (`searchable: true`), not proofread | https://litteraturbanken.se/api/get_work_info?lbworkid=lb1191999 | Litteraturbanken, `StrömF/SvenskaOrdstäv`, pp. 49–296 | LB pd |
| Plägseder och skrock bland Dalslands allmoge … | J. Henriksson | 1889 | Ch. 1 "Plägseder och skrock" (pp. 13–26) is mostly customs and omens. Grep found few true weather sayings: **about 5–10** (estimate). Ordspråk on pp. 111–116 | Litteraturbanken facsimile with a PDF that has a text layer | OCR, fair | https://litteraturbanken.se/api/get_work_info?lbworkid=lb1623277 | Litteraturbanken, `HenrikssonJ/PlägsederOchSkrock`, images about 17–30 and 115–120 | LB |
| Allmogelif i Vestergötland | K. O. Tellander | 1891 | Grep hits on images 45, 62, 66, 70, 74, 79, 88 (4–5 weather terms each). Count **not estimated** | Litteraturbanken facsimile with a PDF that has a text layer | OCR | https://litteraturbanken.se/api/get_work_info?lbworkid=lb1620805 | Litteraturbanken, `TellanderKO/Allmogelif` | LB |
| Svenska folkets seder … ("Svenska ordspråk" pp. 237–256) | P. G. Berg | 1846 | 20 pp. of proverbs. Weather share unknown | LB facsimile. The PDF export has **no text layer** (about 5 KB of text from 268 pp.) | Scan only (for us) | https://litteraturbanken.se/api/get_work_info?lbworkid=lb11477572 | Litteraturbanken, `BergPG/SvenskaFolketsSeder`, pp. 237–256 | LB pd |
| Några bidrag till kännedom om svenskt allmogeliv (Uppland) | E. Grip | 1917 | Ordspråk pp. 243–247; "Utforskande av framtiden" pp. 170–176; "Årets högtider" pp. 34–73. Not counted | LB facsimile. The PDF has no text layer | Scan only (for us) | https://litteraturbanken.se/api/get_work_info?lbworkid=lb1180356 | Litteraturbanken, `GripE/SvensktAllmogeliv`, pp. 34–73 and 170–176 | LB |
| Calendarium, eller Almanach och Lille Prognosticon … 1628 | David Herlitz | 1628 | 32 pp. Includes a "Prognosticon" (weather forecast) section. Count unknown | LB facsimile | Scan only, fraktur | https://litteraturbanken.se/api/get_work_info?lbworkid=lb2516041 | Litteraturbanken, `HerlitzD/Calendarium`, images 1–32 | LB `license: pd` |
| Finnish–Swedish-language almanacs 1623–1727 (Forsius, Thuronius, Flachsenius, Kexlerus, Ringius, Tammelin, Hasselbom) | Univ. of Helsinki almanac office | 1623–1727 | About 28 years listed, about 11 with PDF scans. Each scan holds the cover, the first chapter and the 12 calendar chapters. The page itself says nothing about weather content | PDFs on almanakka.helsinki.fi | Scan only. The page itself calls them black-and-white copies of poorer quality | https://almanakka.helsinki.fi/en/archive/supplementary-archival-material/finnish-swedish-language-almanacs-1623-1727 | Not one of the OCR tool's input kinds (plain PDFs). It would need a new source kind or manual upload | not stated |
| Svenskt dialektlexikon | J. E. Rietz | 1862–67 | Dictionary. Useful as a finder only. Not counted | Runeberg e-text | Runeberg OCR | https://runeberg.org/dialektl/ (also IA `arkivkopia.se-runeberg-dialektl`) | Runeberg `dialektl` | Runeberg |

Not opened, so no rows: Bohuslänska folkminnen (Arill 1922), IA `bohuslanskafolkm00aril`; and LB items such as `ChristofferssonO/SagorSkytte` (Folkminnen från Skytts härad), `OlssonHelmer/FolklivOchFolkdikt`, and `Anonym/SagorOchSägner` (Vestergötland, Skrock och Ordspråk). These appeared in API listings only. See Leads.

## Samples

**Ström 1926** (printed page; image = page + 7). From the PDF text layer, line breaks joined:
- p. 304: "Kall sommar gör varm lada."
- p. 304: "Barvintern är dyrare än snövintern."
- p. 305: "När bokållon äro tjocka och tunga och nötter och ekållon hänga i klunga, då kommer en vinter lång och hård och gömmer i snö både åker och gård."
- p. 305: "Grön jul gör vit påsk."
- p. 306: "När april blåser i sitt horn, blir ymnigt hö och vackert korn."
- p. 336 ("Väder och vind"): "Samma väder varar icke månaden ut, en envis vind har också ett slut."
- pp. 315–319 (sun/moon chapter, fragments): "Efter åskregn skiner solen." / "Solskensregn vänder icke snart igen." / "Morgonens regnbåge betyder väta, …" (the line continues and was cut off in my extract)

**Wigström 1881** (IA djvu text, OCR errors kept):
- p. 134 (n148): "Det är bra när det är frostväder under båda frostnättema (24 — 25 Mars), ty då skadar ej sedan frosten detta årets gröda."
- p. 135 (n149): "När orren spelar starkt om efterhösten, väntar han vått väder. Det gör också »musvråken» när han flyger ned mellan buskame."
- p. 162 (n176): "Bygger denne fogel [skatan] sitt näste högt i trädtoppame, blir det en regnig sommar … bygger hon lågt, väntar hon en torr sommar."
- p. 274 (n288): "Dessa dagars, väderlek bestämmer vädret for hela den följande veckoflocken" (the temperdagar 4 Mars, 2 Juni, 16 September, 16 November); "Hornufvens skrik bådar kall väderlek."
- p. 285 (n299): "af hennes [mårtensgåsens] bröstben spå kommande vinters väderlek. Är detta ben tjockt och mörkt, faller mycken snö, men är det klart, blir det sträng, bar frost."

**Grubbe 1665, Herlitz 1628, Helsinki almanacs, Rietz, Berg, Grip:** no samples. These are scans with no text layer, or I did not read the pages, and I have not invented any.

## Claims

- {claim: "Ström 1926 is on Litteraturbanken as a facsimile with OCR (searchable true, proofread false, license pd), 364 images; the contents page lists chapters 'Om tid och årstid, om helg och fest' p. 302, 'Om sol, måne och stjärnor' p. 315 and a section 'Väder och vind' p. 336", source: https://litteraturbanken.se/api/get_work_info?lbworkid=lb1192030 + PDF text layer image 358, publisher: Litteraturbanken, pub_date: work updated 2021-11-01, accessed 2026-12-24, confidence: high, class: fact}
- {claim: "Weather sayings are only a small share of Ström's roughly 7,000 proverbs (about 30–40, my estimate)", source: same PDF, images 309–326 and 343, publisher: Litteraturbanken, pub_date: 1926, accessed 2026-12-24, confidence: medium, class: estimate}
- {claim: "Granlund 1870 'Svenska folket i sina ordspråk' was not found on IA or Litteraturbanken", source: IA advancedsearch; https://litteraturbanken.se/api/list_all/…?filter_string=ordspråk, publisher: IA/LB, pub_date: n/a, accessed 2026-12-24, confidence: medium (absence), class: negative finding}
- {claim: "Penu proverbiale on LB has no thematic register; its parts are letter sections A–Ö plus Errata and two appended poems; it is not searchable (no OCR)", source: https://litteraturbanken.se/api/get_work_info?lbworkid=lb10176839, publisher: Litteraturbanken, pub_date: work updated 2011-06-17, accessed 2026-12-24, confidence: high, class: fact}
- {claim: "Wigström 1881 IA scan: printed page = image n − 14; weather signs on pp. 134–135, 155, 162–163, 274, 285", source: https://archive.org/download/folkdiktningvis00wigsgoog/folkdiktningvis00wigsgoog_djvu.xml, publisher: Internet Archive, pub_date: 1881, accessed 2026-12-24, confidence: high, class: fact}
- {claim: "Univ. of Helsinki offers PDF scans of Swedish-language Åbo almanacs (Thuronius 1660, Flachsenius 1663/1672/1674, Kexlerus 1666/1678, Ringius 1676, Tammelin 1700/1701, Hasselbom 1727) holding the cover, the first chapter and the 12 calendar chapters; Helsinki-horizon almanacs from 1810 on are said to be digitised in digi.kansalliskirjasto.fi", source: https://almanakka.helsinki.fi/en/archive/supplementary-archival-material/finnish-swedish-language-almanacs-1623-1727 (the 1810+ statement comes from search-result text for almanakka.helsinki.fi/arkisto, not opened), publisher: Helsingin yliopisto, pub_date: n/a, accessed 2026-12-24, confidence: high / low (1810+), class: fact}
- {claim: "Penu proverbiale has a lemma list of over 3,900 expressions", source: tidsskrift.dk/nsil/article/download/19261/16888/43843 (search snippet only, NOT opened), publisher: NSIL, pub_date: ?, accessed 2026-12-24, confidence: low, class: unverified}
- {claim: "Berg 1846 and Grip 1917 LB PDF exports carry no text layer", source: the PDFs at files.litteraturbanken.se/live/faksimil/lb11477572.pdf and lb1180356.pdf, publisher: LB, accessed 2026-12-24, confidence: high, class: fact}

## Leads

1. **Litteraturbanken is the richest finder.** `https://litteraturbanken.se/api/list_all/etext,faksimil,etext-part,faksimil-part?filter_string=<term>` returns titles with their author/title paths, and `get_work_info` returns `searchable`, `proofread`, page→image maps, and parts with page ranges. Next queries: "skrock", "folktro", "väderlek", "bondepraktika", "almanach" (done, results below).
2. LB almanacs worth a look: `ForsiusSA/Almanach` (1617), `NicanderKA/Almanach`, `PlanbergP/StändigÅrsRäkning` (1784, perpetual "runstav" almanac, which would carry märkesdagar), `NormanC/SättAtNyttjaRunstafwen` (runstav guide, so märkesdagar), and `KlemmingGE/SverigesKalendariska1–2`, a bibliography of every Swedish almanac 1749–1879 that can be used to find runs.
3. The PDF text-layer route works for LB OCR'd works (Ström, Henriksson, Tellander). It does not work for Berg or Grip, which LB reports as `searchable: true` but whose PDFs have no text. LB may keep its OCR elsewhere. Ask the LB API or use Korp.
4. Wigström 1881 is also on LB? Only `WigströmE/Folkdiktning1` (the 1880 volume) appeared there. The 1881 "Andra samlingen" seems to be on IA only.
5. Unopened candidates: IA `bohuslanskafolkm00aril` (Bohuslänska folkminnen 1922); LB `ChristofferssonO/SagorSkytte`, `OlssonHelmer/FolklivOchFolkdikt`, `Anonym/SagorOchSägner` (Vestergötland skrock & ordspråk); IA `kernssagorsprid00svgoog` (Gotland).
6. NSIL article (tidsskrift.dk 19261) on Grubbe: open it for a thematic count of the weather proverbs.

## Looked for, not found

- Granlund 1870: not on IA (advancedsearch, creator/title) or Litteraturbanken (list_all "ordspråk"). One web search also found nothing. KB/Google Books were not checked within budget.
- Ström 1926: not on IA (found on LB instead).
- digi.kansalliskirjasto.fi: the search page is JS-only and the REST endpoint returned HTML. The Finna API returned a Cloudflare 403. The Tammelin 1724 almanac and the digi almanac runs were therefore **not verified**.
- Runeberg `rietz`, `sdl`, `folkfolk`: 404. Rietz is at `dialektl`.
- "Folkminnen och folktankar" / "Svenska folkminnen": no IA hits on title "folkminnen" except Bohuslänska folkminnen 1922. DiVA and KB not checked.
- Djurklou 1860 and Säve (Gotländsk ordbok): not found in the IA title query. One IA identifier (`gotla-ndsk-ordbok-a-n-p-a-sa-ve`) appeared but its title failed to print, so it is unverified.
- No secondary count of weather proverbs in Penu proverbiale was found.
