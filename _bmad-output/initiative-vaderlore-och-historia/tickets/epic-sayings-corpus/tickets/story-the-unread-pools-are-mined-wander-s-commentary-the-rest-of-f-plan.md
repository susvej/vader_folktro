---
title: "The unread pools are mined: Wander's commentary, the rest of Folke and the rejected Korp sentences"
type: feature
ticket: '4'
created: '2026-12-25'
status: built
baseline_revision: 'f9c53120e82119f0783b4aa765e773d0a84a3c6b'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/research/content-volume/brief.md
  - _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-swedish-sayings-are-in-the-graph-with-attestations-day-names-observable-flag-and-class-plan.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-CNT-01, FR-CNT-02; INV-1, INV-2

**Problem:** Spike 6 left three pools unread: sayings quoted in Wander's commentary paragraphs (plus about 150 figurative Sommer/Sonne entries skipped in vol. 4), the 297 Folke records found only by the bare word "väder", and the 9,103 Korp sentences its pre-filter rejected. `merge.py` renumbers every row id and `unique_id` on each run, which would rename the graph's saying IRIs (story 3.1).

**Approach:** Make `merge.py` append to the existing `sayings.jsonl` with every stored row unchanged, prepare the three pools as slices, fan out extractor subagents under spike 6's contract, merge, then re-run `vaderlore-import` and `vaderlore-check` so the new Swedish rows (Folke, Korp) enter the graph. Wander's German rows wait for story 3.2.

**Decisions (owner, 2026-12-25):**
- Writes outside `content-volume/` allowed in two files: `src/vaderlore/daynames.py` gets each new fixed date's old name from the module's named source (sv.wikipedia date article, fetched); `tests/test_import.py` pins its 3.1 count tests to the stored rows (ids ≤ `a18410`) so they test 3.1 unchanged, plus one 3.4 test for the new totals. Generated `graph/sayings/sv/` and `graph/sources/` are rewritten by the importer.
- All three pools are read in full: about 21 extractor subagents in waves of about 6.

## Boundaries & Constraints

**Always:** INV-1 (every new row cites source, page or record), INV-2 (Folke licence per record from `corpus/isof-folke-weather/folke-weather.jsonl`, already present for all 691 records; Korp CC BY 4.0). Extractor contract in `brief.md` unchanged: extract every weather saying, record a date when present, never filter on it, figurative still extracted and flagged. Every stored row of `sayings.jsonl` keeps its `id`, `variant_id`, `unique_id`, `motif_id` and all other fields byte for byte; new rows get ids above `a18410`; a new row joining an existing group takes that group's stored ids.

**Never:** No writes in `corpus/` or `tools/`. No edits to existing `digests/extract-*.jsonl`. No Wander foreign-comparison lines (Frz., Engl., …), per spike 6's decision against duplicating Le Roux and others. No German rows in the graph (story 3.2). No variant links (3.2). No fixes to the old feast/date conflicts in deferred work.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| INV-1 | Append with no new digests | current digests, current `sayings.jsonl` | output files byte-identical to input | No error expected |
| INV-1 | A stored digest file was edited | row count or text differs from stored rows | merge stops, names the file | non-zero exit, nothing written |
| FR-CNT-02 | New Korp row matches an existing Sjusovare row | fuzzy match to stored group | takes the stored `unique_id`; the group's lowest row id is unchanged | No error expected |
| FR-CNT-01 | New row bridges two stored groups | matches both | joins the lower stored group; the two stored groups stay separate | No error expected |
| INV-2 | New Folke record with blank licence | record from the 297 | attestation without licence, counted in the import report (3.1 change log) | No error expected |

</frozen-after-approval>

## Code Map

- `research/content-volume/scripts/merge.py` -- assigns `id` by enumeration over sorted digest files (line 63-64) and `u`/`m` ids by group order (140-142, 197, 205); all must become stable. Reuse `clean`, `key`, grouping and counts code as is.
- `research/content-volume/sayings.jsonl` -- 18,411 rows, ids `a00000`–`a18410`, all contiguous; `unique_id` max `u13160`, `variant_id` max `u14559` (separate space), `motif_id` max `m12711`.
- `research/content-volume/scripts/validate_rows.py` -- run on every new digest.
- `corpus/isof-folke-weather/folke-weather.jsonl` -- read only; the 297 = `only_bare_vader and not weather_title` (845 kB text; none used so far; 38 carry CC BY 2.5 SE).
- `corpus/korp-fragelistor-weather/korp-fragelistor-weather.jsonl` -- read only; 10,764 sentences; rejected = those whose `sentence_id` is not in `imports/filtered/korp-a.jsonl` + `korp-b.jsonl` (1,661).
- `research/content-volume/imports/filtered/wander0*.f.txt` -- 16,487 lines, `##### HEADWORD` and `=== page N/NNNN ===` markers; existing Wander rows' `note` starts "Wander <headword> <entry no.>", which lists what is already taken.
- `src/vaderlore/import_sayings.py` -- slug from the lowest-row-id row (line 418-419), attestation id `{sid}-{row id}`: stable as long as stored ids are. Sources `isof-folke-weather` and `korp-fragelistor-weather` already cleared.
- `src/vaderlore/daynames.py` -- `day_name` raises for a fixed date not in its 122-date table; module docstring names the source and the rule (name in force just before 1901, märkesdag wins).
- `tests/test_import.py:44,58,94,107-109,186` -- asserts 81, 6, 3,584, 2,644, 3,583 and 122 against the live `sayings.jsonl`.

