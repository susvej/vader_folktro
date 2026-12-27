---
title: 'The start page shows Dagens ordspråk with click-to-reveal and the daily history item'
type: feature
ticket: '3'
created: '2026-12-26'
status: built
baseline_revision: '9ec5ac68501bcc17f35d1044a20e8aec1ae3c52c'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-WEB-01, FR-WEB-02, FR-TST-04, FR-TST-05, NFR-UX-01, NFR-UX-02, NFR-PRIV-01; INV-1, INV-4, INV-5

**Problem:** The year schedule exists (January 2027), but the start page is a list of 12,510 sayings. It must show Dagens ordspråk and the day's history item from 1 January 2027.

**Approach:** The static build puts every stored day and a set of fallback days in the start page. A small script of our own shows the block for the visitor's local date. The list moves to `/alla`.

**Decisions (owner, 2026-12-26):**
- A saying without a verdict keeps guess and reveal. The reveal says "Vi har inte prövat det här ännu", links to the saying's page, and shows an assessed variant or a test method where one exists. "Kan ej avgöras" is not used for it.
- The date comes from a small own script that reads it in the browser and stores and sends nothing. "Om sajten" is reworded to say so.
- A day without a stored slot shows a fallback saying tied to no month, season or feast, filtered with `unique-sayings.jsonl`, and no history item.
- The list of sayings and events moves unchanged to `/alla`, linked from the menu.
- The ticket's 27 July check is replaced by 1 and 8 January 2027.
- The CI time limit rises from 15 to 30 minutes. No push without asking.

## Boundaries & Constraints

**Always:** INV-1 (only sourced graph content; the saying's page holds the sources). INV-4 (all interface text Swedish; a foreign saying shows its `lang` and Swedish translation). INV-5. The build stays byte-identical for the same input and never depends on today's date.

**Never:** No third-party resources, inline script or style, storage, cookies, requests or forms. No streaks, counts or earlier days (NFR-UX-02). No charts or layered reveal. No change under `graph/`. No browse or filter (story 7.5), no variants side by side (7.4), no February–December approval (7.7).

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-WEB-01 | Stored day | 1 January 2027 | That slot's saying, translation, our comment if any, guess | No error expected |
| FR-TST-04 | Reveal, tested | saying with verdicts | Scale value in one click; ours first, else each external with its source | No error expected |
| FR-TST-05 | Reveal, tested | saying with claims | Link to Ordagrant and Testbart on the saying page | No error expected |
| FR-TST-04 | Reveal, untested | no verdict | "Vi har inte prövat det här ännu", link, optional variant or method | No error expected |
| FR-WEB-02 | Event day | 8 January 2027 | Gudrun with "8 januari 2005" | No error expected |
| FR-WEB-02 | Season event | 1 January 2027 | "vintern 1708–1709" | No error expected |
| FR-WEB-02 | No event | 2 January 2027 | No history section | No error expected |
| NFR-OPS-01 | Unscheduled day | 27 December 2026; 3 March 2027 | A fallback saying, the same as `items_for` gives | No error expected |
| NFR-PRIV-01 | No script | scripts off | A Swedish note and a link to `/alla`; no saying | `<noscript>` |

</frozen-after-approval>

## Code Map

- `src/vaderlore/site.py` -- `CSP` (add `script-src 'self'`); `page` (menu link); `home_page` (its list becomes `/alla`); `about_page` (the "skript" sentence); `claims` (add `id="ordagrant"`); `assessed_variants`, `_verdict_order`, `is_ours`, `event_date`, `_swedish`, `variant_html`: reuse; `pages`/`render`/`main` (new files; pass the graph dir).
- `src/vaderlore/schedule.py:405` `fallback_sayings`, `:418` `items_for` -- filter the pool; `unique_ids` (144) and `dating` (155) join sayings to month/season/movable precision.
- `_bmad-output/initiative-vaderlore-och-historia/research/content-volume/unique-sayings.jsonl` -- tracked in git, so CI has it.
- `graph/schedule/2027.ttl` -- 31 slots; events on 1, 8, 11 January.
- `src/vaderlore/site.css` -- add daily-block styles.
- `tests/test_site.py:220` forbids all scripts; `:342` uses `home_page().split("<section>")`. `tests/test_schedule.py:370-389` covers the fallback. `tests/conftest.py` small graph has no `schedule/`.
- `.github/workflows/site.yml` -- `timeout-minutes: 15`; the last branch run took 12.

## Tasks & Acceptance

**Execution:**
- [x] `src/vaderlore/schedule.py` -- fallback pool: observable Swedish, rows precision `none`, no month, season or feast word and no "denna dag"-type reference in the text, a whole sentence of at most 150 characters; a fixed set of 90. The pick is `pool[days since 1970-01-01 mod size]`, so the script can repeat it.
- [x] `src/vaderlore/today.js` -- unhide the block of the local date, else the fallback by the same rule.
- [x] `src/vaderlore/site.py`, `site.css` -- daily start page (hidden blocks, three unsaved radio guesses, `<details>` reveal, history item), `/alla`, CSP, about text.
- [x] `tests/test_site.py`, `tests/test_schedule.py` -- every matrix row; run `today.js` under Node with a fake document (skip without Node); no storage or network names in it.
- [x] `.github/workflows/site.yml` -- limit 30.

**Acceptance Criteria:**
- NFR-UX-01: WHEN the start page opens, the saying block shall show at most about 100 words before any click, and so shall the history item.
- NFR-PRIV-01: WHEN the visitor guesses and reveals, the browser shall make no request and store no value.
- NFR-UX-02: WHEN the start page is opened, only one date's items shall be visible.
- INV-5: The only script on the site shall be `/today.js`, loaded by the start page.

## Implementation Notes

2026-12-26:
- Implemented directly, without a coding subagent (token cost).
- The new tests are in `tests/test_start_page.py`; 435 tests passed, `vaderlore-check` OK, 12,532 pages built, start page 105 KB.
- Spot check of the 90 fallback sayings led to a stricter filter: openings and pronouns that need earlier context.
- Headless Edge showed the right block for 1 and 8 January and a fallback for 27 December.

## Plan Change Log

## Review Triage Log

2026-12-26, quick lens. Verdicts: 0 high, 3 medium, 4 low, 0 false.

| Finding | Verdict | Route and evidence |
|---|---|---|
| Fallback names a time of year ("Kvinnfolksvecka", "första veckan") | medium | patched: week words excluded |
| Fallback wordings lean on earlier text | low | patched by the sign-opening rule and "äfven", "nämligen" |
| Fallback holds remarks and farm advice | low | patched: a fallback must open as a sign (När, Om, Blir ...) |
| Season compounds pass the filter ("midvintern") | low | patched: prefixed season words excluded; tested |
| Reveal drops uncertainty, conditions and review status; external trust level missing | medium | patched in `answer`; tested |
| Reveal lists external verdicts beside ours | medium | patched: the matrix says "ours first, else ...", so ours alone when it exists |
| README still says no scripts and an index of all pages | low | patched |

## Design Notes

One start page holding all days needs no fetch and no daily rebuild. A full year is about 500 KB uncompressed, far smaller than today's list page.

## Verification

**Commands:**
- `uv run pytest` -- expected: all pass
- `uv run vaderlore-check` -- expected: 0 problems
- `uv run vaderlore-site` -- expected: builds
- `git diff --stat main -- graph` -- expected: empty

**Manual checks:**
- Headless Edge on the built site, script date set to 1 and 8 January: right saying and event; screenshot for the owner; list 10 of the 90 fallback sayings for a spot check.
