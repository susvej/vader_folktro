# Digest english-r1-1: digitised editions and scans of English weather-lore books, with item-level rights

Researcher: subagent, run of 2026-12-23. All facts below were retrieved on **2026-12-23** unless stated otherwise. Local project files were not read.

**How the data was collected.** Internet Archive (IA) item metadata came from `https://archive.org/metadata/<id>/metadata` and IA advancedsearch. The fields quoted are `possible-copyright-status`, `rights`, `contributor`, `sponsor`, `publisher`, `date` and `access-restricted-item`. HathiTrust (HT) data came from the catalog Bibliographic API (`https://catalog.hathitrust.org/api/volumes/brief|full/...json`), which returns `rightsCode` and `usRightsString` for each item.

**Access limits.** The HathiTrust page viewer (`babel.hathitrust.org`) and the HT rights-database page returned **HTTP 403**, and HT catalog search returned a Cloudflare "Just a moment..." page. So the human-readable "Rights:" line on HT item pages could **not** be read. Only the API codes are given (`pd` and `ic`, with `usRightsString` "Full view" or "Limited (search-only)"). Gutendex, the Biodiversity Heritage Library (BHL) search and the IA terms page (`archive.org/about/terms`, which rendered only a title) were also blocked or empty. Google Books was not queried directly.

**What the IA rights fields mean.** IA's `possible-copyright-status` (for example `NOT_IN_COPYRIGHT`) is a field set by the contributing library or IA. It is not a licence, and the scan itself carries no stated licence unless a `rights` or `licenseurl` field is present. Only the Wellcome scan has one.

---

## 1. Richard Inwards, *Weather Lore*

### 1a. 1869 first edition (London: W. Tweedie)
- source: Inwards, *Weather lore: a collection of proverbs, sayings, and rules concerning the weather*
- edition: first
- year: 1869
- scan URL: https://archive.org/details/weatherlorecolle00inwauoft
- host: Internet Archive
- contributor: "Gerstein - University of Toronto" (uploader pierre@archive.org)
- item-level rights statement: possible-copyright-status: "NOT_IN_COPYRIGHT". No `rights` or `licenseurl` field.
- notes: IA notes: "No table of contents." No HathiTrust record was checked for 1869, because no OCLC number was available. No Gutenberg edition was found.

### 1b. 1893 edition (London: E. Stock)
- scan URL (IA): https://archive.org/details/cu31924002969099
- host: Internet Archive
- contributor: "Cornell University Library"; sponsor "MSN"
- item-level rights statement: **none shown** (no possible-copyright-status, rights or licence field)
- notes: OCLC 1137037. Cambridge Core calls this edition "the 1893 second edition, which includes new entries from the United States" (see 1f). The brief named it the 3rd edition, but HT gives "3d. ed., rev. and augm." for the **1898** record (1c). The 1893 edition is therefore the 2nd.
- scan URL (HT): https://catalog.hathitrust.org/Record/100760958. Items: Cornell `coo1.ark:/13960/t3pv72416` with rightsCode "pd" and usRightsString "Full view"; Michigan State `msu.31293100502446` with rightsCode "pd" and usRightsString "Full view".

### 1c. 1898 "3d. ed., rev. and augm." (London: E. Stock), several scans
HT record https://catalog.hathitrust.org/Record/001486300 (OCLC 3405623, LCCN 01003715). Its 260 field reads "London, E. Stock, 1898." and its 250 field reads "3d. ed., rev. and augm.". Its items:
- UC `uc2.ark:/13960/t16m3j51m`, rightsCode "pd", "Full view"
- Harvard `hvd.32044011721776`, rightsCode "pd", "Full view"
- Cornell `coo1.ark:/13960/t02z1sc2v`, rightsCode "pd", "Full view"

