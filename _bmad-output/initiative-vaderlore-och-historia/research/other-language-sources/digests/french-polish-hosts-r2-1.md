---
dimension: French and Polish collections — host terms and item rights labels
round: 2
accessed: 2026-12-23
method: curl fetches from the hosts themselves, plus web.archive.org captures where a host refused (403) or served JavaScript only; no text proxies
---

# French and Polish hosts, round 2 (digest 1)

All access dates are 2026-12-23. Quotes are copied word for word from the text I fetched. OCR spelling errors in archive.org `_djvu.txt` files have been fixed only where noted.

## Host terms

### 1. Gallica / BnF: conditions for reusing Gallica content
- Live URL `https://gallica.bnf.fr/edit/und/conditions-dutilisation-des-contenus-de-gallica`: HTTP 403. The Wayback capture 20261222135924 also returned 403.
- **URL actually read:** `https://web.archive.org/web/20250102064820/https://gallica.bnf.fr/edit/und/conditions-dutilisation-des-contenus-de-gallica` (Wayback capture of 2025-01-02).
- Quotes (French, verbatim):
  - "1/ Les contenus accessibles sur le site Gallica sont pour la plupart des reproductions numériques d'œuvres tombées dans le domaine public provenant des collections de la BnF."
  - "La réutilisation non commerciale de ces contenus est libre et gratuite dans le respect de la législation en vigueur et notamment du maintien de la mention de source des contenus telle que précisée ci-après : « Source gallica.bnf.fr / Bibliothèque nationale de France » ou « Source gallica.bnf.fr / BnF »."
  - "La réutilisation commerciale de ces contenus est payante et fait l'objet d'une licence."
  - "des reproductions de documents conservés dans les bibliothèques ou autres institutions partenaires de la BnF. Ceux-ci sont signalés par la mention : « Source gallica.bnf.fr / Nom du partenaire de la BnF ». L'utilisateur est invité à s'informer auprès de ces bibliothèques ou institutions de leurs conditions de réutilisation."
  - "des reproductions de documents protégés par un droit d'auteur appartenant à un tiers. Ces documents ne peuvent être réutilisés (reproduits et/ou diffusés) sans l'obtention préalable de l'autorisation du titulaire de droits, sauf dans le cadre de la copie privée."
  - "3/ Les présentes conditions d'utilisation des contenus de Gallica sont régies par la loi française. En cas de réutilisation prévue dans un autre pays, il appartient à chaque utilisateur de vérifier la conformité de son projet avec le droit de ce pays."
  - "Les métadonnées sont soumises à la licence EtaLab, laquelle autorise un usage libre et gratuit sous réserve de mentionner la source (BnF / Gallica)."
- **BnF CGV PDF** `https://www.bnf.fr/sites/default/files/2026-10/CGV_2026.pdf`, read live (HTTP 200, 7 pages). These are the sales terms for ordered reproductions, not the Gallica terms. §1.3.4: "Les documents reproduits peuvent faire l'objet d'une utilisation privée ou d'une utilisation publique ; cette dernière pouvant être soit non commerciale soit commerciale. Dans le cas d'une utilisation commerciale, une demande de licence d'utilisation doit être déposée par l'acheteur ou par l'utilisateur auprès du département Images et prestations numériques avant toute utilisation des documents reproduits."
- Caveat: the newest readable copy of the Gallica terms is from 2025-01-02. The live page has not been read in 2026.

### 2. Internet Archive Terms of Use
- `https://archive.org/about/terms.php` redirects to `https://archive.org/about/terms`. It returned HTTP 200, but the page is JavaScript only: "Javascript is required for this site."
- The Wayback copy `https://web.archive.org/web/20261022223159/https://archive.org/about/terms` is also JavaScript only and holds no terms text.
- **Terms text: not found.** I did not try help.archive.org because the tool budget ran out.
- What I did read: archive.org item metadata JSON. See the Collections section for each item's fields.

