---
title: 'Sayings that share an idea are gathered under parent motifs, such as rain in sunshine'
type: feature
ticket: '8'
created: '2026-12-26'
status: built
baseline_revision: '97e690006aa0770e76c70e5653e1d87077279f18'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-undated-sayings-are-grouped-into-motifs-across-languages-plan.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-CNT-04; INV-4, INV-6

**Problem:** 3,553 of 12,512 sayings are in no motif and 1,400 motifs have only two or three sayings, though many share a broader idea with others. "När soln skiner då det regnar, så kommer en sjöman hem" is alone, yet it is one of many folk explanations of rain in sunshine; seven motifs and about a dozen lone sayings hold that idea apart from each other, so none of them explains itself.

**Approach:** Add parent motifs: a motif that gathers child motifs and lone sayings sharing one broader idea. Build "Regn i solsken: något ovanligt händer" first, then search the lone sayings and small motifs for other families, propose them to the owner, and import only the approved ones from a new digest.

**Decisions (owner, 2026-12-26):** a parent motif has one of the three existing kinds (the sun-shower family is Bild); no new kind. Families are found by local `bge-m3` proposing candidates, Gemini judging and labelling them, and the owner approving every family; pilot with a cost estimate first, as in story 3.5, and run before 2027-01-01, when Gemini's prices double.

## Boundaries & Constraints

**Always:** INV-4 (Swedish labels @sv), INV-6 (digests regenerate the motif file; git is master). Every existing motif keeps its id, label, kind and members; a parent only adds links. A family shares an idea (an explanation, a belief, a kind of sign), not a topic word or a date. One level: a parent is never a child. Importer deterministic. Gemini key handling as in story 3.5.

**Never:** No change to saying files, `sayings.jsonl`, existing digests, verdicts. A verdict never carries over a parent to its other sayings. No travel routes (3.3), no "spread everywhere" anecdotes (4.5), no explanation texts (3.9). No family enters the graph before the owner approves it.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-CNT-04 | Rain in sunshine | parent line with the 7 sun-shower motifs and lone members, the sailor saying among them | children get `:broaderMotif`; lone members get `:hasMotif` to the parent; the sailor page lists the family grouped by motif | No error expected |
| FR-CNT-04 | Child's page | a saying in "häxorna bakar pannkakor" | its page also shows the parent and the family's other motifs and sayings | No error expected |
| FR-CNT-04 | Verdict in a family | one member has a verdict | no "a variant has been assessed" line on members of other child motifs | No error expected |
| FR-CNT-04 | Unknown child, unknown saying, empty label, unknown kind, id clash | fixture lines | import stops, naming the line | non-zero exit |
| FR-CNT-04 | Parent as child | a parent listed as another parent's child | import stops, naming it | non-zero exit |
| FR-CNT-04 | Too small | parent with fewer than two members (children plus sayings) | import stops, naming the line | non-zero exit |
| FR-CNT-04 | Redundant member | a saying listed directly that is already in one of the parent's children | import stops, naming it | non-zero exit |
| INV-6 | Re-import | same digests | 0 files written; motif ids and memberships as before, plus parent links | No error expected |

</frozen-after-approval>

## Code Map

