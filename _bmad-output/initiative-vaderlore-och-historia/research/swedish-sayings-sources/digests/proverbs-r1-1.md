# Digest proverbs-r1-1: older printed Swedish proverb collections and folklore books (1600s to early 1900s)

Accessed 2026-12-24. Scope: printed ordspråk collections and folklore books. Bondepraktikor and Hildebrandsson 1883/1894 were skipped because they are already known.
Method: catalogue checks in Libris (xsearch API), Internet Archive (advancedsearch API), the Litteraturbanken API, Gutenberg and Runeberg. Each digitised text was downloaded in full and searched with regex (regn|väder|wäder|vinter|sommar|snö|åska|frost|köld|blåst|storm|mulen|solsken …). The hits were then read by hand.

**Bottom line:** the general proverb collections hold few weather sayings: about 1% or less of their entries, roughly 5–30 per book. Folklore books with a *folktro* chapter give more sayings per page. Wigström's two books pack 10–20 weather signs into 2 pages. No collection in this area has a dedicated weather chapter, except possibly Grubb, whose contents were not sampled.

## Sources

| # | title | author | year | size estimate (weather sayings + how) | access route | text quality | URL opened | OCR-tool ref (kind + id + pages) | terms (brief) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Folkdiktning, visor, sägner, sagor, gåtor, ordspråk, ringdansar, lekar och barnvisor | Eva Wigström | 1880 | **~25–35**. 15–18 weather signs and märkesdagar on scans 0135–0136 alone (counted by hand). A regex sweep of all 324 scans found more scattered in the ordspråk/gåtor section and in folktales; that tail is estimated, not counted. | Runeberg, page by page | Proofread (every one of the 324 scans says "korrekturlästs minst en gång") | https://runeberg.org/wefolkdikt/ ; https://runeberg.org/wefolkdikt/0135.html ; …/0136.html | runeberg dir `wefolkdikt`, scans 0001–0324; dense block 0133–0136 | Runeberg: public domain (1880) |
| 2 | Ordspråksboken. Den svenska ordspråksboken innehållande 3160 ordspråk | anonymous (L. J. Hiertas förlag) | 1865 | **~30 entries mention weather, ~12 of them weather lore proper**. All 98 pages searched by regex, giving 45 hits; figurative uses like "snöhvit" were removed by hand. That is ~1% of 3,160. | Runeberg, page by page | Proofread (page 0007 says "korrekturlästs minst en gång"; other pages not each checked) | https://runeberg.org/dsordspr/ | runeberg dir `dsordspr`, scans 0007–0104 (printed p. = scan − 6) | Runeberg: public domain (1865) |
| 3 | Samling af swenska ordspråk … | Lars Rhodin | 1807 | **~6–8 weather sayings**. Regex over the whole Gutenberg text (6,572 lines) gives 10 hits; about 6 are weather lore. | Gutenberg ebook #56567 (plain text) plus an IA scan | Proofread (PGDP, "Online Distributed Proofreading Team"). The IA OCR has long-s errors ("ftrabo"). | https://www.gutenberg.org/cache/epub/56567/pg56567.txt ; https://archive.org/stream/samlingafswenska00rhoduoft/samlingafswenska00rhoduoft_djvu.txt | Not needed (proofread text exists). IA id `samlingafswenska00rhoduoft` | Gutenberg licence; public domain |
| 4 | Folkdiktning: visor, folktro, sägner, och en svartkonstbok | Eva Wigström | 1881 (IA metadata; Göteborg, T. Hedlund) | **~15–25**. Weather signs cluster on printed pp. 134–135 (6–8 counted), plus a Bjäre temperdagar passage, Mårtensgås-bone spådom, regnbåge/fish lore and others found by regex (56 raw hits, many in ballads). | Internet Archive (Google scan, Harvard copy) | Raw OCR (Google), readable with some errors ("frostnättema", "ifnullsorken") | https://archive.org/stream/folkdiktningvis00wigsgoog/folkdiktningvis00wigsgoog_djvu.txt ; https://archive.org/metadata/folkdiktningvis00wigsgoog/metadata | IA id `folkdiktningvis00wigsgoog`; re-OCR the folktro section around printed pp. 120–140 (image positions not determined) | IA: "NOT_IN_COPYRIGHT" |
| 5 | Wärend och wirdarne (2nd ed.) | Gunnar Olof Hyltén-Cavallius | 1921 (1st ed. 1863–68) | **~10–20 weather beliefs**, told in running prose rather than as sayings (åska/Gofar, vädersol/sol-ulf, hafsfrun foretelling storms, Noa-skeppet, väderilar). Based on 83 regex hits, most of them non-sayings. | Internet Archive | Raw OCR, mostly good | https://archive.org/stream/wrendochwirdar01hylt/wrendochwirdar01hylt_djvu.txt (also IA `warend-och-wirdarne`) | IA id `wrendochwirdar01hylt`; weather passages around printed pp. 205–220 (Kap. III Hedna-Tro; p. 214 header seen next to the vädersol passage) | IA: public domain |
| 6 | Penu proverbiale dhet är: ett ymnigt förrådh aff allehanda gambla och nya swenska ordseeder och lährespråk | Christopher L. Grubb (Grubbe, ca 1593–1681) | 1665 (2nd ed. 1677–78) | **Unknown, not sampled.** The book has >3,900 expressions (Sköldberg 2010, per the search snippet) on [17] + 915 pages (Libris). Assuming the ~1% weather share seen in sources 2 and 3 gives an unverified guess of 30–60. | Litteraturbanken facsimile (GUB copy); GUB handle; 1677–78 ed. at Umeå (urn:nbn:se:umu:eod-169) | **Scan only** (Litteraturbanken doc_type "faksimil", no etext). 17th-century blackletter. | https://litteraturbanken.se/forfattare/GrubbeCL/titlar/PenuProverbiale/info (via Libris 13455377); Litteraturbanken API list_all?filter_string=Penu | litteraturbanken path `GrubbeCL/titlar/PenuProverbiale`, pages 1–915 (imagenumber = pagename + 16; front matter is pagename −16…−1). A weather-word sample of ~30 pages should come before a full run. | Litteraturbanken rights page (Libris link http://litteraturbanken.se/om/rattigheter); public domain |
| 7 | Svenskarna i sina ordspråk jämte sju tusen svenska ordspråk … | Fredrik Ström (1880–1948) | 1926 (also 1939; abridged "Svenska ordspråk" 1963/1981) | Unknown. The book is arranged by subject (title: "om gud, djävulen, mannen, kvinnan … liv …"), so a nature/weather group is plausible but **unverified**. | Print only, as far as checked (no IA hit) | Print only | http://libris.kb.se/bib/1192030 (catalogue record via xsearch) | none found | Ström d. 1948, so public domain in Sweden since 2019 |
| 8 | Ordspråk och talesätt: med förklaringar | Pelle Holm (1888–1980) | 1964 (many reprints; 1980 "Ett ord i rättan tid och 3529 andra …") | Unknown; ~3,530 entries per the 1980/1984 titles | Print only | Print only (in copyright) | http://libris.kb.se/bib/8218149 | none | In copyright; short quotes OK under project policy |
| 9 | Osed och ordsed: 1234 … ordspråk … ur Grubbs Penu proverbiale | Per Erik Wahlund (ed.) | 1968 (also 1988, 1990) | Unknown; 1,234 selected Grubb proverbs with commentary | Print only | Print only (modern edition, in copyright) | http://libris.kb.se/bib/869069 | none | In copyright |
| 10 | Svenska folket i sina ordspråk: föredrag | Victor Granlund | 1870/1871 | Unknown; a lecture, probably short | Not found digitised (no IA hit) | Print only (as far as checked) | http://libris.kb.se/bib/2672541 | none | Public domain |