### 3. HathiTrust
- The live AUP and rights-database pages returned HTTP 403.
- **AUP actually read:** `https://web.archive.org/web/20260527060820/https://www.hathitrust.org/the-collection/terms-conditions/acceptable-use-policy/` (capture of 2026-05-27).
  - "HathiTrust includes materials that are copyrighted as well as many that are not. Because duration of copyright terms varies among nations, the access you receive to material in HathiTrust is based on your geographic location as determined by IP address, the bibliographic information we receive from libraries, on manual reviews of various sources of copyright, and on permission provided by rightsholders."
  - "Allowable uses for each item are documented via the Access and Use policy linked to from the item. You need to make your own assessment of the copyright or other legal concerns related to uses beyond those provided by HathiTrust for particular works."
  - "Metadata provided by HathiTrust may generally be re-used for any purpose, though some sets of metadata may have specific conditions of use that will be noted at the point of distribution."
- **Rights database actually read:** `https://web.archive.org/web/20251125133544/https://www.hathitrust.org/the-collection/preservation/rights-database/` (capture of 2025-11-25).
  - Code table: "pd" = "public domain"; "pdus" = "public domain only when viewed in the US".
  - "Works published outside the US prior to 1929 are in the public domain; however, due to the variations in copyright law in countries outside the US, it is estimated that 1899 is the earliest date works published in these countries may still be under copyright. Therefore, users accessing the volume from US IP addresses will have access to the works published outside the US from 1899 through 1929; however, users with non-US IP addresses will not (ATTRIBUTE name=pdus and REASON name=bib)."
- Not read: the per-item "Access and Use policy" pages for pd items, such as the rights-statements page. The Wayback lookup returned 404.

### 4. Google Books: usage guidelines in public-domain scans
- **URL actually read:** `https://archive.org/download/lelivredesprove00denigoog/lelivredesprove00denigoog_djvu.txt`. This is the OCR text of a Google-digitised copy, Le Roux de Lincy 1842, vol. 1. Its front matter reproduces Google's notice. The OCR has French-accent artefacts, which I fixed in these quotes: "générations"→"generations", "hâve"→"have", "thèse"→"these", "légal"→"legal", "spécifie"→"specific".
  - "Usage guidelines Google is proud to partner with libraries to digitize public domain materials and make them widely accessible. Public domain books belong to the public and we are merely their custodians."
  - "+ Make non-commercial use of the files We designed Google Book Search for use by individuals, and we request that you use these files for personal, non-commercial purposes."
  - "+ Maintain attribution The Google "watermark" you see on each file is essential for informing people about this project and helping them find additional materials through Google Book Search. Please do not remove it."
  - "+ Keep it legal Whatever your use, remember that you are responsible for ensuring that what you are doing is legal. Do not assume that just because we believe a book is in the public domain for users in the United States, that the work is also in the public domain for users in other countries."
- Note: the notice is phrased as requests ("we request", "We also ask that you") and concerns "the files". It does not mention quoting the wording of the text.
- Not read: a books.google.com page that hosts these guidelines.

### 5. Polona / Biblioteka Narodowa (BN)
- `https://bn.org.pl/en/about-us/regulations/` (live, HTTP 200) lists "Conditions of use of the National Library of Poland" and "Regulations for the use of the Palace of the Commonwealth". It links PDFs /download/document/1794812340.pdf, 1794551137.pdf and 1718364484.pdf, which I did not read.
- `https://bn.org.pl/download/document/1734945572.pdf` (live) is "Regulamin korzystania z Internetu i zasobów cyfrowych w siedzibie Biblioteki Narodowej". These are reading-room rules. §2.1 gives readers the right to "b) pobierania na własny użytek osobisty pojedynczych cyfrowych egzemplarzy (kopii) utworów. Szczegółowe zasady określają poszczególne licencje i warunki korzystania". Diacritics were restored here; pdftotext lost them.
- `https://bn.org.pl/download/document/1713272166.pdf` (live) is "CONDITIONS OF USE OF THE NATIONAL LIBRARY OF POLAND". It covers reading-room use and says nothing about reusing Polona online content. Line 171: "books may only be consulted in digital form, via the digital library Polona.pl."
- Polona's own terms or licence statement: **not found.** I tried `https://web.archive.org/web/2026/https://polona.pl/regulamin` (404) and `https://web.archive.org/web/2025/https://polona.pl/regulamin/` (404).