## Tasks & Acceptance

**Execution:**
- [x] `scripts/merge.py` -- append mode (default when `sayings.jsonl` exists; `--fresh` keeps the old full re-merge): load stored rows as the base, refuse when a stored digest no longer matches, number new rows from `a18411` in sorted file order, run the existing grouping over base + new, then reconcile ids (Design Notes) -- the hard constraint
- [x] `scripts/check_stable.py` -- compares old and new `sayings.jsonl`: every stored row identical, new ids above the old maximum, no new row with a stored id -- proof before import
- [x] Tracer: run append with no new digests; outputs byte-identical
- [x] `scripts/prep_unread.py` -- writes slices to `imports/filtered/`: `folke-c-*.jsonl` (the 297, ~170 kB each), `korp-c-*.jsonl` (rejected sentences in corpus order, ~1,100 each), and per Wander file a list of already-extracted entry refs
- [x] Extractor fan-out, waves of about 6, per `brief.md`: about 5 Folke, 8 Korp and 8 Wander slices → `digests/extract-isof-folke-weather-c*.jsonl`, `extract-korp-fragelistor-weather-c*.jsonl`, `extract-wander-commentary-*.jsonl` with notes; validator 0 problems each. Wander task: sayings quoted in commentary and notes (dialect variants, German renderings of foreign sayings with `origin`), plus untaken figurative Sommer/Sonne entries; never re-take a listed entry
- [x] Merge, `check_stable.py`, regenerate `counts.md` and `day-coverage.csv`
- [x] `src/vaderlore/daynames.py` -- add each new fixed date from the Swedish rows, cited per the module's rule; update the "122 dates" count in the docstring
- [x] `tests/test_import.py` -- feed the 3.1 count tests only rows with id ≤ `a18410`; add a test that the full file imports with every stored saying ID unchanged and more sayings than 2,644
- [x] `uv run vaderlore-import`, `vaderlore-check`, `pytest`

**Acceptance Criteria:**
- FR-CNT-01: WHEN the merge finishes, `sayings.jsonl` shall hold new rows from each of the three pools, and `validate_rows.py` shall report 0 problems on every new digest.
- INV-1: WHEN `check_stable.py` compares the old and new files, it shall report every stored row unchanged.
- FR-CNT-02: WHEN the re-import runs, no file in `graph/sayings/sv/` shall be deleted or renamed, and `vaderlore-check` shall report 0 problems.

## Implementation Notes

- Session rules (owner): no git commits; leave the other session's uncommitted and untracked files (other-language-sources/human-todo.md, the spike 1.3 plan, corpus/, tools/, _bmad/, .claude/, skills-lock.json) untouched; Python only through uv; new downloads under research/content-volume/imports/.
- After review pass 1: patches applied (triage rows 1-4). The data was re-merged from the committed 3.1 `sayings.jsonl` (HEAD) with the fixed reconcile: `check_stable.py` against HEAD gives 18,411 stored rows unchanged, 0 problems; 6 new Swedish rows moved to the lower stored group (5 April-snow rows to u03543, one Bönsöndag row to u06513), and 2 more new variants shift later new variant ids by two. Re-import: 0 files deleted, 862 new, 135 modified; `vaderlore-check` OK, 3,508 sayings, 4,733 attestations.

## Plan Change Log