IA scans of the same edition:
- **Wellcome**: https://archive.org/details/b24870638. contributor and sponsor "Wellcome Library". IA `rights`: "This work is available under the Creative Commons, Public Domain Mark" (links to http://creativecommons.org/publicdomain/mark/1.0/). The **Wellcome Collection catalogue API** for work gsn9jhvj (https://wellcomecollection.org/works/gsn9jhvj), on its IIIF item location https://iiif.wellcomecollection.org/presentation/v2/b24870638, gives `license`: id "pdm", label "**Public Domain Mark**", url "https://creativecommons.org/share-your-work/public-domain/pdm/". The access condition is "View online", "Open". The production statement is "London : E. Stock, 1898." This is the only scan in this digest with an explicit licence or mark on the scan.
- **Harvard, Google-digitised**: https://archive.org/details/weatherloreacol00inwagoog. possible-copyright-status "NOT_IN_COPYRIGHT". description: "Book digitized by Google from the library of Harvard University and uploaded to the Internet Archive by user tpb."
- **UC Libraries**: https://archive.org/details/weatherlorecolle00inwa. possible-copyright-status "NOT_IN_COPYRIGHT".
- **Cornell**: https://archive.org/details/cu31924011803958. Rights: **none shown**.
- **US issue (New York: Francis P. Harper, 1898)**: https://archive.org/details/weatherlore00inwa. contributor "Smithsonian Libraries and Archives". possible-copyright-status: "**Public domain. The Library considers that this work is no longer under copyright protection**". OCLC 1548540. The HT API returned no record for this OCLC.