### 6. Europeana: usage guidelines for public-domain works
- **Not found.** The live page `https://pro.europeana.eu/page/usage-guidelines-for-public-domain-works` returned 403, and `https://web.archive.org/web/2026/...` returned 404. I found no PDF.

### 7. Project Gutenberg licence
- **URL actually read:** `https://www.gutenberg.org/policy/license.html` (live).
  - "These books are not restricted by copyright in the United States and anyone located in the United States — including Project Gutenberg and you — may read and distribute them. If you don't live in the United States you'll have to check the laws of the country you live in before downloading and distributing our ebooks."
  - "Such a Project Gutenberg ebook is made out of two parts: the book text not restricted by U.S. copyright lawand the non public domain Project Gutenberg trademark and license. If you strip the Project Gutenberg license and all references to Project Gutenberg from the text, you are left with a text unrestricted by U.S. intellectual property law. You can do anything you want with that text in the United States and most of the rest of the world." (The missing space in "lawand" is in the source.)
  - "Note that Project Gutenberg no longer uses the term public domain, because of the many different ways people interpret that term leading to misunderstandings concerning who may do what with Project Gutenberg texts."
  - "1.D. The copyright laws of the place where you are located also govern what you can do with this work. … The Foundation makes no representations concerning the copyright status of any work in any country outside the United States."
  - "Project Gutenberg is a registered trademark, and may not be used if you charge for the eBooks, unless you receive specific permission."
- On credit: the licence page I read has no clause requiring credit when quoting short extracts. The trademark terms govern redistributing the ebook with the PG name attached. Whether a "via Project Gutenberg" link counts as trademark use was not checked.

## Collections

### C1. Le Roux de Lincy, *Le livre des proverbes français*, 2nd ed. ("seconde édition, revue, corrigée et augmentée"), Paris, Adolphe Delahays, 1859, vol. 1
- **Copy A:** `https://archive.org/details/lelivredesprove01lero`. Host Internet Archive; scanned by University of Toronto (sponsor "University of Toronto", contributor "PIMS - University of Toronto").
  - Rights label: the metadata JSON `https://archive.org/metadata/lelivredesprove01lero/metadata` has **no `licenseurl`, `rights` or `possible-copyright-status` field.**
- **Copy B:** `https://archive.org/details/bub_gb_EFhsyJFJKqsC`. Host Internet Archive. This is a Google Books scan uploaded via the BUB tool; contributor "National Central Library of Florence", sponsor "Google".
  - Rights label, verbatim: `"licenseurl":"http://creativecommons.org/publicdomain/mark/1.0/"`. The uploader is a tool, so this label was not set by a library.
  - Its `_djvu.txt` shows "Digitized by Google" page marks but does not include the Google usage-guidelines front page.
