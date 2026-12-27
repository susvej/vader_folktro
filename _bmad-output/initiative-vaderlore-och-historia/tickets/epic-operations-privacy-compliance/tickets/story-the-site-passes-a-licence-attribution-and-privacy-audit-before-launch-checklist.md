# Launch audit checklist (story 8.2)

Run on 2026-12-27 on branch `story/8-2-launch-audit` (from `main` at `28312603`).
**Status: closed on 2026-12-27.** The owner's spot-check passed; the consent question is deferred.
Stories 4.2 and 4.4 were merged afterwards and are not covered: run the checks again before 8.3.

## Results

| Requirement | How it was checked | Result |
|---|---|---|
| NFR-LIC-01 source and licence | `tools/audit/scan.py` on the built site, 12,532 pages | Passed after fixes: 0 findings |
| FR-WEB-08 Källor complete | `scan.py`: 125 sources and 6 datasets in the graph against the Källor page | Passed after fixes: 0 missing |
| NFR-LIC-03 SMHI credit | `scan.py`: credit and processing statement of each SMHI dataset on Källor; no page uses a derived result | Passed after fixes |
| NFR-LIC-04 cleared editions | `scan.py`: 18,004 attestations, each with a source that has a licence, the copy consulted and a locator | Passed: 0 findings |
| NFR-LIC-02 nothing copied | `tools/audit/copy_check.py`: 877 of our texts against 74 source copies | 1 hit, not copying; 12 sources not read (accepted by the owner) |
| NFR-LIC-02 no photos | `scan.py`: no image, frame or embed on any page | Passed |
| NFR-PRIV-01 no tracking | `scan.py` on all pages; `tools/audit/network_check.py` on the start page, built and live, on a scheduled and a fallback day | Passed: own origin only, no cookies, no browser storage |
| NFR-PRIV-02 consent | `scan.py`: tracked files naming Kerstin | Deferred by the owner (item 1) |
| FR-EXP-02 unnamed without consent | `scan.py`: no built page names her | Passed |
| Live site is the build | `tools/audit/live_check.py`: 12,534 files of a `main` build against the live site | Identical, before and after the fixes were deployed (`abfa5782`) |

## Findings and fixes

| Finding | Count before | Fix |
|---|---|---|
| Start page showed no source or licence | 124 places | Source and licence inside every "Visa svaret"; each history item has its sources under "Källor" |
| External verdict in the reveal without its source | (only when we have no verdict of our own) | Source and licence shown; "källa:" only when there is a source |
| CC BY 2.5 SE shown as a bare address | 1,115 pages | Label "CC BY 2.5 Sverige" |
| Verdicts "Via motivet" (story 4.6) showed no licence | 5,281 places | Each block lists its sources with licences |
| Källor listed no datasets | 6 datasets | Section "Datasamlingar" with licence, publisher, credit and processing statement |

Rerun on 2026-12-27 with story 4.6 merged: 135 sources, 0 findings after the fix above. The
copy check read 2,080 of our texts against 84 source copies: the same one hit and 12 unread.
Deployed as `ad794e54`: the 12,535 live files match the build and the start page check has 0 findings.

## Judgements

- **Attestations without a licence of their own:** 1,462. They pass because the page shows their source's licence.
- **Long quotes from records with no stated licence:** 3 Isof Folke records, quoted whole (70, 104 and 62 words):
  `eskilsdagen-var-bemarkt-for-den-dagen-fe29a9`, `nar-detta-forsta-gangen-tandes-gar-9e2d56`,
  `nar-sadana-som-varit-riktigt-elaka-d01116`. Kept under the owner's rights policy
  (non-commercial site, short cited quotes are accepted).
- **Copy hit:** "the bigger the ring, the nearer the wet" (lunar halo verdict) is a proverb our
  comment quotes in quotation marks and credits to Humphreys.
- **Limit of the copy check:** it finds 8 or more identical words in a row. It does not find
  translation or close rewording. Our texts are mostly Swedish, so it says little about
  sources in other languages.
- **4.5 mark:** no scheduled day in the graph (January) and no fallback saying has it. The
  February and March approvals have none either.
- **Spot-check by the owner**, not a second person as the ticket's note asks (owner, 2026-12-27).

## Open items

1. **Consent (deferred by the owner, 2026-12-27).** No record exists. No page names her, and no one else
   will have the site's URL. The repository is public and keeps her name meanwhile. When the site is
   ready for January use, the owner asks Kerstin:

   > Hej Kerstin! Sajten Väderfolktro & väderhistoria är snart klar för din genomläsning. Får ditt
   > förnamn stå i projektets öppna filer på GitHub, och på sajten om dina rättelser och
   > synpunkter tas med? Svara gärna ja eller nej. Säger du nej tar jag bort namnet ur filerna,
   > men det finns kvar i deras ändringshistorik.

   Yes: her answer and its date go in `consent-record.md` in the epic folder (beside `tickets/`).
   No: remove her name from `README.md`, `graph/ontology/vaderlore.ttl` and the
   planning files that `scan.py` lists, including this checklist and the plan.
2. **Spot-check passed** (owner, 2026-12-27). On each page: is every saying or event text followed by a source and
   licence that fit it? The fixes are live.
   - <https://vader.vejdemo.se/>
   - <https://vader.vejdemo.se/kallor>
   - <https://vader.vejdemo.se/event/1695-1697-stora-svalten>
   - <https://vader.vejdemo.se/saying/smoke-falling-to-the-ground-indicates-8e9ff6>
   - <https://vader.vejdemo.se/saying/det-bada-ocksa-styggt-vader-nar-b5adda>
3. **Accepted by the owner, 2026-12-27:** 12 sources the copy check could not read (refused,
   unavailable or a scanned image). Only Sveriges Radio's is in Swedish.
   - webarchive.library.unt.edu (NOAA Weather Proverbs Sheet, scanned image)
   - gml.noaa.gov/grad/about/redsky
   - noaa.gov/heritage/stories/grading-groundhogs
   - doaj.org/article/be91602b94c14f1088980cece2dc00a6
   - doi.org: 10.1177/09596836231185830, 10.1007/s10745-009-9225-6,
     10.1002/1097-0088(200008)20:10<1049::AID-JOC521>3.0.CO;2-6, 10.1126/science.1093877,
     10.1175/1520-0477(1978)059<1432:GHETWS>2.0.CO;2, 10.1111/ehr.13095
   - loc.gov Everyday Mysteries (red sky)
   - sverigesradio.se/artikel/20-ar-sedan-snokanonen-lamslog-gavle
4. **Done, 2026-12-27:** after the push of `abfa5782`, `live_check.py` found 0 differences in
   12,534 files and `network_check.py --live` 0 findings.
