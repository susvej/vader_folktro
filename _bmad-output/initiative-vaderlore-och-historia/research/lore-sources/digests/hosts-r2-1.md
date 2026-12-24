# Digest hosts-r2-1: verbatim rights texts, round 2 (lead, curl)

Lead's own round 2, 2026-12-23. Every quote below was taken from raw HTML or JSON fetched with curl, with the tags stripped by script, so no summarising model sat between the page and the quote. OCR spelling errors in Google's notice are reproduced as they appear. Wayback snapshots are used only where the live page blocked automated access or needed JavaScript, and each snapshot is dated.

## 1. HathiTrust: Access and Use Policy (closes r1 gap 5)
- URL: https://www.hathitrust.org/the-collection/search-access/access-use-policy/ via Wayback snapshot 2024-12-31 (https://web.archive.org/web/20241231212227/https://www.hathitrust.org/the-collection/search-access/access-use-policy/). The live site returned 403 to every fetch.
- "Public Domain: We have determined this work to be in the public domain, meaning that it is not subject to copyright. Users are free to copy, use, and redistribute the work in part or in whole. It is possible that current copyright holders, heirs or the estate of the authors of individual portions of the work, such as illustrations or photographs, assert copyrights over these portions. Depending on the nature of subsequent use that is made, additional rights may need to be obtained independently of anything we can address."
- "Public Domain in the United States: We have determined this work to be in the public domain in the United States of America. It may not be in the public domain in other countries. […] Particularly outside of the United States, persons receiving copies should make appropriate efforts to determine the copyright status of the work in their country and use the work accordingly."
- "Public Domain or Public Domain in the United States, Google-digitized: In addition to the terms for works that are in the Public Domain or in the Public Domain in the United States above, the following statement applies: The digital images and OCR of this work were produced by Google, Inc. (indicated by a watermark on each page in the PageTurner). Google requests that the images and OCR not be re-hosted, redistributed or used commercially. The images are provided for educational, scholarly, non-commercial purposes."
- "Note: There are no restrictions on use of text transcribed from the images, or paraphrased or translated using the images."
- Attribution: "Where uses of public domain volumes are permitted according to the terms below, or appropriate permissions have been secured from rights holders, we request that HathiTrust be attributed as the source of the digital images with the addition of 'courtesy of HathiTrust' to the citation, and that links to the digital images be included where possible."
- Rights codes, from the Rights Database page (Wayback 2025-11-25, https://web.archive.org/web/20251125133544/https://www.hathitrust.org/the-collection/preservation/rights-database/): `pd` = "public domain"; `pdus` = "public domain only when viewed in the US".
- Acceptable Use Policy (Wayback 2026-05-27, https://web.archive.org/web/20260527060820/https://www.hathitrust.org/the-collection/terms-conditions/acceptable-use-policy/): "You may not: Attempt by any means to automate download of material from HathiTrust or otherwise attempt to obtain material from HathiTrust in bulk (including but not limited to page images, page text, or metadata), other than specific products intended for this purpose such as the Hathifiles and Datasets." Also: "You need to make your own assessment of the copyright or other legal concerns related to uses beyond those provided by HathiTrust for particular works."

## 2. Google Books usage guidelines (closes r1 gap 6)
- Source: the front matter of a Google-digitised copy of Swainson 1873, from IA's full-text file https://archive.org/stream/ahandbookweathe00swaigoog/ahandbookweathe00swaigoog_djvu.txt, accessed 2026-12-23. Google's notice is printed the same way in every Google-digitised copy, including Inwards `weatherloreacol00inwagoog`.
- "Google is proud to partner with libraries to digitize public domain materials and make them widely accessible. Public domain books belong to the public and we are merely their custodians."
- "+ Make non-commercial use of the files We designed Google Book Search for use by individuals, and we request that you use these files for personal, non-commercial purposes."
- "+ Maintain attributionTht GoogXt "watermark" you see on each file is essential for in forming people about this project and helping them find additional materials through Google Book Search. Please do not remove it." (OCR errors as in the source.)
- "+ Keep it legal Whatever your use, remember that you are responsible for ensuring that what you are doing is legal. Do not assume that just because we believe a book is in the public domain for users in the United States, that the work is also in the public domain for users in other countries."
- What the quotes cover: the requests are about Google's *files* (images and OCR). Our use is short quotations we transcribe ourselves, which HathiTrust's Note (section 1) says carries no restriction.

## 3. Internet Archive Terms of Use (closes r1 gap 3)
- URL: https://archive.org/about/terms.php via Wayback snapshot 2024-01-01 (https://web.archive.org/web/20240101002842/https://archive.org/about/terms.php). The live page needs JavaScript. This is the last capture that has text; IA links "Terms of Service (last updated 12/31/2014)" from item pages.
- "Some of the content available through the Archive may be governed by local, national, and/or international laws and regulations, and your use of such content is solely at your own risk. You agree to abide by all applicable laws and regulations, including intellectual property laws, in connection with your use of the Archive. In particular, you certify that your use of any part of the Archive's Collections will be limited to noninfringing or fair use under copyright law."
- "If a Creative Commons or other license has been declared for particular material on the Archive, to the extent you trust the declaration and declarer (which is rarely the Internet Archive), you may use the content according to the terms and conditions of the applicable license."

## 4. Project Runeberg (r1 had paraphrase; now verbatim)
- URL: https://runeberg.org/admin/copyright.html, live, accessed 2026-12-23 (page dated "Fri Jun 12 04:34:11 2015")
- "This text tries to explain the concepts of copyright, but this description is not complete, and the editors of Project Runeberg cannot guarantee that it is correct in all parts. Copyright laws may be different in your country, and may change over time."
- "Only creative contributions to a work can merit copyright. Proofreaders do not get copyright to a novel, even if they have made changes to the text, but translators do."
- "Project Runeberg publishes electronic editions of Nordic literature. In most cases, this means literature by Nordic authors who died more than 70 years ago."
- "When one of Project Runeberg's editions is covered by copyright, a text of warning appears at the top of each page together with the copyright symbol, the letter C in a ring."
- Item page https://runeberg.org/hhhomvader/ (live): "Boken, som tillhör University of Michigan Library, har scannats av Google Books. Den anpassades och OCR-tolkades för Projekt Runeberg i mars 2014 av Bert H." (Gloss: the book belongs to the University of Michigan Library and was scanned by Google Books; Bert H. adapted and OCR'd it for Projekt Runeberg in March 2014.) Also: "This volume was scanned by Google Book Search, from where the scanned images were copied to Project Runeberg." The page shows no © warning.
- Item page https://runeberg.org/bondprac/ (live): no © warning in the fetched HTML.

## 5. Litteraturbanken item record for the 1662 Bondepraktikan (verbatim JSON)
- URL: https://litteraturbanken.se/api/get_work_info?authorid=ArosiandrinusAJ&titlepath=BondePractica, accessed 2026-12-23
- Fields: `"license": "pd"`, `"doc_type": "faksimil"`, `"searchable": false`, `"proofread": false`, `"provenance": [{"signum": "F 1700/3529 Ex A.", "library": "KB"}]`, `"imprintyear": "1662"`, `"urn": "urn:nbn:se:lb-lb2514088-faksimil"`, `"librisid": "2514088"`, `"epub_license": ""`.
- Reading: this is an image-only facsimile of a KB copy. Under LB's rights page that is category 2 ("'Fria' författare som Litteraturbanken tillgängliggör som bilder, gjorda med hjälp av forskningsbibliotekens samlingar […] Kungl. biblioteket – Litteraturbanken.se"; gloss: out-of-copyright authors whose works LB makes available as images, made from research-library collections; credit "Kungl. biblioteket – Litteraturbanken.se"). That `"pd"` *means* category 2 is the lead's inference from the matching facts, not a definition published by LB. Confidence: medium.

## 6. Project Gutenberg #74916 and permissions (verbatim)
- https://www.gutenberg.org/ebooks/74916 (live): "Credits: Richard Tonsing and the Online Distributed Proofreading Team at www.pgdp.net (This book was produced from images made available by the HathiTrust Digital Library.)" "Release Date: Dec 16, 2024" "Copyright: Public domain in the USA."
- https://www.gutenberg.org/policy/permission.html (live):
  - "No permission is needed to use quotes from Project Gutenberg items (in the US, this would be "fair use"). This applies for all use, including commercial use. In other words, no royalties are due for quotes even if they are used for commercial products."
  - "It is always OK to cite Project Gutenberg as the publication source (see below for how to cite), and it is also OK to not cite Project Gutenberg: your choice."
  - "PG is entirely based in the US, and we follow the United States laws for copyright. Not all items that are public domain in the US are public domain in other countries, and vice versa."
  - "Project Gutenberg claims no copyright for markup, formatting, spelling modernization, etc., and neither can you (at least in the United States)."

## 7. Wellcome Collection catalogue API, Inwards 1898 (verbatim JSON)
- https://api.wellcomecollection.org/catalogue/v2/works/gsn9jhvj?include=items, accessed 2026-12-23: `"edition":"Third edition /"`; digital location `"url":"https://iiif.wellcomecollection.org/presentation/v2/b24870638","license":{"id":"pdm","type":"License","label":"Public Domain Mark","url":"https://creativecommons.org/share-your-work/public-domain/pdm/"}`; access `"View online"` / `"Open"`.
- Wellcome's credit-line page: still not retrieved (404s).

## 8. Swedish copyright term: Upphovsrättslagen (1960:729), via lagen.nu
- https://lagen.nu/1960:729, accessed 2026-12-23
- 43 §: "Upphovsrätt till ett verk gäller till utgången av sjuttionde året efter det år då upphovsmannen avled eller, i fråga om verk som avses i 6 §, efter den sist avlidne upphovsmannens dödsår." (Gloss: copyright lasts until the end of the seventieth year after the author's death.)
- 44 §: "För verk som har offentliggjorts utan att upphovsmannen har blivit angiven med sitt namn eller med sin allmänt kända pseudonym eller signatur gäller upphovsrätten intill utgången av sjuttionde året efter det år då verket offentliggjordes." (Gloss: for works published without the author's name, copyright lasts until the end of the seventieth year after publication.)
- Lagen.nu is a private mirror of SFS. The official text is at riksdagen.se and was not fetched. Confidence: high that the text matches, medium as a citation.

## 9. Hildebrandsson 1883 collection: located inside the IA scan
- https://archive.org/stream/antiqvarisktidsk07kung/antiqvarisktidsk07kung_djvu.txt: the contents page lists "Nr 2. H. Hildebrand Hildebrandsson, Samling af bemärkelsedagar, tecken, märken, ordspråk och skrock rörande väderleken 1 — 106." The article's title page and running heads "ATS 7: 2 … SAMLING AF BEMÄRKELSEDAGAR, ETC." run through page 103 at least. So the whole article is in this scan. The OCR is poor (for example "Samliue-", "ocli"), so quotes must be transcribed from the page images.

## 10. Svea Folk-Kalender 1858
- The IA OCR text contains none of the words "väder…", "wäder…", "bondepraktik", "märkesdag" or "bemärkelsedag". Content relevance remains **unverified**: the OCR may be poor, or the volume may hold no lore.

## Claims
| claim | source URL | publisher | pub_date | accessed | confidence | class |
|---|---|---|---|---|---|---|
| HathiTrust "Public Domain": "Users are free to copy, use, and redistribute the work in part or in whole." | HT Access & Use Policy (Wayback 2024-12-31) | HathiTrust | snapshot 2024-12 | 2026-12-23 | high | host-terms |
| HathiTrust: "There are no restrictions on use of text transcribed from the images" (applies to Google-digitised too) | same | HathiTrust | 2024-12 | 2026-12-23 | high | host-terms |
| HathiTrust requests "courtesy of HathiTrust" for digital images | same | HathiTrust | 2024-12 | 2026-12-23 | high | host-terms |
| Google requests non-commercial use of its files and keeping the watermark | Google front matter in IA ahandbookweathe00swaigoog | Google | n/a | 2026-12-23 | high | host-terms |
| IA: use is at the user's own risk; declared licences are used "to the extent you trust the declaration and declarer" | IA terms (Wayback 2024-01-01) | Internet Archive | 2014 terms | 2026-12-23 | high | host-terms |
| Runeberg: proofreaders get no copyright; in-copyright editions show a © warning | runeberg.org/admin/copyright.html | Project Runeberg | 2015-06 | 2026-12-23 | high | host-terms |
| PG: quotes need no permission, including for commercial use; citing PG is optional | gutenberg.org/policy/permission.html | Project Gutenberg | n/a | 2026-12-23 | high | host-terms |
| Wellcome Inwards 1898 3rd ed. digital item: licence Public Domain Mark | api.wellcomecollection.org works/gsn9jhvj | Wellcome Collection | n/a | 2026-12-23 | high | rights-scan |
| LB 1662 Bondepraktikan: image-only KB copy, license "pd" (read as category 2 PDM, credit "Kungl. biblioteket – Litteraturbanken.se") | LB API get_work_info | Litteraturbanken | 2023-10 | 2026-12-23 | medium | rights-scan |
| URL 43 §: life + 70; 44 §: anonymous works, publication + 70 | lagen.nu/1960:729 | lagen.nu (SFS mirror) | current | 2026-12-23 | high | law |
| Hildebrandsson 1883 collection is ATS 7:2 pp. 1–106, complete in IA antiqvarisktidsk07kung | IA djvu text | Internet Archive | 2008 | 2026-12-23 | high | locate |

## 11. Death-year cross-checks (load-bearing)
- https://runeberg.org/authors/hildehug.html (live, curl): "Hildebrandsson, Hugo (1838–1925)". This agrees with sv.wikipedia (swedish-r1-1 B4).
- https://catalog.hathitrust.org/api/volumes/full/oclc/3143518.json (MARC): "Dunwoody, Henry Harrison Chase, 1842-1933." This agrees with the Gutenberg author heading.

## Still open
- KB terms of use and Alvin (the Anubis anti-bot check blocks both; no Wayback capture). Wellcome's credit page. BHL holdings for these titles. The human-readable "Rights:" line on HathiTrust item pages (403); rightsCode `pd` is mapped through the rights-database page instead.