- **Calendar-day content: YES.** I checked copy A's `_djvu.txt`.
  - Section: **"SÉRIE N° III. Temps. — Astres. — Cours de l'année. — Année. — Saisons. — Jours. — Heures."** The heading is taken from the Avertissement list, "3. Temps. — Astres. — Année. — Cours de l'année. — Saisons. — Jours. — Heures.", plus the OCR'd series header. It holds saint's-day headwords, many sourced to the "Calendrier des bons Laboureurs, pour 1618" and the "Almanach de Math. Laensberg".
  - Example headword **"Saint Médard."**: "S'il pleut le jour saint Médard, / Il pleuvra quarante jours plus tard." (Pluquet, Contes pop. et Prov., p. 129). It is followed by "S'il pleut le jour saint Médard, / Le tiers des biens est au hasard." and the gloss "La Saint-Médard le 8 juin."
  - Example under **Chandeleur**: "La veille de la Chandeleur / L'hiver se passe ou prend vigueur." Also "Le jour de la Chandeleur / Quant le soleil suit la bannière / L'ours rentre dans sa tanière." (Proverbe de l'ancien Dauphiné). Other headwords seen: Saint Barnabé, Saint Vincent, Saint-Jean, Saint-Martin.
- 1842 1st edition, Google copy: `https://archive.org/details/lelivredesprove00denigoog`. Metadata `"possible-copyright-status":"NOT_IN_COPYRIGHT"`; no licenseurl was seen in the fields I extracted.

### C2. P.-M. Quitard, *Dictionnaire étymologique, historique et anecdotique des proverbes et des locutions proverbiales de la langue française*, Project Gutenberg #51631
- URL: `https://www.gutenberg.org/cache/epub/51631/pg51631.txt`. Host Project Gutenberg. Released April 2, 2016; most recently updated October 23, 2024.
- The PG credits line says it was produced "from scanned images of public domain material from the Google Books project."
- Item label, verbatim: "This eBook is for the use of anyone anywhere in the United States and most other parts of the world at no cost and with almost no restrictions whatsoever. You may copy it, give it away or re-use it under the terms of the Project Gutenberg License included with this eBook or online at www.gutenberg.org. If you are not located in the United States, you will …"
- Edition year is not shown in the PG header I read. My unverified belief is 1842.
- **Calendar-day content: partial.**
  - Chandeleur: YES. Headword "=CHANDELEUR.= — A la Chandeleur, les grandes douleurs." (line 8410).
  - Saint-Médard: **no hit** for "Médard" or "Medard" in the full text.

### C3. Samuel Adalberg, *Księga przysłów, przypowieści i wyrażeń przysłowiowych polskich*, Warszawa 1889–1894
- URL: `https://pl.wikisource.org/wiki/Księga_przysłów,_przypowieści_i_wyrażeń_przysłowiowych_polskich`. Host Polish Wikisource.
- Source edition, from the page's "Dane tekstu" box: "Wydawca: Wydanie z zapomogi Kasy pomocy dla osób pracujących na polu naukowym imienia D-ra Józefa Mianowskiego; Data wyd. 1889-1894; Druk Emil Skiwski; Miejsce wyd. Warszawa; Źródło: Skany na Commons". The transcription is proofread page by page from the Commons file "Samuel - Adalberg - Księga przysłów.djvu".
- Completeness: the main page links index pages for every letter A–Z plus "Dopełnienia" and "Skorowidz", and "cała treść" pages exist for A, B and C. I did not check that every letter has been fully proofread.
- Rights notice, verbatim:
  - Text: "Tekst jest własnością publiczną (public domain). Szczegóły licencji na stronie autora: Samuel Adalberg."
  - Site footer: "Tekst udostępniany na licencji Creative Commons: uznanie autorstwa, na tych samych warunkach, z możliwością obowiązywania dodatkowych ograniczeń."
- **Calendar-day content: YES.**
  - Page `Strona:Samuel - Adalberg - Księga przysłów.djvu/215`: headword "Gromnica (Matka Boska gromniczna, 2 lutego)". Examples: "Gdy w Gromnice z dachów ciecze, zima jeszcze się przewlecze." (Liwocz. 19; Kolb. M. I. 114) and "Gromnica — zimy połowica." (Żup. 36). There are 10 or more numbered sayings, some with period sources such as "Duńczewski w kal. za r. 1743".
  - Medard: the Skorowidz page djvu/778 lists "Medard św. 3", which suggests a Medard entry exists. I did not open the entry itself; a full-text search for "Medard" found only the Skorowidz pages (774 and 778).
  - "Siedmiu Śpiących": not searched; I ran out of budget.
- Caution: the footer's CC BY-SA statement is a site-wide boilerplate. The transcription's pd claim rests on the author page, which I did not read.

### C4. Paul Sébillot, *Le folk-lore de France*, t. 1 "Le ciel et la terre", Paris 1904
- URL: `https://archive.org/details/lefolkloredefran01sbuoft`. Host Internet Archive. Contributor "Robarts - University of Toronto", date "1904-6". Volumes 02 and 03 are `lefolkloredefran02sbuoft` and `lefolkloredefran03sbuoft`, and there is a Google copy `lefolkloredefra03sbgoog`.
- Rights label: **no `licenseurl`, `rights` or `possible-copyright-status` field** among those I extracted from `https://archive.org/metadata/lefolkloredefran01sbuoft/metadata`.
- Gallica copy: not checked.
- **Calendar-day weather sayings: not found by keyword.** Vol. 1 `_djvu.txt` has 4 hits for "Chandeleur", all about Candlemas candles and objects, and none for "Médard". Saint's-day weather sayings may sit under other headings; I did not read the volume. Treat this as unverified, not as a "no".

### C5. Gloger, *Rok polski w życiu, tradycyi i pieśni* (1900)
- Not checked; I ran out of budget.

## Claims

| claim | source URL | publisher | pub_date | accessed | confidence | class |
|---|---|---|---|---|---|---|
| Gallica allows free non-commercial reuse of its public-domain reproductions if the source line "Source gallica.bnf.fr / BnF" (or "/ Bibliothèque nationale de France") is kept | https://web.archive.org/web/20250102064820/https://gallica.bnf.fr/edit/und/conditions-dutilisation-des-contenus-de-gallica | BnF (Wayback capture) | capture 2025-01-02 | 2026-12-23 | high for 2025 text; medium for currency | host terms |
| Partner-library items on Gallica carry "Source gallica.bnf.fr / [partner]" and have their own reuse conditions | same | BnF | capture 2025-01-02 | 2026-12-23 | high | host terms |
| Commercial reuse of BnF reproductions requires a licence | https://www.bnf.fr/sites/default/files/2026-10/CGV_2026.pdf | BnF | 2026-10 | 2026-12-23 | high | host terms |
| The Internet Archive terms text could not be retrieved (JavaScript only, live and Wayback) | https://archive.org/about/terms ; https://web.archive.org/web/20261022223159/https://archive.org/about/terms | Internet Archive | n/a | 2026-12-23 | high | gap |
| HathiTrust says per-item allowable uses are set in the item's Access and Use policy; users judge any further use themselves | https://web.archive.org/web/20260527060820/https://www.hathitrust.org/the-collection/terms-conditions/acceptable-use-policy/ | HathiTrust | capture 2026-05-27 | 2026-12-23 | high | host terms |
| HathiTrust "pdus" means public domain only when viewed in the US; non-US users are blocked for non-US works from 1899–1929 | https://web.archive.org/web/20251125133544/https://www.hathitrust.org/the-collection/preservation/rights-database/ | HathiTrust | capture 2025-11-25 | 2026-12-23 | high | host terms |
| The Google Books usage guidelines request non-commercial use of the files and keeping the Google watermark; they put the legality of use on the user | https://archive.org/download/lelivredesprove00denigoog/lelivredesprove00denigoog_djvu.txt | Google (via IA copy) | n/a | 2026-12-23 | high | host terms |
| Project Gutenberg makes no representation about copyright status outside the US; the PG trademark may not be used if you charge | https://www.gutenberg.org/policy/license.html | PGLAF | n/a | 2026-12-23 | high | host terms |
| The BN regulations PDFs I read cover reading-room use, not online reuse of Polona content | https://bn.org.pl/download/document/1734945572.pdf ; https://bn.org.pl/download/document/1713272166.pdf | Biblioteka Narodowa | n/a | 2026-12-23 | high | host terms |
| Le Roux de Lincy 1859 vol. 1, Série III, has saint's-day weather sayings (Saint Médard, Chandeleur, Barnabé…) | https://archive.org/download/lelivredesprove01lero/lelivredesprove01lero_djvu.txt | Internet Archive / U of Toronto | 1859 (work) | 2026-12-23 | high | content |
| The U of Toronto IA copy of Le Roux de Lincy vol. 1 has no licence or rights metadata field | https://archive.org/metadata/lelivredesprove01lero/metadata | Internet Archive | n/a | 2026-12-23 | high | item label |
| The Google/BUB IA copy of Le Roux de Lincy vol. 1 carries licenseurl = CC Public Domain Mark 1.0 | https://archive.org/metadata/bub_gb_EFhsyJFJKqsC/metadata | Internet Archive | 2014-08-22 | 2026-12-23 | high | item label |
| Quitard (PG #51631) has a Chandeleur entry but no Médard | https://www.gutenberg.org/cache/epub/51631/pg51631.txt | PGLAF | 2016-04-02 | 2026-12-23 | high | content |
| The Adalberg transcription on pl.wikisource is from the Warszawa 1889–1894 edition (Commons scans) and is labelled "własność publiczna (public domain)" | https://pl.wikisource.org/wiki/Księga_przysłów,_przypowieści_i_wyrażeń_przysłowiowych_polskich | Wikisource | oldid 4258737 | 2026-12-23 | high | item label |
| Adalberg has a "Gromnica (Matka Boska gromniczna, 2 lutego)" headword with dated weather sayings | https://pl.wikisource.org/wiki/Strona:Samuel_-_Adalberg_-_Księga_przysłów.djvu/215 | Wikisource | n/a | 2026-12-23 | high | content |
| Adalberg's subject index (Skorowidz) lists "Medard św." | https://pl.wikisource.org/wiki/Strona:Samuel_-_Adalberg_-_Księga_przysłów.djvu/778 | Wikisource | n/a | 2026-12-23 | medium (entry not opened) | content |
| Sébillot vol. 1 (1904) is on IA (U of Toronto copy) with no rights metadata field; a keyword check found no Médard or Chandeleur weather sayings | https://archive.org/metadata/lefolkloredefran01sbuoft/metadata | Internet Archive | n/a | 2026-12-23 | medium | content / item label |

## Looked for, not found
- **Internet Archive Terms of Use text.** The live page `https://archive.org/about/terms` and the Wayback copy `https://web.archive.org/web/20261022223159/https://archive.org/about/terms` are both JavaScript only. help.archive.org was not tried.
- **Gallica terms, live 2026 text.** Live gives 403; Wayback 20261222135924 gives 403. Only the 2025-01-02 capture was readable.
- **BnF reuse page** `https://www.bnf.fr/fr/reutilisation-et-reproduction-des-documents` returned 404. This was my guessed URL.
- **Europeana PD usage guidelines.** Live gives 403; Wayback 2026 gives 404; no PDF found.
- **Polona regulamin or licence statement.** `https://web.archive.org/web/2026/https://polona.pl/regulamin` gives 404; `https://web.archive.org/web/2025/https://polona.pl/regulamin/` gives 404. The other BN PDFs (1794812340, 1794551137, 1718364484) were not read.
- **HathiTrust per-item Access and Use / rights-statements page.** `https://web.archive.org/web/2026/https://www.hathitrust.org/the-collection/terms-conditions/rights-statements/` gives 404.
- **Le Roux de Lincy vol. 1 rights fields:** the U of Toronto copy has none.
- **Medard entry text in Adalberg:** only the index reference was found.
- **Siedmiu Śpiących in Adalberg:** not searched.
- **Sébillot on Gallica and its rights label:** not checked.
- **Gloger 1900:** not checked.
