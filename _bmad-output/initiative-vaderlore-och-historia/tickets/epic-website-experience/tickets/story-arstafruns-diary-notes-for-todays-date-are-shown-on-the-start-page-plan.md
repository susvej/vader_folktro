---
title: 'Årstafrun diary notes for today''s date on the start page'
type: feature
ticket: '9'
created: '2026-12-28'
status: ready-for-dev
route: full
route_source: auto
risk: low
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The start page has nothing from people who wrote down the weather in the past.

**Approach:** Under the day's history item, show 2-3 weather notes that Märta Helena Reenstierna (Årstafrun) wrote on this calendar date in different years, taken from the Climate history database for Sweden 1500-1870 (CC BY 4.0). Success: on any date the start page shows 2-3 dated, credited notes.

## Boundaries & Constraints

**Always:** Quote the note verbatim; show its year; credit Reenstierna and the database with a link and licence. Public text in Swedish. The build never depends on today's date.

**Never:** No external day-by-day site, no fetch at view time, no notes from other sources in the database, no rewriting or modernising of her wording, no model calls. Temperature beside a note is not part of this story.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Normal date | 28 December | Three notes, three different years, oldest first | None expected |
| Leap day | 29 February | Notes for 29 February | None expected |
| Empty note | "Inga vädernotiser." or blank weather field | Never shown | Filtered out |
| Few notes | Fewer than 3 usable years for a date | Show those available | Build prints a warning below 2 |
| No JavaScript | Script off | Page behaves as today | No new failure |

</frozen-after-approval>

## Code Map

- `src/vaderlore/site.py` -- `home_page()` (about line 1119) renders one hidden `<article>` per scheduled day plus fallbacks; `today.js` unhides one. `datasets()` (about line 1289) renders `/kallor` from `dcat:Dataset` nodes.
- `src/vaderlore/today.js` -- picks the article by local date; `tests/test_start_page.py` runs it under Node and bans `fetch`. Should not need changes.
- `graph/datasets/*.ttl`, `graph/shapes/shapes.ttl:707-838` -- dataset nodes need title, publisher, licence, landing page, `:creditText`, `:processingNote`, and for raw files `:downloadedOn`, version, SHA-256, `:localPath`.
- `data/raw/`, `data/README.md` -- where raw downloads live.
- Source file: `https://api.researchdata.se/dataset/snd1216-1/1/file/data/klimathistorisk-databas-for-sverige-1500-1870.zip`, member `csv-filer/...-1500-1870.csv`; `;`-separated, ISO-8859-15, columns År, Månad, Dag, Annan tidsangivelse, Område, Väder, Källa, Ytterligare. 20,895 data rows; 10,855 cite the diary (Källa contains `rstadagb` or `Reenstierna`), all 366 dates, at least 9 per date before filtering.

## Tasks & Acceptance

**Execution:**
- [ ] `data/raw/klimathistorisk-databas-1500-1870.zip` -- add the download -- reproducible input, 2.4 MB, licence allows redistribution.
- [ ] `graph/datasets/klimathistorisk-databas.ttl`, `data/README.md` -- dataset node and credit (Söderberg, Leijonhufvud, Retsö, Söderlind & Moberg 2021, DOI 10.5878/a731-9n75) -- licence check passes and `/kallor` lists it.
- [ ] `src/vaderlore/diary.py` -- read the zip, filter to diary rows with month, day and a real note, pick up to 3 per date -- one small deterministic module.
- [ ] `src/vaderlore/site.py`, `site.css` -- render a block "Ur Årstafruns dagbok" in each day's article, including fallback days -- visible wherever the history item is.
- [ ] `tests/test_diary.py`, `tests/test_site.py` -- cover the matrix rows and determinism.
- [ ] End of session -- after review, give the owner a ready-to-paste prompt for story 7.6 (today's weather compared with the past) -- owner asked on 2026-12-28.

**Acceptance Criteria:**
- WHEN the site is built, every calendar date shall have 2 or 3 notes from different years.
- WHEN the site is built twice from the same input, the chosen notes shall be identical.
- WHEN notes are shown, the block shall credit and link the database and state CC BY 4.0.

## Design Notes

Selection: split the diary years into 1793-1808, 1809-1824 and 1825-1839 and take one note from each, preferring 20-200 characters, chosen by a stable hash of the date (not Python's `hash`). Fill from any year if a period is empty. Fallback articles are not tied to a date: render the diary blocks as their own date-keyed hidden elements if attaching them to articles cannot cover fallback days.

The same date always shows the same notes; changing them each year is a later option.

## Verification

**Commands:**
- `uv run pytest -q` -- expected: all pass
- `uv run vaderlore-check` -- expected: no violations
- `uv run vaderlore-site` -- expected: builds; no date has fewer than 2 notes

**Manual checks:**
- Read the notes for 10 spread-out dates: each is about the weather and readable.
