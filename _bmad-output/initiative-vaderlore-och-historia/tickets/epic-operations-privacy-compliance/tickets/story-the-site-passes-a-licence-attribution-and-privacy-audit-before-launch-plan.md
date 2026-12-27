---
title: 'Licence, attribution and privacy audit before launch'
type: feature
ticket: '2'
created: '2026-12-27'
status: built
baseline_revision: '28312603653ca9fbce1d138cdce1b3c1e30069c8'
route: full
route_source: auto
risk: high
review: none
review_source: pinned
lenses_ran: []
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** NFR-LIC-01, NFR-LIC-02, NFR-LIC-03, NFR-LIC-04, FR-WEB-08, NFR-PRIV-01, NFR-PRIV-02, FR-EXP-02, INV-2, INV-3, INV-5

**Problem:** The site has not been audited before Kerstin's review and the 1 January 2027 launch. Already known: the start page shows no source or licence, Källor lists no datasets, and one licence shows as a bare address.

**Approach:** A rerunnable audit script checks the built and live site, the builder fixes every finding, and a checklist beside the ticket records each case with zero open.

**Decisions (owner, 2026-12-27):**
- Missing source or licence: any place that presents a saying's or event's text shows its source and licence, on the start page inside "Visa svaret". A list line that links to a page showing them passes (`/alla`, variant and related lists).
- Consent: the owner asks Kerstin now. A yes is saved with its date beside the ticket. A no, or no answer when the audit closes, means her name is removed from README, ontology comments and planning files (git history stays).
- Spot-check: the owner checks five pages (departs from the ticket's "second person").
- Story 8.1 does not come before 8.3.
- Changed later on 2026-12-27: the consent question is put off until the site is ready for January use, since no one else will have the URL. Her name stays in the repository until then; no page names her. This replaces the removal when the audit closes.

## Boundaries & Constraints

**Always:** INV-2: every saying, attestation, data series and external verdict carries its source and licence. INV-3: no text or photo copied from SMHI or another site. INV-5: no visitor activity, guesses or profiles recorded. Checks are scripts; Claude reads only what they flag. Same commit, same bytes.

**Never:** Push to main without asking. Touch the story-7-2 or story-4-6 worktrees. Store February or March (7.7). Show the 4.5 mark in the reveal (deferred; no approved day or fallback has it). Invent a licence or a consent.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| NFR-LIC-01 | Page scan | Every built page | Zero places missing source or licence | Each hit named; exit 1 |
| INV-2 | Reveal of a tested saying | External verdict shown in "Visa svaret" | Its source and licence shown | Build test fails |
| FR-WEB-08 | Källor diff | Graph sources and datasets | All listed, with licence | Missing ones named |
| NFR-LIC-03 | SMHI dataset | Källor entry | Credit and processing statement shown | Finding |
| NFR-LIC-02 | Source unreachable or unreadable | A web source in the copy check | Listed as not checked, with reason | Open until owner accepts |
| NFR-PRIV-01 | Start page in a browser | Live and local | Requests only to own origin; no cookies or storage; nothing sent | Finding |

</frozen-after-approval>

## Code Map

- `src/vaderlore/site.py` -- `daily_saying`, `answer`, `daily_event` (start page; no source today); reuse `source_html`, `sources_list`, `licences`; `about_page` lists only `:Source`; `LICENCE_LABELS` lacks `creativecommons.org/licenses/by/2.5/se`; `users_of`
- `src/vaderlore/today.js` -- the one script; unchanged
- `graph/datasets/*.ttl`, `graph/results/calendar-day-means.ttl` -- 6 `dcat:Dataset` with `dct:title`, `dct:publisher`, `dct:license` (some two), `dcat:landingPage`, `:creditText`, `:processingNote` (verify derived ones have them)
- `tests/test_start_page.py`, `tests/test_site.py` -- extend; `before_click` must stay free of sources
- State at planning: 125 sources all licensed; no `<img>` on any page; 0 built pages name Kerstin; 1,462 attestations have no own licence but show their source's

## Tasks & Acceptance

**Execution:**
- [x] `tools/audit/scan.py` -- built-site checks: source and licence per the decision, no bare licence address, Källor vs graph sources and datasets, SMHI credit, attestations (source with licence, consulted copy, locator; list quotes over 60 words from non-open sources), tags loading resources, images, files naming Kerstin, 4.5 mark on scheduled and fallback sayings -- run first, so findings are on record before fixes
- [x] `src/vaderlore/site.py` (+ `site.css` if needed) -- source and licence in each daily reveal (saying, external verdicts, event); "Datasamlingar" on Källor; CC BY 2.5 SE label
- [x] `tests/test_start_page.py`, `tests/test_site.py` -- cover the matrix rows INV-2, FR-WEB-08, NFR-LIC-03
- [x] `tools/audit/copy_check.py` -- fetch SMHI and every web source behind a verdict or event (PDF via `uv run --with pypdf`); report runs of 8 or more shared words with our own prose (verdict comments, event texts, anecdotes, saying comments, claims), attestation quotes excluded
- [x] `tools/audit/network_check.py` -- headless installed Edge (Playwright) loads local and live start page, clicks the reveal, records requests, cookies and storage
- [x] `tools/audit/live_check.py` -- compare every live file byte for byte with a build of main
- [x] `tools/audit/spot_check.py` -- pick five pages with a fixed seed: start, Källor, an event, a tested saying, a saying quoted from a non-open source
- [x] `…/tickets/story-the-site-passes-a-licence-attribution-and-privacy-audit-before-launch-checklist.md` -- one row per ticket requirement: method, result, findings and fixes, open count; the Swedish consent question for the owner to send; the five pages
- [ ] Apply the consent decision when the owner reports Kerstin's answer

**Acceptance Criteria:**
- NFR-LIC-01: WHEN the scan runs on the branch build, the system shall report zero findings.
- NFR-LIC-04: The checklist shall state the number of attestations checked and how each flagged quote was settled.
- NFR-PRIV-02: IF no consent record exists when the audit closes, THEN no tracked file shall name Kerstin (ballad characters in `corpus/` and its copies excepted).
- FR-EXP-02: WHEN the site is built, the system shall name Kerstin on no page without a consent record.
- NFR-LIC-02: WHEN the copy check runs, the checklist shall give each hit a fix or a stated reason it is not copying.
- NFR-PRIV-01: WHEN the owner approves a push and the deploy ends, the live and network checks shall pass before the audit is closed.

## Implementation Notes

- Implemented directly, without a coding subagent.
- A history item has no "Visa svaret", so its sources sit under its own closed "Källor".
- `copy_check.py` uses pdfminer.six and truststore, not pypdf: pypdf hit a size limit on one PDF, and Python lacked the Windows certificate chain.
- The consent task waits for Kerstin's answer. Open items are listed in the checklist.

## Plan Change Log

## Review Triage Log

## Design Notes

The audit scripts live in `tools/audit/`, outside the package: they are a launch gate, not part of the build. The permanent guard is the new tests in CI.

An attestation without its own `dct:license` passes because the page shows its source's licence; the checklist records the count.

The audit cannot close by itself: it waits for Kerstin's answer (or its absence), the owner's spot-check and an approved push.

## Verification

**Commands:**
- `uv run pytest -q` -- all pass
- `uv run vaderlore-check` -- OK
- `uv run vaderlore-site --out <scratch>/site` then `uv run python tools/audit/scan.py <scratch>/site` -- zero findings
- `uv run python tools/audit/copy_check.py` -- no unsettled hit
- `uv run --with playwright python tools/audit/network_check.py` -- own origin only
- `uv run python tools/audit/live_check.py <scratch>/site` (after deploy) -- no difference

**Manual checks:**
- Owner spot-checks the five pages.