- 2026-12-25, implementation: (a) Reconcile keeps nesting: a new row that joins a stored variant takes that variant's stored `unique_id`, and a new row in a stored unique saying takes its stored `motif_id`. Only then does the design note's "lowest-id stored row of the fresh group" rule apply. This keeps one unique id per variant and one motif per unique saying, which `check_stable.py` checks. The rows of `unique-sayings.jsonl` list attestations in fresh-merge order (by variant group, then row), so the tracer is byte-identical on all four outputs. `counts.md` is left alone when only its date line would change. (b) The merge command also needs `--with numpy`. (c) Folke was cut into 7 slices, not about 5: a slice ends before the record that would take it past 150 kB, and the last records are very long (one is 130 kB). That made 23 extractors in all. Each slice also has a `.txt` reading view, because Read truncates long JSONL lines. The Korp views show the spike 6 sentences as `[done]` context. (d) Only `extract-wander-3a` notes follow the "Wander <headword> <entry no.>" pattern, so `prep_unread.py` finds each spike 6 Wander row in the filtered file by its text (`wander0X.taken.txt`; 2,519 of 2,532 rows located, the rest listed by page). (e) The new Swedish rows brought 9 fixed dates. Their names come from the same sv.wikipedia articles: 16 Feb Juliana, 1 Mar Albin, 17 Mar Gertrud, 6 Apr Vilhelm, 19 May Potentia, 6 Jun Gustav (the national day is later than 1901), 18 Jul Fredrik, 25 Aug Lovisa, 30 Sep Hieronymus.
- 2026-12-25, owner: three tests outside the two allowed files pinned the live graph to story 3.1 totals and failed after the merge; the owner allowed changing them. `tests/test_check.py` `test_real_graph_passes` and `test_real_imported_sayings_each_have_a_class_flag_and_located_attestation`, and `tests/test_site.py` Sjusovare page test, now assert at least the 3.1 numbers (2,646 sayings / 3,585 attestations, 2,644 imported, 81 attestations), since the merge only adds. Also added `scripts/test_merge.py` in the run folder: the four merge rows of the I/O matrix on a tiny run folder.
- 2026-12-25, after review: replaces the reconcile order in entry (a). A new row's `unique_id` is decided first: the stored `unique_id` of the lowest stored row in its fresh unique group, else a new one. It then takes the stored variant of the lowest stored row in its fresh variant group only when that variant's stored unique is the same one; otherwise it gets a new variant id. The motif rule is unchanged. So a new row whose fresh variant holds a higher stored group (B) while its fresh unique group holds a lower one (A) joins A, as the matrix row "joins the lower stored group" requires, and nesting still holds. Test: `scripts/test_merge.py::test_unique_decided_first_row_in_a_higher_variant_joins_the_lower_unique`. The stored outputs were merged with the earlier order; the real merge and the import are re-run by the coordinator.

## Review Triage Log

Review pass 1 (lens: quick), 2026-12-25. Verdicts: 0 high, 2 medium, 3 low, 0 false, 0 maybe-false.

| # | Location | Finding | Verdict | Route | Evidence |
|---|---|---|---|---|---|
| 1 | scripts/merge.py reconcile loop | A new row whose fresh variant holds stored group B but whose fresh unique group also holds the lower group A joins B, contrary to the frozen matrix row "joins the lower stored group" | medium | patch | Confirmed: `if V in s_vu: U = s_vu[V]` runs before the `low_u` rule (Change Log (a)). Fix is a reorder within the loop: unique first, then the stored variant only if it belongs to that unique. A test reproduces the case; the real data is re-merged from the 3.1 base to apply it. |
| 2 | scripts/merge.py `--fresh` | `--fresh` renumbers every id and so renames every graph IRI on the next import, with no warning; a fixed stored digest or a new event can only be applied through it | medium | patch (warning) + defer (no id-keeping path for edited stored digests) | Confirmed: append refuses changed row counts; docstring silent on the graph. Warning is a direct text fix; a path for correcting stored digests while keeping ids is new design, so it is deferred. |
| 3 | scripts/merge.py stored-row check message | Says a digest no longer matches when the cause can be a change in merge's own derived fields | low | patch | Confirmed: `public(rows[n])` includes derived fields; direct rewording. |
| 4 | scripts/prep_unread.py `wrap()` | A continuation line with no space before 1,200 characters loops forever (cut = 1 after "↪ ") | low | patch | Confirmed by reading: rebuilt line equals the old one. Direct one-condition fix. |
| 5 | scripts/prep_unread.py taken-list lookup | First-match lookup can file a taken row under an earlier entry with the same opening, so an untaken entry could be skipped | low | reject | Real, but the list only governs numbered entries in the vol. 4 Sommer/Sonne figurative pass; there only 2 of 299 taken rows match several lines, none in a Sommer/Sonne entry. Commentary extraction does not take numbered entries. Fix is a rewrite of the matching, more than a direct correction. |

## Design Notes

Reconcile after fresh grouping: for each fresh group (variant, unique, motif level separately), if it holds stored rows, its new rows take the stored id of its lowest-id stored row; otherwise it gets the next free id (`u13161…`, variant `u14560…`, `m12712…`) in order of its lowest new row id. A new unique group's motif follows the same rule at motif level. Stored rows are written back from their stored JSON, never re-serialised from recomputed values. Deterministic: same digests in, same file out.

## Verification

**Commands:**
- `uv run --no-project --with rapidfuzz --with numpy python -I scripts/merge.py .` (from the run folder) -- expected: base rows untouched, new counts printed
- `uv run --no-project python -I scripts/check_stable.py <old> sayings.jsonl` -- expected: 0 changed stored rows
- `uv run vaderlore-import`, then `git status graph/` -- expected: added and modified files only, none deleted
- `uv run --no-project --with rapidfuzz --with numpy --with pytest python -I -m pytest scripts/test_merge.py` (from the run folder) -- expected: 4 passed
- `uv run vaderlore-check` -- expected: 0 problems
- `uv run pytest` -- expected: all pass
