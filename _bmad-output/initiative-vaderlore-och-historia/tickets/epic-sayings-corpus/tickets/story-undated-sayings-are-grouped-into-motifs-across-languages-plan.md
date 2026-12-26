---
title: 'Undated sayings are grouped into motifs across languages'
type: feature
ticket: '5'
created: '2026-12-26'
status: ready-for-dev
baseline_revision: ''
route: full
route_source: auto
risk: medium
review: ''
review_source: ''
lenses_ran: []
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-english-and-other-language-sayings-are-in-the-graph-translated-and-linked-as-variants-plan.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-CNT-04; INV-4, INV-6

**Problem:** After story 3.2, 8,071 of 13,143 sayings belong to no motif, and the 48 spike 6 motifs are thin, so variants of the best-known undated signs ("red sky at night") do not find each other across languages.

**Approach:** Two stages, as the story's Notes decide. Stage 1 (local, free): `bge-m3` in Ollama embeds every saying's Swedish text and cuts the pool (every saying in no story 3.2 group motif, spike 6 members included) into neighbourhood batches, each with its nearest dated motifs as candidates. Stage 2 (Gemini API): per batch, Gemini decides which sayings share a prediction, a distinctive image or advice, which join dated motifs and which stay alone, and writes Swedish labels and motif kinds; a saying may be in several motifs; a merge pass joins matching motifs split across batches, and a second look compares every lone saying with its nearest motifs and other lone sayings. A validator checks the result, which goes into new digests; the importer turns it into motifs.

**Decisions (owner, story Notes, 2026-12-26):** undated sayings may join dated motifs; a saying may be in several motifs; new ontology terms are allowed; "Evening red and morning gray" is the same saying as the evening-red rule; spike 6 motifs are regrouped, not kept; pilot of three batches plus a merge on Gemini 3.8 Flash first, with samples beside story 3.2's motifs, real token counts and a cost estimate, before the full run; the key comes from the Windows user variable GEMINI_API_KEY and never appears in chat, logs or files; the graph records that Gemini grouped the new motifs; the owner inspects about 10 new motifs before done. No Claude subagents do the grouping.

## Boundaries & Constraints

**Always:** INV-4 (Swedish labels, @sv), INV-6 (graph files in git are the master; digests regenerate the motif file). Files in `graph/sayings/` stay byte-identical; `sayings.jsonl` ids and existing digests unchanged; new grouping only in new digest files. `:Motif` + `:hasMotif` for grouping, with `:hasMotifKind` (exactly one per motif) and `:contradictsMotif` (prediction motifs only: same sign, opposite outcome for the same thing; no link when unsure) from story 6. A shared topic word alone never makes a motif. Every dated motif keeps its id and members as story 6 leaves them. Importer deterministic. No date or truth filter. The key is read from `HKCU\Environment` (fallback: process env), sent only in the request header, never printed, logged or saved.

**Never:** No writes in `corpus/`, `tools/`, `research/other-language-sources/`. No pairwise `:variantOf`. No travel routes (story 3.3) or verdict changes (story 4.5). No Claude subagents for grouping. No full Gemini run before the owner has approved the pilot.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-CNT-04 | Red sky at night | English saying, Swedish and German evening-red sayings | one motif holds all three; each page lists the others | No error expected |
| FR-CNT-04 | Several motifs | a rhyme naming both evening red and morning red | in the evening, the morning and the full-rhyme motif; its page lists each motif | No error expected |
| FR-CNT-04 | Opposites | evening red means fair weather / means storm | two motifs linked by `:contradictsMotif` | No error expected |
| FR-CNT-04 | Alone and in a motif | saying listed as alone and in a motif | import stops, naming it | non-zero exit |
| FR-CNT-04 | Motif without a kind | new or dated motif with no kind, or an unknown one | import stops, naming the motif | non-zero exit |
| FR-CNT-04 | Join a dated motif | grouping line `join: <dated id>` | saying gets `:hasMotif` to that dated motif; its old members kept | No error expected |
| FR-CNT-04 | Lone saying | saying listed as alone | no `:hasMotif`; page shows no variants | No error expected |
| FR-CNT-04 | Saying missing from the grouping | pool saying in no line | import stops, naming it | non-zero exit |
| FR-CNT-04 | Unknown id, unknown join target, empty label, motif id clashing with a dated one | fixture lines | import stops, naming the line | non-zero exit |
| INV-6 | Re-import | same digests | 0 files written | No error expected |

</frozen-after-approval>

## Code Map