Ranking by sayings per hour (best first): **1 (Wigström 1880, Runeberg)** is proofread and has a dense block, so it can be harvested in under an hour. Next **2 (Ordspråksboken 1865)**: the regex list is already done, so it takes ~15 min to finalise. Then **3 (Rhodin, Gutenberg)**, which is quick but tiny. Then **4 (Wigström 1881)** at raw OCR quality and **5 (Wärend)**, which is prose and needs paraphrase-to-saying judgement. **6 (Grubb)** needs re-OCR of blackletter before its yield is known. 7–10 are print only.

## Samples

All quotes are verbatim as retrieved. Runeberg pages are proofread; IA quotes reproduce the OCR, errors included.

**1. Wigström 1880, Runeberg wefolkdikt**
- "är denna dag klart väder och solsken, blir året rikt och godt" (St. Påls dag). Scan 0135.
- "Regnar det Sjusofvaredag, blir det regn hela sju veckor derefter". Scan 0135.
- "Äta hundarne gräs, vänta de regn, likaså katten när han sofver på hjernan och svinen när de gnällande slåss om sänghalmen." Scan 0135.
- "«Aftonrodnad har intet att sätta; men morgonrodnad ger en våter hätta»". Scan 0135.
- "«för Peter Katt (22 Februari) lyfter vintern på sin hatt.»". Scan 0135.
- "När nymånen tändes Onsdag och Lördag, blir det regn till nästa månskifte." Scan 0136.
- "Det bådar äfven blåst och storm, när sotet glöder på grytbottnen eller kittelringen." Scan 0136.