### 1d. 1950 4th edition (London: Rider), revised by E. L. Hawke
- scan URL: https://archive.org/details/weatherlore0000rich
- host: Internet Archive (contributor "Internet Archive"; publisher "rider and company")
- item-level rights: none shown. `access-restricted-item`: "true", which means a controlled-lending scan, not open.
- notes: The TAMU catalogue lists it as the 4th ed., Rider, 1950, 251 p. (https://libcat.library.tamu.edu/Record/in00000651234/Description, via search snippet only). Hawke is named as reviser or editor by a search snippet of https://mattikuusiproverbtypology.fi/m6books/m6books-inw-138 and by the Spectator of 21 April 1950 (https://archive.spectator.co.uk/article/21st-april-1950/26/old-saws-and-modern-instances). Hawke's birth and death dates were **not found**. No retrieved source showed Royal Meteorological Society involvement in this edition.

### 1e. Gutenberg
- The Gutenberg site search for "inwards" and "weather lore" found **no Inwards *Weather Lore***. The weather titles it did list were #46338 "A Medley of Weather Lore" and #17269 Dack, "Weather and Folk Lore of Peterborough and District".

### 1f. Cambridge University Press reissue (Cambridge Library Collection – Earth Science)
- URL: https://www.cambridge.org/core/product/identifier/9781139923552/type/book
- DOI: https://doi.org/10.1017/CBO9781139923552
- ISBNs: 9781139923552 (online), 9781108077620 (print)
- dates: print 11 December 2014, online 05 June 2015 (the brief said 2013, but the page gives these dates)
- edition reissued: the 1893 second edition
- rights: page copyright line "Cambridge University Press 2026". Not open access; sold as a digital edition at US$34.00 and as a paperback.
- notes: a modern facsimile reissue sold under CUP's copyright line. Not a source to quote from.

### 1g. Inwards' dates
IA authority headings on b24870638, weatherlore00inwa and cu31924002969099 read "Inwards, Richard, 1840-1937". Cambridge Core (in a search summary) also says "Richard Inwards (1840–1937)". So the death year 1937 is recorded from two retrieved sources.

---

## 2. H. H. C. Dunwoody, *Weather Proverbs*, Signal Service Notes no. IX (1883)

### 2a. HathiTrust
- URL: https://catalog.hathitrust.org/Record/006808478 (OCLC 3143518)
- record data: 260 "Washington : Govt. Print. Off., 1883."; 490 "Signal service notes, no. 9"
- item: Indiana University `inu.30000000224935`, rightsCode "pd", "Full view"

### 2b. Project Gutenberg #74916
- URL: https://www.gutenberg.org/ebooks/74916
- **Copyright field: "Public domain in the USA."**
- Credits: "Richard Tonsing and the Online Distributed Proofreading Team at www.pgdp.net (This book was produced from images made available by the HathiTrust Digital Library.)"
- other fields: Release Date "Dec 16, 2024"; Series Title "United States. Signal Office. Signal service notes, no. 9"; author "Dunwoody, H. H. C. (Henry Harrison Chase), 1842-1933"
- PG licence page (https://www.gutenberg.org/policy/license.html) excerpt retrieved: "...copyright law (does not contain a notice indicating that it is posted with permission of the copyright holder), the work can be copied and distributed to anyone in the United States without paying any fees or charges." The start of this sentence was not captured.
- notes: the PG transcription carries the Project Gutenberg licence and trademark terms. Quoting the original period wording, rather than the PG file as a product, avoids depending on them.

### 2c. Internet Archive
- https://archive.org/details/dunwoody-1883-weather-prov: a user upload by rmath13@gmail.com. No contributor library. **Rights: none shown.** The description says the PDF includes the unfolded map.
- https://archive.org/details/weatherproverbs0000dunw: a 1983 reprint (Kearney, Nebr.: Ft. Kearny Distributors), cover title "Weather proverbs of 1883". `access-restricted-item` "true". A modern reprint, so do not use it.

### 2d. Status as a US federal government work
- No retrieved source explicitly says "US government work" or cites 17 U.S.C. §105 for Dunwoody. The publication facts (Signal Office series, Govt. Print. Off.) are evidenced. The legal conclusion is **not** evidenced in this run.

---

## 3. Edward B. Garriott, *Weather Folk-Lore and Local Weather Signs*, Weather Bureau Bulletin 33 (1903)

- HT: https://catalog.hathitrust.org/Record/000371726 (OCLC 1451892). Record data: 260 "Washington, Govt. Print. off., 1903."; 490 "United States. Dept. of agriculture. Weather bureau. Bulletin no. 33". Items, all rightsCode "pd" and "Full view": Cornell `coo1.ark:/13960/t3vt26c6q`, Michigan `mdp.39015005680783`, Virginia `uva.x030228865`.
- IA, UC Libraries: https://archive.org/details/weatherfolklorel00garrrich. possible-copyright-status "**NOT_IN_COPYRIGHT**"; copyright-region "US"; collections include "USGovernmentDocuments" and "government-documents". The description says: "At head of title: W. B., no. 294. U. S. Department of Agriculture. Weather Bureau".
- IA, Cornell: https://archive.org/details/cu31924011801754. Rights: **none shown**.
- IA, 1971 reprint (Detroit: Grand River Books): `weatherfolklorel0000garr`. A modern reprint, so do not use it.
- Gutenberg: the site search for "garriott" returned "No records found."
- Author heading: "Garriott, E. B. (Edward Bennett), 1853-1910".

---

## 4. C. Swainson, *A Handbook of Weather Folk-Lore* (Edinburgh & London: W. Blackwood and Sons, 1873)

- HT: https://catalog.hathitrust.org/Record/001495217 (OCLC 6032080, LCCN 04013073). Record data: 260 "Edinburgh, London, W. Blackwood and sons, 1873." Items, all rightsCode "pd" and "Full view": Indiana `inu.30000042067920`, UC `uc2.ark:/13960/t4wh2g954`, Harvard `hvd.hw36od` and `hvd.hxcr4j`, UC `uc1.b4534689`, NYPL `nyp.33433068199664`.
- IA, Toronto: https://archive.org/details/handbookofweathe00swaiuoft. contributor "Kelly - University of Toronto"; date "c1873"; possible-copyright-status "NOT_IN_COPYRIGHT".
- IA, UC: https://archive.org/details/handbookofweathe00swairich. "NOT_IN_COPYRIGHT".
- IA, Google-digitised: https://archive.org/details/ahandbookweathe01swaigoog (University of California) and https://archive.org/details/ahandbookweathe00swaigoog (New York Public Library). Both "NOT_IN_COPYRIGHT".
- IA, 1974 reprint (Detroit: Gale Research): `handbookofweathe0000swai`. A modern reprint, so do not use it.
- IA, `india.history.resource.84795`: an 1873 Blackwood copy. Its metadata was not fetched.
- Gutenberg: the search for "swainson" listed only other Swainsons, so **not found**.
- Google Books: not queried directly, but the two `goog` IA items show Google digitised copies from UC and NYPL.
- **Author identity conflict.** The Toronto IA record names the creator as "Swainson, C. A. (Charles Anthony), 1820-1887". The UC and NYPL records give only "Swainson, Charles". A retrieved source could therefore support death year 1887 only if the Charles Anthony attribution is right, and this run did not verify it. Treat the death year as **unverified**.

---

## 5. W. J. Humphreys, *Weather Proverbs and Paradoxes*

### 5a. 1923 first edition (Baltimore: Williams & Wilkins)
- HT: https://catalog.hathitrust.org/Record/002000211 (OCLC 1901492). Record data: 260 "Baltimore, Williams & Wilkins company, 1923". Items, all rightsCode "**pd**" and "**Full view**": UC `uc1.31822012236618`, Michigan `mdp.39015008407671`, Michigan `mdp.39015064378790`, UC `uc1.$b293435`.
- The Online Books Page (https://onlinebooks.library.upenn.edu/webbin/who/Humphreys%2c%20W%2e%20J%2e%20%28William%20Jackson%29%2c%201862%2d1949) lists "Weather proverbs and paradoxes (Williams & Wilkins company, 1923) (page images at HathiTrust)".
- IA and Gutenberg: no 1923 copy was found (IA advancedsearch returned only 1934 items).
- Renewal status: no renewal record was searched or retrieved. HT's "pd" code is the only rights evidence. The human-readable reason for it (for example whether it rests on publication before 1929 or on non-renewal) could not be read, because the HT page returned 403.

### 5b. 1934 "Second edition"
- IA: https://archive.org/details/weatherproverbsp0000wjhu and https://archive.org/details/isbn_9780548123164. Both have `access-restricted-item` "true", so they are **loan-only (confirmed)**. Description: "\"Second edition.\"", "xii, 126 pages 20 cm".
- HT: https://catalog.hathitrust.org/Record/006109567 (OCLC 3216139). Items from the University of Illinois at Urbana-Champaign: `uiug.30112073925742` and `uiug.30112073925734`, both rightsCode "**ic**" with "Limited (search-only)".
- Author heading: "Humphreys, W. J. (William Jackson), 1862-1949".

---

## 6. Biodiversity Heritage Library
- BHL search pages returned a Cloudflare challenge. **It is not known whether BHL holds any of these titles.** Not settled in this run.

## 7. Locate only: Horst Malberg, *Bauernregeln* (Springer Berlin Heidelberg)
Data from Springer Link search and Crossref:
- 1989 edition: DOI 10.1007/978-3-642-97138-9; print ISBN 9783540503965, e-ISBN 9783642971389
- 1993 edition: DOI 10.1007/978-3-662-05993-7; print 9783540562405, e-ISBN 9783662059937
- 1999 edition, subtitle "Aus meteorologischer Sicht": DOI 10.1007/978-3-642-98049-7; print 9783540656708, e-ISBN 9783642980497
- 2003 edition: DOI 10.1007/978-3-642-59331-4; print 9783540006732, e-ISBN 9783642593314. Springer Link also shows ISBN 978-3-540-00673-2.
- Each is reachable at `https://link.springer.com/book/<DOI>`. E-book access depends on the reader's institution. Not checked: WorldCat holdings, edition numbers (Crossref gave none).

---

## Claims

| # | claim | source URL | publisher | pub_date | accessed | confidence | class |
|---|---|---|---|---|---|---|---|
| 1 | Wellcome scan of Inwards 1898 carries the Public Domain Mark (licence "pdm") | https://wellcomecollection.org/works/gsn9jhvj (via api.wellcomecollection.org/catalogue/v2/works/gsn9jhvj) | Wellcome Collection | n/a | 2026-12-23 | high | rights-scan |
| 2 | IA item b24870638 rights field: "This work is available under the Creative Commons, Public Domain Mark" | https://archive.org/details/b24870638 | Internet Archive / Wellcome Library | n/a | 2026-12-23 | high | rights-scan |
| 3 | HT lists the 1898 "3d. ed., rev. and augm." Inwards as rightsCode pd, Full view (UC, Harvard, Cornell) | https://catalog.hathitrust.org/Record/001486300 | HathiTrust | n/a | 2026-12-23 | high | rights-item |
| 4 | HT lists Inwards 1893 as pd, Full view (Cornell, MSU) | https://catalog.hathitrust.org/Record/100760958 | HathiTrust | n/a | 2026-12-23 | high | rights-item |
| 5 | IA 1869 Inwards (Toronto) possible-copyright-status NOT_IN_COPYRIGHT | https://archive.org/details/weatherlorecolle00inwauoft | Internet Archive | n/a | 2026-12-23 | high | rights-item |
| 6 | Smithsonian's IA scan of the 1898 Harper (NY) issue: "Public domain. The Library considers that this work is no longer under copyright protection" | https://archive.org/details/weatherlore00inwa | Internet Archive / Smithsonian | n/a | 2026-12-23 | high | rights-item |
| 7 | 1950 Rider 4th ed. on IA is lending-restricted | https://archive.org/details/weatherlore0000rich | Internet Archive | n/a | 2026-12-23 | high | access |
| 8 | CUP reissue of the 1893 2nd ed.: print 2014, online 2015, not open access, "Cambridge University Press 2026" | https://www.cambridge.org/core/product/identifier/9781139923552/type/book | Cambridge University Press | 2014/2015 | 2026-12-23 | high | rights-reprint |
| 9 | Inwards lived 1840–1937 | IA authority headings; Cambridge Core | IA; CUP | n/a | 2026-12-23 | medium-high | fact |
| 10 | Gutenberg #74916 Dunwoody, Copyright: "Public domain in the USA."; produced by Richard Tonsing & PGDP from HathiTrust images | https://www.gutenberg.org/ebooks/74916 | Project Gutenberg | 2024-12-16 | 2026-12-23 | high | rights-transcription |
| 11 | HT lists Dunwoody 1883 (Govt. Print. Off., Signal service notes no. 9) as pd, Full view (Indiana) | https://catalog.hathitrust.org/Record/006808478 | HathiTrust | n/a | 2026-12-23 | high | rights-item |
| 12 | No retrieved source explicitly states Dunwoody is a US federal government work | n/a | n/a | n/a | 2026-12-23 | n/a | gap |
| 13 | HT lists Garriott 1903 (Weather Bureau Bulletin 33) as pd, Full view (Cornell, Michigan, Virginia) | https://catalog.hathitrust.org/Record/000371726 | HathiTrust | n/a | 2026-12-23 | high | rights-item |
| 14 | IA Garriott (UC) NOT_IN_COPYRIGHT, in the USGovernmentDocuments collection | https://archive.org/details/weatherfolklorel00garrrich | Internet Archive | n/a | 2026-12-23 | high | rights-item |
| 15 | HT lists Swainson 1873 as pd, Full view (6 copies) | https://catalog.hathitrust.org/Record/001495217 | HathiTrust | n/a | 2026-12-23 | high | rights-item |
| 16 | IA Swainson scans (Toronto, UC, NYPL/Google, UC/Google) all NOT_IN_COPYRIGHT | https://archive.org/details/handbookofweathe00swaiuoft (and others above) | Internet Archive | n/a | 2026-12-23 | high | rights-item |
| 17 | Swainson author identity and death year conflict between IA records (C. A. Swainson 1820–1887 vs "Charles Swainson") | IA records above | Internet Archive | n/a | 2026-12-23 | low | fact-unresolved |
| 18 | HT lists Humphreys 1923 as pd, Full view (UC ×2, Michigan ×2) | https://catalog.hathitrust.org/Record/002000211 | HathiTrust | n/a | 2026-12-23 | high | rights-item |
| 19 | Humphreys 1934 2nd ed.: HT ic / Limited (search-only); IA lending-only | https://catalog.hathitrust.org/Record/006109567 ; https://archive.org/details/weatherproverbsp0000wjhu | HathiTrust; IA | n/a | 2026-12-23 | high | rights-item |
| 20 | Malberg *Bauernregeln*: Springer editions 1989, 1993, 1999, 2003 with the DOIs and ISBNs above | https://api.crossref.org/works/10.1007/978-3-642-59331-4 (and the other DOIs) | Crossref / Springer | 1989–2003 | 2026-12-23 | high | locate |

## Leads
- HathiTrust item pages (for the human-readable "Rights:" text, e.g. "Public Domain" versus "Public Domain in the United States, Google-digitized") need a browser. Check `https://babel.hathitrust.org/cgi/pt?id=mdp.39015008407671` (Humphreys 1923) and `hvd.32044011721776` (Inwards 1898, Harvard). The Google-digitised Harvard and NYPL copies are the likeliest to carry "Google-digitized" terms.
- IA terms of use (https://archive.org/about/terms) rendered empty. Retrieve it in a browser to quote the host terms word for word.
- PG licence page: capture the full sentence that begins before "...copyright law (does not contain a notice...".
- Swainson: check an authority file (VIAF or LC) to tell Rev. Charles Swainson apart from C. A. Swainson (1820–1887).
- E. L. Hawke dates: try a Royal Meteorological Society obituary or the Quarterly Journal.
- Humphreys 1923: search the Stanford Copyright Renewal Database or the Online Books Page's renewal notes.
- BHL: retry `https://www.biodiversitylibrary.org/search?searchTerm=weather+lore` in a browser.
- Malberg: WorldCat holdings; Springer Link pages for edition numbers (Crossref gave none).

## Looked for but not found
- A Gutenberg edition of Inwards, Garriott, Swainson or Humphreys (site searches came back negative).
- A HathiTrust record for Inwards 1869 (not looked up, as no OCLC number was available) and for the Harper 1898 US issue (OCLC 1548540 returned nothing).
- IA or Gutenberg copies of Humphreys 1923.
- Any retrieved statement that Dunwoody or Garriott is a US federal government work (§105).
- E. L. Hawke's birth and death dates; Royal Meteorological Society involvement in the 1950 edition.
- BHL holdings (blocked).
- HathiTrust item-page rights text (blocked, 403).
