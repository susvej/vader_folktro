---
topic: 'Swedish and English lore editions and scans: digitisation and rights'
type: domain
decision: Which editions/scans 3.1 and 3.2 may quote original period wording from, and with what credit
preset: standard
created: 2026-12-23T22:46
---

- (decision) Plan approved 2026-12-23: domain/select, breadth-first, 3 researchers (Swedish, English, host terms), standard preset, normal validation, output research/lore-sources/ per user
- (event) Swedish r1: Litteraturbanken lb2514088 (Bondepraktikan 1662 facsimile, API license pd), Runeberg bondprac (1901 facsimile copy), Runeberg hhhomvader (Google/UMich scan, OCR Bert H. 2014), IA antiqvarisktidsk07kung (Getty, NOT_IN_COPYRIGHT), IA sveafolkkalender58stoc, sv.wikipedia Hildebrandsson, Bokbörsen Nyberg
- (event) Swedish r1: host terms pages for Litteraturbanken/IA/Runeberg not fetched verbatim; quotes via summarising fetch tool - need verbatim recheck
- (source) English r1: IA metadata API and HathiTrust catalog API for Inwards (1869/1893/1898/1950), Dunwoody, Garriott, Swainson, Humphreys; Wellcome catalogue API; Gutenberg 74916; Cambridge Core; Crossref (Malberg)
- (source) Hosts r1: Litteraturbanken rättigheter (verbatim), help.archive.org rights, PG permission, BHL copyright-and-reuse, Runeberg admin
- (source) Lead r2 (curl, verbatim): HT Access & Use Policy (Wayback 2024-12-31), HT rights database (Wayback 2025-11-25), HT AUP (Wayback 2026-05-27), Google front matter (IA swaigoog), IA terms (Wayback 2024-01-01), Runeberg copyright + item pages, LB API, PG 74916 + permission, Wellcome API, lagen.nu 1960:729 §43-44, IA antiq7 djvu
- (assumption) The site is published from Sweden, so Swedish copyright term (URL 43-44 §) is the test for text rights; US status recorded but secondary
- (assumption) LB license code 'pd' on the image-only 1662 facsimile = LB rights category 2 (PDM, credit 'Kungl. biblioteket – Litteraturbanken.se'); inferred, not defined by LB
- (assumption) HathiTrust API rightsCode pd = policy heading 'Public Domain' (via rights database page), since item 'Rights:' lines returned 403
- (claim) ref=[1] status=verified class=rights-scan pub=2026-12 — Wellcome digitisation of Inwards Weather Lore 3rd ed. 1898 carries Public Domain Mark (Wellcome API + IA rights field)
- (claim) ref=[2] status=verified class=rights-item pub=2026-12 — HathiTrust codes Inwards 1893 and 1898 pd (full view)
- (claim) ref=[3] status=verified class=fact pub=2026-12 — Inwards 1840-1937 (IA authority heading + Cambridge Core)
- (claim) ref=[4] status=verified class=rights-item pub=2026-12 — Dunwoody 1883: HathiTrust pd; Gutenberg 74916 'Public domain in the USA.'
- (claim) ref=[5] status=unverified class=fact pub=2024-12 — Dunwoody 1842-1933 (Gutenberg author heading only)
- (claim) ref=[6] status=verified class=rights-item pub=2026-12 — Garriott 1903, Swainson 1873, Humphreys 1923 all HathiTrust pd; Humphreys 1934 ic
- (claim) ref=[7] status=unverified class=fact pub=2026-12 — Swainson author identity/death year unresolved (C. A. Swainson 1820-1887 per one IA record)
- (claim) ref=[8] status=verified class=host-terms pub=2024-12 — HathiTrust: no restrictions on text transcribed from images; Public Domain = free to copy in part or whole
- (claim) ref=[9] status=verified class=host-terms pub=2026-12 — Litteraturbanken: research-library images PDM, credit 'Kungl. biblioteket – Litteraturbanken.se'; e-texts CC BY 4.0
- (claim) ref=[10] status=unverified class=rights-scan pub=2023-10 — LB 1662 Bondepraktikan facsimile license pd, image-only KB copy
- (claim) ref=[11] status=verified class=host-terms pub=2015-06 — Runeberg: no rights claim; in-copyright editions carry a © warning; hhhomvader and bondprac carry none
- (claim) ref=[12] status=verified class=fact pub=2026-12 — Hildebrandsson died 1925 (sv.wikipedia; single source)
- (claim) ref=[13] status=verified class=locate pub=2008-04 — Hildebrandsson collection ATS 7:2 pp. 1-106 complete in IA antiqvarisktidsk07kung (Getty, NOT_IN_COPYRIGHT)
- (claim) ref=[14] status=verified class=law pub=2026-12 — URL 43 § life+70; 44 § anonymous: publication+70
- (claim) ref=[15] status=unverified class=locate pub=2026-12 — Nyberg, Vädermärken att lita på, LT 1980, ISBN 91-36-01543-1 (search synthesis)
- (claim) ref=[5] status=verified class=fact pub=2026-12 — Dunwoody 1842-1933: Gutenberg author heading + HathiTrust MARC (catalog API oclc 3143518)
- (claim) ref=[12] status=verified class=fact pub=2026-12 — Hildebrandsson 1838-1925: sv.wikipedia + Project Runeberg author page runeberg.org/authors/hildehug.html
- (event) Semantic citation check: 6 mismatches (first-edition overclaim, death-year range, Hildebrandsson citations, Inwards edition count/record, HT AUP source, LB CC0 vs PDM) - all fixed in text; no verdict changed; Swainson made explicit as conditional in exec summary
- (event) Run complete 2026-12-23; doc_standards bmad-review (structure,prose) not run - offered to owner
- (decision) Owner 2026-12-24 (from spike 1.3, project-wide): non-commercial project; in-copyright/unproven works may be quoted in short excerpts with citation. Sheet re-issued: S5 Svensson/Rehnberg -> yes short quotes (print); S8 reason; E5 reason; E7 Inwards 1950 -> yes short quotes; E8/D4 -> no (better copy); W1/W2 Swainson unconditional; H2 Humphreys 1934 -> yes short quotes; M1/S10 note
- (source) Correction: Swedish r1 source batch (LB, Runeberg, IA antiq7, Svea, Wikipedia, Bokbörsen) was logged as an event on 2026-12-23 because of a multi-type log call; it is a source batch
- (source) H-IA aligned with 1.3: added the 'scholarship and research purposes only' sentence from the same Wayback 2024-01-01 snapshot
- (decision) Owner 2026-12-24 (later): quote freely - small non-commercial project for owner's mother; 'no' only for no content/unreachable; any copy citable. Sheet re-issued: alternative copies, reprints, E7, H2, M1, S10, S5 -> yes; S8 yes (unchecked); S3, S9 stay no (no lore)
- (claim) ref=[28] status=verified class=content pub=1892 — KB Digitalt dark-27575661: 1892 expanded Bondepraktikan with märkesdag rules and weather signs, PDM
- (claim) ref=[29] status=verified class=locate pub=2026-12 — LIBRIS: ~50 Swedish Bondepraktikan editions 1662-1915; 1733-1882 print only
- (claim) ref=[30] status=unverified class=fact pub=2026-12 — Swainson author likely the folklorist Charles Swainson (separate LC authority), not C. A. Swainson 1820-1887
- (decision) Owner 2026-12-24: all verdicts confirmed (Confirmed-by column filled) and summary signed off
- (decision) Owner 2026-12-24: can't check LIBRIS or get printed copies; S10 Nyberg -> no (unreachable, details unverified), S5 modern editions -> no (unreachable; S4b covers)