- `src/vaderlore/import_sayings.py` -- `VariantGroup` (491), `read_undated_grouping` (567, pattern for a validating reader), `Motif`/`Motifs` (1020-1044), `build_motifs` (1046: add parents after group and gemini motifs; direct members map `unique_id`→saying ids as there), `motifs_turtle` (1092: header text; write `motif:<child> :broaderMotif motif:<parent> .` as separate lines like contradictions), `run` (1361: read the new digest; print parent counts), `report_other` (1209).
- `graph/ontology/vaderlore.ttl:118-145` -- `:Motif`, `:hasMotif`, `:hasMotifKind`, `:contradictsMotif`; add `:broaderMotif` beside them; bump `owl:versionInfo` (33).
- `graph/shapes/shapes.ttl:170-189` -- motif shape; add `:broaderMotif sh:class :Motif`; header comment (22).
- `src/vaderlore/site.py` -- `variants` (614), `motif_sayings` (635), `motif_html` (640); `assessed_by_motif` (222-233) must skip parent motifs. `graph.py:118` `contradicting_motifs` is the helper pattern.
- `tests/conftest.py:67-82` `make_small_graph` -- also keep the parents of kept motifs, and filter `:broaderMotif` lines like `:contradictsMotif` lines.
- `research/content-volume/scripts/group_undated.py` -- reuse `embeddings` (97, cache `imports/grouping/emb.npz`), `cut_batches` (146), `ask`/`ask_checked` (278, 318), `motif_text` (403), `load`/`save`, `tokens`/`show` (646, 657). Prices double from 2027-01-01 (`PRICES`, 40).
- Label prefixes give no other families: of 64 non-month prefixes with three or more motifs, all but "Regn i solsken" are saints' days and feasts.
- Sun-shower members found among lone sayings: about a dozen (witch burning in hell, wedding in hell, the devil's lawyers, trolls bathing, old women dancing, feast in heaven, the sailor…); "Regn i solsken går snart över igen" is a prediction, not a member.
- Tests: `test_import.py:745-790` (grouping fixture and rule table, pattern for the new ones), `test_check.py:191`, `test_site.py:458-470`, `test_verdicts.py:219-240`.

## Tasks & Acceptance

**Execution:**
- [x] `graph/ontology/vaderlore.ttl`, `graph/shapes/shapes.ttl` -- `:broaderMotif` (Motif→Motif, Swedish and English label and comment) and its shape.
- [x] `src/vaderlore/import_sayings.py` -- `read_parent_motifs` for `digests/parent-motifs-*.jsonl` (lines `{"parent","label","kind","by","motifs","unique_ids"}`), with every matrix check; `build_motifs` adds parents (origin `by`) and their direct links; `motifs_turtle` writes `:broaderMotif` lines, `prov:wasAttributedTo` for parents, updated header; run and report print parent count, motifs and sayings under parents, and per-language in/none.
- [x] `src/vaderlore/site.py` -- one family block per parent on a saying's page (parent label and kind, then each child motif's label with its sayings, then direct sayings), shown once even when reached through several motifs; parents excluded from `assessed_by_motif`.
- [x] `tests/` -- every matrix row; fixture filtering in `conftest.py`.
- [x] `research/content-volume/scripts/group_undated.py` -- subcommands `family-candidates` (units = lone sayings + motifs of two or three sayings; batches by embedding), `families` (Gemini per batch: groups of units sharing one idea, Swedish label, kind), `family-merge` (merge families split across batches), `family-proposal` (writes `imports/grouping/families-proposal.md`: each family with size, languages, examples, and token cost).
- [x] Pilot on three batches including the sun-shower units; show the owner the families found and a full-run cost estimate; HALT for approval.
- [x] Full run, proposal; HALT for the owner to approve families; write approved ones, the sun-shower family included, to `digests/parent-motifs-gemini.jsonl`.
- [x] Re-import, check, site; owner looks at the sailor page and a few families.

**Acceptance Criteria:**
- FR-CNT-04: WHEN compared with `motifs.ttl` at the baseline, all motif ids, `:hasMotif` links and kinds shall remain.
- FR-CNT-04: WHEN the build check runs, every `:broaderMotif` shall point to a declared motif and every parent shall have a Swedish label and one kind.
- FR-CNT-04: WHEN the import runs, it shall print the number of parents, the motifs and sayings under them, and per language the sayings in a motif and in none.
- INV-6: WHEN the import runs twice, the second run shall write 0 files, and `git diff --stat -- 'graph/sayings/*.ttl'` shall show only the import report.

## Implementation Notes