**2. Ordspråksboken 1865, Runeberg dsordspr** (printed page = scan − 6)
- "Alla moln gifva inte regn." Scan 0008 (p. 2).
- "Efter dunder faller regn." / "Efter hett solsken faller gerna slagregn." Scan 0035 (p. 29).
- "En mulen morgon gör en klar dag." Scan 0037 (p. 31).
- "Smått regn stillar ofta stort väder." Scan 0087 (p. 81).
- "Sommaren föder, vintern öder." Scan 0088 (p. 82).

**3. Rhodin 1807, Gutenberg #56567** (line numbers in the Gutenberg .txt; no printed pages in the e-text)
- "Mulen morgon gör en klar dag." Line 4786.
- "Östanwäder och qwinnoträta börjas med storm och slutas med wäta." Line 6123.
- "Det man gjömmer i snö, kommer igen i tö." Line 1822.
- "En swala gör ingen sommar." Line 2330.
- "Om ej åskan wore, finge man ingen frid för småtroll." Line 5174.

**4. Wigström 1881, IA folkdiktningvis00wigsgoog** (raw OCR)
- "Det är bra när det är frostväder under båda frostnättema (24 — 25 Mars), ty då skadar ej sedan frosten detta årets gröda." Printed p. 134.
- "När orren spelar starkt om efterhösten, väntar han vått väder. Det gör också »musvråken» när han flyger ned mellan buskame." Printed p. 135.
- "Dessa dagars, väderlek bestämmer vädret for hela den följande veckoflocken" (the Bjäre temperdagar of 4 Mar, 2 Jun, 16 Sep, 16 Nov). Page not determined.
- "Hornufvens skrik bådar kall väderlek." Page not determined.
- "af hennes bröstben spå kommande vinters väderlek. Är detta ben tjockt och mörkt, faller myc- ken snö, men är det klart, blir det sträng, bar frost." (Mårtensgås). Page not determined.

**5. Hyltén-Cavallius, Wärend och wirdarne 1921, IA wrendochwirdar01hylt** (raw OCR)
- "solen förföljes af en glupande ulf (sol-ulf, vädersol)". Around p. 214–215.
- "rend får namn af Gofar-regn, Gobonda-regn eller Asa-" (regn during thunder). Kap. on åskans gud, page not determined.
- "Somliga dagar, när det stundar till oväder, brukar Haf-[frun] …" Page not determined.
- "tager deraf förebåd om väderleken. När Noa-skeppet står rätt …" Page not determined.

**6–10:** no samples. Grubb is scan only and was not sampled; 7–10 are print only.

## Claims