- `tools/grouping/local_group_trial.py` -- read-only starting point: graph parsing (`unique_id` sits in each saying file's header comment), Ollama batch embedding, dated-motif detection. Copy, don't edit. Its dated-motif test looks for `m\d+`, but spike 6 ids are `spike6-m\d+`: fix this in the copy.
- `src/vaderlore/import_sayings.py` -- `read_variant_groups` (480) is the digest-reader pattern; `build_motifs` (922) adds group motifs, then spike 6 motifs (to be replaced); `motifs_turtle` (959) writes `graph/variants/motifs.ttl` and its header; `report_other` (1066) and `run` (1214) print and report; `read_motif_labels` (498) becomes unused.
- `graph/agents/agents.ttl` -- add `agent:gemini` beside `agent:claude`.
- `graph/ontology/vaderlore.ttl:117` -- `:Motif` is a `prov:Entity`, so `prov:wasAttributedTo agent:gemini` needs no new term. Story 6 adds `:hasMotifKind` and `:contradictsMotif`.
- `graph/shapes/shapes.ttl:163-176` -- already requires a declared motif and an @sv label; add exactly one `:hasMotifKind`.
- `src/vaderlore/site.py:610` -- already lists each motif with its own sayings; story 6 adds the kind and the contradicting motifs.
- `tests/test_import.py:504-535` -- spike 6 motif tests to replace.

## Tasks & Acceptance

**Execution:**
- [ ] `research/content-volume/scripts/group_undated.py` (uv inline deps: numpy, httpx) -- subcommands `candidates` (stage 1: embed with a cache, build the pool, top-15 pool neighbours and top-5 dated motifs per saying, deterministic BFS batches of ≤120 with ≤40 candidate motifs, each shown with label + 2 member texts), `gemini` (stage 2: per batch, JSON-schema structured output, `--model`, `--batches`/`--pilot`, resumes from saved responses, records `usageMetadata`), `merge` (new motifs with close label/centroid embeddings sent in small sets to Gemini to merge, and contradicting pairs proposed), `loners` (every lone saying with its nearest motifs and nearest lone sayings), `kinds` (Gemini proposes a kind for each dated motif that has none, from its label and sample members), `digest` (writes the digest and prints token totals and cost). Work files and raw responses go to `research/content-volume/imports/grouping/`.
- [ ] Pilot: three batches (red sky, an untidy undated topic, one rich in dated motifs), then merge and loners across them, on Gemini 3.8 Flash (model id checked with the API's model list); show about 10 pilot motifs beside story 3.2 motifs, the average motifs per saying (about 4 means too loose), whether opposites landed apart and double rhymes in both motifs, the real token counts and a full-run cost estimate that covers every step; HALT for owner approval.
- [ ] Full run, merge, then `research/content-volume/digests/undated-motifs-gemini.jsonl` -- lines `{"motif","label","kind","unique_ids"}`, `{"join","unique_ids"}`, `{"alone"}`, `{"contradicts":[id,id]}`, `{"motif_kind","kind"}` for dated motifs. A saying may be in several motif and join lines.
- [ ] `src/vaderlore/import_sayings.py` -- `read_undated_grouping` validates (pool fully covered, no saying both alone and in a motif, every motif has one known kind, contradicting pairs are known prediction motifs, known ids, join targets are dated group motifs, labels non-empty, ids unique and not clashing); `build_motifs` adds new motifs (origin `gemini`) and joins, drops the spike 6 path; `motifs_turtle` adds `prov:wasAttributedTo agent:gemini` to new motifs and updates the header; per-language in/none counts in the report and CLI.
- [ ] `graph/agents/agents.ttl` -- `agent:gemini`.
- [ ] `tests/test_import.py` -- matrix rows; replace the spike 6 tests.
- [ ] Re-import, check, site; owner inspects about 10 new motifs.

**Acceptance Criteria:**
- FR-CNT-04: WHEN the import runs, every pool saying shall appear in the grouping digest, in a motif or as alone.
- FR-CNT-04: WHEN compared with the baseline `motifs.ttl`, all dated motif ids (as story 6 leaves them) shall remain with no member lost.
- FR-CNT-04: WHEN the build check runs, every motif shall have exactly one kind.
- FR-CNT-04: WHEN the import runs, it shall print, per language, the sayings in a motif and in none.
- INV-6: WHEN the import runs twice, the second run shall write 0 files, and `git diff --stat graph/sayings` shall be empty.

## Implementation Notes

## Plan Change Log

- 2026-12-26 (owner, party session): sayings may be in several motifs; motifs may share a prediction, an image or advice; "no new ontology terms" dropped; pilot widened to three batches plus merge; second look at lone sayings added; built after story 6. The plan is still a draft and needs approval before the build.

## Review Triage Log

## Design Notes

- Disjoint batches, then merge: each saying is judged in one batch, where it may get several motifs; the merge pass repairs motifs that BFS cut apart, and the loners pass repairs sayings whose partners were in another batch (the merge pass alone cannot, since it only sees motifs). Gemini sees each saying's original text and its Swedish text; embeddings use the Swedish text only.
- Digest keyed by `unique_id`, like story 3.2's variant digests, so a re-import maps lines to saying ids the same way.
- Grouping provenance goes on new motifs only; members that Gemini joins to dated motifs are named in the motif file header, since story 3.2 ruled out per-link provenance.

## Verification

**Commands:**
- `uv run pytest tests/test_import.py` -- expected: pass
- `uv run vaderlore-import` twice -- expected: per-language counts; second run 0 files written
- `uv run vaderlore-check` -- expected: 0 problems
- `git diff --stat graph/sayings` -- expected: empty
- `uv run vaderlore-site` -- expected: builds; the English "Red sky at night" page lists its Swedish and German variants

**Manual checks:**
- Owner reviews the pilot comparison and later about 10 new motifs.
