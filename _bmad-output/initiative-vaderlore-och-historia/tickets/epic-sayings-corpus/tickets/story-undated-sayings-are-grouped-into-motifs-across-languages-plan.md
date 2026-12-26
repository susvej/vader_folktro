---
title: 'Undated sayings are grouped into motifs across languages'
type: feature
ticket: '5'
created: '2026-12-26'
status: built
baseline_revision: '3e9a30e5123398fba122611cad524c717ded0b2b'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-english-and-other-language-sayings-are-in-the-graph-translated-and-linked-as-variants-plan.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-CNT-04; INV-4, INV-6

**Problem:** After story 3.6, 8,069 of 13,143 sayings belong to no motif, and the 48 spike 6 motifs are thin, so variants of the best-known undated signs ("red sky at night") do not find each other across languages.

**Approach:** Two stages, as the story's Notes decide. Stage 1 (local, free): `bge-m3` in Ollama embeds every saying's Swedish text and cuts the pool (every saying in no story 3.2 group motif, spike 6 members and the two hand-written Matthew 16 sayings included: 7,538 sayings after the owner's removals) into neighbourhood batches, each with its nearest dated motifs as candidates. Stage 2 (Gemini API): per batch, Gemini decides which sayings share a prediction, a distinctive image or advice, which join dated motifs and which stay alone, and writes Swedish labels and motif kinds; a saying may be in several motifs; a merge pass joins matching motifs split across batches, and a second look compares every lone saying with its nearest motifs and other lone sayings. A validator checks the result, which goes into new digests; the importer turns it into motifs.

**Decisions (owner, story Notes, 2026-12-26):** undated sayings may join dated motifs; a saying may be in several motifs; new ontology terms are allowed; "Evening red and morning gray" is the same saying as the evening-red rule; spike 6 motifs are regrouped, not kept; pilot of three batches plus a merge on Gemini 3.8 Flash first, with samples beside story 3.2's motifs, real token counts and a cost estimate, before the full run; the key comes from the Windows user variable GEMINI_API_KEY and never appears in chat, logs or files; the graph records that Gemini grouped the new motifs; the owner inspects about 10 new motifs before done. No Claude subagents do the grouping.

## Boundaries & Constraints

**Always:** INV-4 (Swedish labels, @sv), INV-6 (graph files in git are the master; digests regenerate the motif file). Saying files (`graph/sayings/**/*.ttl`) stay byte-identical, except that those of sayings the owner removes (`digests/removed-*.jsonl`) are deleted and u11296's follows the owner's corrected translation; the import report there may change; `sayings.jsonl` ids and existing digests unchanged; new grouping only in new digest files. `:Motif` + `:hasMotif` for grouping, with `:hasMotifKind` (exactly one per motif) and `:contradictsMotif` (prediction motifs only: same sign, opposite outcome for the same thing; no link when unsure) from story 6. A shared topic word alone never makes a motif. Every dated motif keeps its id, members and any kind it has as story 6 leaves them. Importer deterministic. No date or truth filter. The key is read from `HKCU\Environment` (fallback: process env), sent only in the request header, never printed, logged or saved.

**Never:** No writes in `corpus/`, `tools/`, `research/other-language-sources/`. No pairwise `:variantOf`. No travel routes (story 3.3) or verdict changes (story 4.5). No Claude subagents for grouping. No full Gemini run before the owner has approved the pilot.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-CNT-04 | Red sky at night | English saying, Swedish and German evening-red sayings | one motif holds all three; each page lists the others | No error expected |
| FR-CNT-04 | Several motifs | a rhyme naming both evening red and morning red | in the evening, the morning and the full-rhyme motif; its page lists each motif | No error expected |
| FR-CNT-04 | Opposites | evening red means fair weather / means storm | two motifs linked by `:contradictsMotif` | No error expected |
| FR-CNT-04 | Alone and in a motif | saying listed as alone and in a motif | import stops, naming it | non-zero exit |
| FR-CNT-04 | Motif without a kind | new or dated motif with no kind, or an unknown one | import stops, naming the motif | non-zero exit |
| FR-CNT-04 | Second kind | kind line for a dated motif that already has one | import stops, naming the motif | non-zero exit |
| FR-CNT-04 | Motif of one | new motif with fewer than two different sayings | import stops, naming the line | non-zero exit |
| FR-CNT-04 | Join a dated motif | grouping line `join: <dated id>` | saying gets `:hasMotif` to that dated motif; its old members kept | No error expected |
| FR-CNT-04 | Lone saying | saying listed as alone | no `:hasMotif`; page shows no variants | No error expected |
| FR-CNT-04 | Saying missing from the grouping | pool saying in no line | import stops, naming it | non-zero exit |
| FR-CNT-04 | Unknown id, unknown join target, empty label, motif id clashing with a dated one | fixture lines | import stops, naming the line | non-zero exit |
| INV-6 | Re-import | same digests | 0 files written | No error expected |

</frozen-after-approval>

## Code Map

- `tools/grouping/local_group_trial.py` -- read-only starting point: graph parsing (`unique_id` sits in each saying file's header comment), Ollama batch embedding, dated-motif detection. Copy, don't edit. Its dated-motif test looks for `m\d+`, but spike 6 ids are `spike6-m\d+`: fix this in the copy.
- `src/vaderlore/import_sayings.py` -- `VariantGroup` (472) and `read_variant_groups` (486) already read and check `kind` and `contradicts`: reuse the contradiction check, don't write a second. `MOTIF_KINDS` (468). `build_motifs` (950) adds group motifs, then spike 6 motifs (to be replaced); `motifs_turtle` (990) already writes kinds and contradictions, its header text needs updating; `report_other` (1104), `run` (1254). `read_motif_labels` (524) and `Saying.motifs` become unused: remove them, keep the `motif-labels-undated.jsonl` digest.
- `graph/sayings/himmelen-ar-rod-matt-16.ttl`, `the-sky-is-red-matt-16.ttl` -- hand-written, not from the importer, with no `unique_id`, and they carry verdicts. The digest names them by `:hasID`; the importer must accept those two ids and write only their `:hasMotif` links.
- `graph/agents/agents.ttl` -- add `agent:gemini` beside `agent:claude`.
- `graph/ontology/vaderlore.ttl` -- `:Motif` (118) is a `prov:Entity`, so `prov:wasAttributedTo agent:gemini` needs no new term. `:hasMotifKind` (131) and `:contradictsMotif` (138) exist; the comment on `:hasMotifKind` says "at most one".
- `graph/shapes/shapes.ttl:172` -- `:hasMotifKind` has `sh:maxCount 1`; add `sh:minCount 1`, and change the message and header comment (22).
- `src/vaderlore/site.py:614-652` -- already shows each motif, its kind and contradicting motifs; no change needed. `:226` -- a verdict carries over within a motif unless its kind is image or advice, so the "variant has been assessed" lines will change once every motif has a kind.
- Kinds today: 28 of 1,249 dated motifs (all Candlemas); 1,221 need one.
- Tests that break by design: `test_import.py:491,516` (spike 6 motifs), `:532` (every group member is `groupable`: check the `variants-*` digests instead), `:694` (exactly two contradictions: limit to Candlemas pairs); `test_check.py:153,174,189` (motifs with no kind); perhaps `test_verdicts.py:215`.
- `core.autocrlf` is true, so switching branches rewrites graph files with CRLF, which fails `test_committed_files_match_the_importer`.

## Tasks & Acceptance

**Execution:**
- [x] `research/content-volume/scripts/group_undated.py` (uv inline deps: numpy, httpx) -- subcommands `candidates` (stage 1: embed with a cache, build the pool, top-15 pool neighbours and top-5 dated motifs per saying, deterministic BFS batches of ≤120 with ≤40 candidate motifs, each shown with label + 2 member texts), `gemini` (stage 2: per batch, JSON-schema structured output, `--model`, `--batches`/`--pilot`, resumes from saved responses, records `usageMetadata`), `merge` (new motifs with close label/centroid embeddings sent in small sets to Gemini to merge, and contradicting pairs proposed), `loners` (every lone saying with its nearest motifs and nearest lone sayings), `kinds` (Gemini proposes a kind for each dated motif that has none, from its label and sample members), `digest` (writes the digest and prints token totals and cost). Work files and raw responses go to `research/content-volume/imports/grouping/`.
- [x] Pilot: three batches (red sky, an untidy undated topic, one rich in dated motifs), then merge and loners across them, on Gemini 3.8 Flash (`gemini-3.8-flash`, in the API's model list on 2026-12-26; prices looked up at the pilot); show about 10 pilot motifs beside story 3.2 motifs, the average motifs per saying (about 4 means too loose), whether opposites landed apart and double rhymes in both motifs, the real token counts and a full-run cost estimate that covers every step; HALT for owner approval.
- [x] Full run, merge, then `research/content-volume/digests/undated-motifs-gemini.jsonl` -- lines `{"motif","label","kind","unique_ids"}`, `{"join","unique_ids"}`, `{"alone"}`, `{"contradicts":[id,id]}`, `{"motif_kind","kind"}` for dated motifs. A saying may be in several motif and join lines.
- [x] `.gitattributes` -- `graph/** text eol=lf` and the same for the digests, so a branch switch cannot change their bytes.
- [x] `graph/shapes/shapes.ttl`, `graph/ontology/vaderlore.ttl` -- exactly one kind per motif.
- [x] `src/vaderlore/import_sayings.py` -- `read_undated_grouping` validates (pool fully covered, no saying both alone and in a motif, every motif has one known kind, contradicting pairs are known prediction motifs, known ids, join targets are dated group motifs, labels non-empty, ids unique and not clashing, two or more members, no second kind); `build_motifs` adds new motifs (origin `gemini`) and joins, drops the spike 6 path; links to the two hand-written sayings; `motifs_turtle` adds `prov:wasAttributedTo agent:gemini` to new motifs and updates the header; per-language in/none counts in the report and CLI.
- [x] `graph/agents/agents.ttl` -- `agent:gemini`.
- [x] `tests/` -- matrix rows; the tests named in the Code Map.
- [x] Re-import, check, site; owner inspects about 10 new motifs.

**Acceptance Criteria:**
- FR-CNT-04: WHEN the import runs, every pool saying shall appear in the grouping digest, in a motif or as alone.
- FR-CNT-04: WHEN compared with `motifs.ttl` at commit 3e9a30e5, all 1,249 dated motif ids, their 5,164 links and their 28 kinds shall remain.
- FR-CNT-04: WHEN the build check runs, every motif shall have exactly one kind.
- FR-CNT-04: WHEN the import runs, it shall print, per language, the sayings in a motif and in none.
- INV-6: WHEN the import runs twice, the second run shall write 0 files, and `git diff --stat -- 'graph/sayings/*.ttl'` shall show only the deleted files of removed sayings, and u11296.

## Implementation Notes

- 2026-12-26: built directly, not by a subagent (owner: subagents for review only).
- Batches are cut by capped average linkage, not BFS: BFS chains drifted off topic. 56% of a saying's five nearest neighbours share its batch, against 40% for BFS and 28% for halving. 70 batches.
- Pilot (batches 0, 61, 12; merge; loners) run on `gemini-3.8-flash`, thinking medium. Stopped for the owner. Result: `imports/grouping/state-pilot.json`, `pilot-motifs.txt`.
- Owner's notes on the pilot are in `research/content-volume/owner-notes-2026-12-26.md`. 30 sayings removed through `digests/removed-owner.jsonl` (`read_input`). Four more (u02300, u06946, u10063, u00974) wait for the owner: their sources show they are weather sayings that lost their context.
- Gemini now also gets each saying's `gloss` from `sayings.jsonl`, which holds such lost context. The pilot ran without it.
- The pilot did not test merging a split topic: the other half of the red-sky sayings is in batch 4, and no two pilot motifs were the same.

- Merge tested (run `redsky`, batches 0 and 4, with glosses): 3 motifs merged; evening red holds 99 sayings in 12 languages; 4 contradictions. Lone-saying pass not run there.
- Pre-check (`triage`) of the 1,659 not-observable sayings: 625 remove, 7 unsure; it caught 12 of 15 hidden owner removals, but also 35 of 106 the owner left in the pilot. The list for the owner is `imports/grouping/precheck-removals.md`; nothing is removed until the owner answers.
- u11296's translation changed to våtarv in `translations-wide-12.jsonl` (owner).
- 2026-12-26 (owner): removed 601 more sayings the pre-check flagged (`digests/removed-precheck.jsonl`; belief, magic and legends too). 23 fragments went to "further context investigation needed" in the owner notes instead. u13922 was flagged but carries verdicts, so it is held back for the owner; the 7 unsure and the 4 rescued sayings (u02300, u06946, u10063, u00974) stay in.
- Full run: 7,538 sayings to group, 65 batches. Result: 984 new motifs, 237 dated motifs joined, 34 contradictions, 3,985 sayings in a motif, 3,553 alone. 2,233 motifs and 9,737 links in all. Cost $13.67 (approved: about $12); $14.68 with the pilot, red-sky test and pre-check. The lone-saying pass made 47 motifs that no merge pass saw; a local similarity check found no duplicates among them.
- Gemini sometimes answers a motif id together with its label; `bare_ids` cuts it. Before that, the kinds step asked 15 of 21 chunks twice for nothing (about $0.60).
- 2026-12-26 (owner): ten new motifs inspected and approved; u13922 stays with its verdicts. Five corrections to Gemini's result approved: two pairs of motifs merged, two contradictions dropped, one added. They are in `imports/grouping/corrections-full.json`, which `digest` applies. Final: 982 new motifs, 31 contradictions.

## Plan Change Log

- 2026-12-26 (owner, party session): sayings may be in several motifs; motifs may share a prediction, an image or advice; "no new ontology terms" dropped; pilot widened to three batches plus merge; second look at lone sayings added; built after story 6. The plan is still a draft and needs approval before the build.

- 2026-12-26 (after story 6, back to draft): checked against the code and motifs at 3e9a30e5. Counts updated; the two hand-written Matthew 16 sayings added to the pool; "saying files" replaces "files in graph/sayings", since the import report there changes; kinds from story 6 protected; a motif of one and a second kind stop the import; line endings pinned; affected tests named.
- 2026-12-26 (owner's instructions, recorded after review): pool 7,538 after the second removal; u11296's file may change.
- 2026-12-26 (owner, after the pilot): sayings that are not about weather are removed; the rule that saying files stay unchanged gets that one exception.

## Review Triage Log

| # | Finding | Verdict | Route | Evidence |
|---|---|---|---|---|
| 1 | Evening red (fair) and red sunset (storm) are not linked as contradicting | medium | owner | u03947 is only in the storm motif and no contradiction line names it; owner approved the link; added, and the test now checks it |
| 2 | Three contradiction pairs are not opposites (lamb clouds, cuckoo, mountain cloud) | medium | owner | read the members: rain/rain, dry year/bad year, cloud from/cap on mountains; owner approved: one merged, two dropped |
| 3 | Evening red means rain is split over two motifs | medium | owner | 7 and 13 sayings, none shared; owner approved merging them |
| 4 | A saying alone and in a dated motif passes | medium | patch | `placed` held only new motifs and joins; now includes the variant groups, with a test |
| 5 | A missing grouping digest does not stop the import | medium | patch | run() now stops before writing, with a test |
| 6 | u11296's file changed against the frozen rule | low | patch | ordered by the owner; exception written into plan and ticket |
| 7 | Ticket and Intent out of date after the removals | low | patch | both updated |
| 8 | A second `loners` pass overwrites motif ids | medium | patch | ids now carry the pass number; the shipped run had one pass |
| 9 | `digest` prints no cost; no `--model` option | low | patch / reject | digest now ends with `show`; the model stays a constant, nothing uses another |

## Design Notes

- Disjoint batches, then merge: each saying is judged in one batch, where it may get several motifs; the merge pass repairs motifs that BFS cut apart, and the loners pass repairs sayings whose partners were in another batch (the merge pass alone cannot, since it only sees motifs). Gemini sees each saying's original text and its Swedish text; embeddings use the Swedish text only.
- New motif ids: `odat-` plus a slug of the label, numbered on a clash, set once in the digest.
- Contradictions are proposed only for pairs with at least one new motif; two dated motifs are not compared with each other.
- Digest keyed by `unique_id` (`:hasID` for the two hand-written sayings), like story 3.2's variant digests, so a re-import maps lines to saying ids the same way.
- Grouping provenance goes on new motifs only; members that Gemini joins to dated motifs are named in the motif file header, since story 3.2 ruled out per-link provenance.

## Verification

**Commands:**
- `uv run pytest` on `tests/test_import.py`, `test_check.py`, `test_site.py`, `test_verdicts.py`, `test_events.py`, `test_pipeline.py`, at the same time in separate processes -- expected: pass
- `uv run vaderlore-import` twice -- expected: per-language counts; second run 0 files written
- `uv run vaderlore-check` -- expected: 0 problems
- `git diff --stat -- 'graph/sayings/*.ttl'` -- expected: only deletions, one per removed saying
- `uv run vaderlore-site` -- expected: builds; the English "Red sky at night" page lists its Swedish and German variants

**Manual checks:**
- Owner reviews the pilot comparison and later about 10 new motifs.