- {claim: Runeberg's "Ordspråksboken … innehållande 3160 ordspråk" (1865, Hierta) is online page by page with proofread pages; ~30 of 3,160 entries mention weather. source: https://runeberg.org/dsordspr/ ; publisher: Project Runeberg; pub_date: 2012-10 (adaptation); accessed 2026-12-24; confidence: high (count from a full regex sweep plus hand filter); class: fact + estimate}
- {claim: Wigström's Folkdiktning (1880) is fully proofread on Runeberg (324/324 scans), and scans 0135–0136 hold a dense run of weather signs and märkesdagar. source: https://runeberg.org/wefolkdikt/0135.html ; publisher: Project Runeberg; pub_date: page stamp 2023-12-12; accessed 2026-12-24; confidence: high; class: fact}
- {claim: Rhodin's "Samling af swenska ordspråk" (1807) exists as a PGDP-proofread Gutenberg e-text (#56567, released 2018-02-13) and contains only ~6–8 weather sayings. source: https://www.gutenberg.org/cache/epub/56567/pg56567.txt ; publisher: Project Gutenberg; pub_date: 2018-02-13; accessed 2026-12-24; confidence: high; class: fact + estimate}
- {claim: Grubb's Penu proverbiale (1665) is at Litteraturbanken as a facsimile only (no etext), GUB copy, 915 numbered pages plus front matter; a 1677–78 edition is digitised at Umeå UB. source: Litteraturbanken API https://litteraturbanken.se/api/list_all/etext,faksimil,pdf?filter_string=Penu ; Libris http://libris.kb.se/bib/13455377 and http://libris.kb.se/bib/19593476 ; publisher: Litteraturbanken / KB; pub_date: n.d.; accessed 2026-12-24; confidence: high; class: fact}
- {claim: The author's name is catalogued as "Grubbe, Christofer Larsson, ca 1593-1681"; the brief's date of 1665 is correct for the 1st ed. Rhodin's Gutenberg preface (per a search snippet) says Norrköping 1656, which conflicts with Libris. source: http://libris.kb.se/bib/2515799 ; publisher: KB Libris; accessed 2026-12-24; confidence: high for Libris, low for the 1656 claim; class: fact / conflict}
- {claim: Penu proverbiale has more than 3,900 expressions (lemma list). source: https://tidsskrift.dk/nsil/article/view/19261 (Sköldberg 2010, NSiL), seen only as a search snippet; publisher: Nordiske Studier i Leksikografi; pub_date: 2010; accessed 2026-12-24; confidence: medium (article not opened); class: secondary}
- {claim: Wigström's 1881 "Folkdiktning: visor, folktro, sägner, och en svartkonstbok" is on IA as a Google scan (raw OCR, NOT_IN_COPYRIGHT) with weather signs on pp. 134–135. source: https://archive.org/metadata/folkdiktningvis00wigsgoog/metadata ; publisher: Internet Archive; accessed 2026-12-24; confidence: high (the year comes from IA metadata, not checked against Libris); class: fact}
- {claim: Wärend och wirdarne (1921 ed.) is on IA with raw OCR; its weather material is prose belief, not formulaic sayings. source: https://archive.org/stream/wrendochwirdar01hylt/wrendochwirdar01hylt_djvu.txt ; publisher: Internet Archive; accessed 2026-12-24; confidence: medium-high; class: fact + judgement}
- {claim: The real names behind the brief's guesses: "F. Ström" = Fredrik Ström, Svenskarna i sina ordspråk … sju tusen svenska ordspråk (1926); "Holm" = Pelle Holm, Ordspråk och talesätt (1964); "Granlund" = Victor Granlund, Svenska folket i sina ordspråk (1870). None was found digitised on IA. source: Libris xsearch records 1192030, 8218149, 2672541; publisher: KB; accessed 2026-12-24; confidence: high for existence, medium for "not digitised" (only IA was checked, not KB/Google Books); class: fact}
- {claim: General proverb collections run at about 1% weather sayings, so they give a poor yield per hour compared with folktro chapters. source: derived from sources 2 and 3 above; accessed 2026-12-24; confidence: medium (2 books sampled); class: inference}

## Leads

- **Grubb sample:** re-OCR ~30 Litteraturbanken pages of `GrubbeCL/titlar/PenuProverbiale` (e.g. pp. 1–30) to measure the weather share before running all 915 pages. Proposed sources.toml entry: kind litteraturbanken, path `GrubbeCL/titlar/PenuProverbiale`, pages 1–30 as a pilot.
- **Wigström 1881:** re-OCR the folktro section of IA `folkdiktningvis00wigsgoog`. Find the image positions in the IA viewer for printed pp. ~120–140 and the Bjäre/Mårtensgås passages.
- **Ström 1926 (7,000 proverbs, subject-arranged):** check KB digitalt / Google Books for a scan and look for a "naturen/väder" group. Ström died in 1948, so the book is public domain and fair game for OCR if a scan exists.
- **Säve, Gotländska minnen (1859; Libris 2141741)** and **P. A. Säve's Gotländska skrifter**: not opened. They may hold Gotland weather sayings.
- **Wigström's other books** (e.g. "Från herresäten och bondgårdar" 1908, IA `frnherresten01wigs`): not searched.
- **Magdalena Hellquist, "Bättre grå kaka än ingen smaka: ordspråk och talesätt i övre Norrland"** (1986/1995, Libris 7757513): modern regional collection, print only, worth a library check.
- **Rietz, Svenskt dialektlexikon (1862–67), and Djurklou**: not reached within budget.

## Looked for, not found

- An etext or OCR text of Penu proverbiale: Litteraturbanken has the facsimile only, and IA advancedsearch `title:(penu proverbiale)` returned 0 hits.
- Fredrik Ström and Victor Granlund on Internet Archive: 0 hits by title or creator.
- Any Swedish proverb book on Gutenberg besides Rhodin: subject "Proverbs, Swedish" lists one ebook only.
- A dedicated weather chapter in Ordspråksboken 1865 or Rhodin 1807: both are alphabetical, with no thematic sections.
- Libris title search "väderleksspråk": 0 hits.