- 2026-12-26: built directly in the main session, not by a subagent (owner: subagents for review only).
- `:broaderMotif` lines are written in their own block, like contradictions, so `make_small_graph` filters them the same way; it also keeps the parents of kept motifs. Without a parent digest the motif file is byte-identical to before (re-import wrote 0 files).
- Parent ids start with `fam-`; `by` names the agent (`gemini` or `claude`). The importer's parent checks live in `read_parent_motifs` (line rules) and `_add_parents` (links).
- Site: a saying's page shows one "Samma idé" block per parent, reached directly or through a child; the saying's own motifs are not repeated in it. `assessed_by_motif` skips any parent (by its `fam-` id, after review finding 1).
- Family batches: 4,953 units (1,400 small motifs, 3,553 lone sayings) in 42 batches; each batch also shows its 15 nearest larger motifs, plus larger motifs whose label starts like two or more small motifs in the batch (added so "Regn i solsken: marknad i helvetet", 10 sayings, is seen with its six small siblings).
- Pilot (batches 19 sun-shower, 33 animal signs, 7 saints' days; `imports/grouping/families-proposal-pilot.md`): 5 families, 84 sayings, $0.08. Rain in sunshine holds all 7 motifs and 9 lone sayings in 6 languages, the sailor among them. Batch 7 found a shared image across different saints ("bryter isen eller bygger den") rather than date groups; batch 33 found one small family. Full run estimate $1.26 before 2027-01-01. Stopped for the owner.
- Full run (`run full`, all 42 batches, the pilot's responses reused): 86 families, 2 merged by `family-merge`, 84 proposed in `imports/grouping/families-proposal-full.md`; $1.39 in all, pilot included. 20 families hold only lone sayings (motifs story 3.5 missed); kept, as the owner chose.
- 2026-12-26 (owner): all 84 approved with corrections (`imports/grouping/families-approved-full.json`, applied by `family-digest`): "Isbroar" merged into "Vinterhelgon: bryter isen eller bygger den", "Växter: sluter eller sänker sig vid fukt" into "Blommor: sluter sig före regn", and u07635 ("frågar hunden sin herde") added to rain in sunshine. 82 parents.
- The shipped-data test then showed that Gemini had left "Regn i solsken: herden gläder sig" out of the family, though the approved matrix names all seven sun-shower motifs; added through the same approval file. Final: 82 parents, 158 child motifs, 794 sayings in a family; lone sayings 3,553 → 3,418.
- After review fixes: import twice (second 0 files), check OK, site OK, tests 327 pass (import, check, site, verdicts).
- Checked against the baseline motif file: all 2,231 motifs keep id, label and kind, all 9,737 links and all contradictions; the 134 new links all go to `fam-` motifs. Second import 0 files; check 0 problems; tests 104 + 137 + 44 + 39 + 8 + 53 pass.

## Plan Change Log

## Review Triage Log

Quick lens, iteration 0, 9 findings. All patched; no loop back (no bad_plan or intent_gap).

| # | Finding | Class | Action |
|---|---------|-------|--------|
| 1 | The site told a parent by its children, so the 20 shipped parents with only lone sayings showed as plain motifs and passed verdicts on (breaks the Never rule) | patch | `is_parent_motif` (id prefix `fam-`) in `graph.py`, used by `assessed_by_motif` and `variants`; the variant and undated readers refuse `fam-` ids; verdict test now uses a childless parent; new site test for a childless parent |
| 2 | "Too small" was checked before sayings were resolved | patch | `_add_parents` also checks two members in the graph after resolution; test added |
| 3 | No check test for the `:broaderMotif` shape | patch | valid and `motif/nowhere` cases in `test_motif_kind_and_contradiction_are_checked` |
| 4 | The verdict test's "through child" case did not tell the paths apart | patch | covered by fix 1: the direct case now has no child |
| 5 | "Parent id already a motif" branch untested | patch | branch removed (unreachable once only parents may start with `fam-`); test for the `fam-` refusal added |
| 6 | No automated re-import test with a parent digest | dismiss | `test_committed_files_match_the_importer` re-imports with the real digests and compares `variants/motifs.ttl` byte for byte |
| 7 | `family()` could list a saying twice | patch | sayings already in `shown` are left out |
| 8 | `family-digest` checked only saying units in "add" | patch | motif units are checked against the graph motifs too |
| 9 | Report motif count did not add up with parents | patch | report line "Of the motifs, 82 are parent motifs" |

## Design Notes

- A parent is an ordinary `:Motif`: label, kind, `:hasMotif` from its direct sayings. Its children point up with `:broaderMotif`. Child members are not linked to the parent again: the family is read through the child, so story 3.5's links stay as they are.
- Verdicts: families share an idea, not a claim, so `assessed_by_motif` ignores any parent motif. A parent is told by its `fam-` id (only parents may use it; the importer refuses it elsewhere), because 20 parents have no child motifs.
- Digest line: `{"parent": "fam-regn-i-solsken", "label": "Regn i solsken: något ovanligt händer", "kind": "image", "by": "gemini", "motifs": ["odat-regn-i-solsken-haxorna-bakar-pannkakor", …], "unique_ids": ["u04261", …]}`. Parent ids start with `fam-`.
- The family subcommands extend `group_undated.py` rather than a new script: they need its embeddings, Gemini calls, state files and cost display.

## Verification

**Commands:**
- `uv run pytest tests/test_import.py tests/test_check.py tests/test_site.py tests/test_verdicts.py` -- expected: pass
- `uv run vaderlore-import` twice -- expected: parent counts printed; second run 0 files written
- `uv run vaderlore-check` -- expected: 0 problems
- `uv run vaderlore-site` -- expected: builds; the sailor saying's page lists the rain-in-sunshine family

