---
id: 5
type: story
title: "Undated sayings are grouped into motifs across languages"
parent: epic-sayings-corpus
covers: [FR-CNT-04]
okrs: []
invariants: [INV-4, INV-6]
context: [_bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-english-and-other-language-sayings-are-in-the-graph-translated-and-linked-as-variants-plan.md]
after: [2, 6]
refined: true
hitl: true
risk: medium
---

# Undated sayings are grouped into motifs across languages

## Description

After story 2, 8,071 of the 13,143 sayings belong to no motif, most of them undated weather signs such as "red sky at night". This story groups them into motifs by the prediction, image or advice they share, not by date, so that variants of the best-known sayings find each other across languages. Story 3 (how sayings travelled) and story 4.5 (spread everywhere, yet not true) build on these motifs.

## Requirements

- **FR-CNT-04 — Every saying assessed:** The builder shall assess every saying that belongs to no motif, in every language, for a motif.
- **FR-CNT-04 — What a motif shares:** The builder shall put two sayings in the same motif only when they share the same prediction, the same distinctive image or phrase, or the same advice; a shared topic word is not enough.
- **FR-CNT-04 — Several motifs:** WHERE a saying fits several motifs, the builder shall link it to each of them.
- **FR-CNT-04 — Opposites apart:** The builder shall keep sayings where the same sign gives opposite outcomes in separate prediction motifs, linked with `:contradictsMotif` only when both predict the same thing (flax and flax, not flax and spring).
- **FR-CNT-04 — Motif kind:** Every motif, dated ones included, shall have exactly one kind: Förutsägelse, Bild or Råd.
- **FR-CNT-04 — Loners checked again:** The builder shall compare every saying first marked alone with its nearest motifs and nearest other lone sayings before it stays alone.
- **FR-CNT-04 — Not date-bound:** The builder shall group sayings without requiring that they carry a date.
- **FR-CNT-04 — Join existing motifs:** WHERE a saying fits an existing motif, the builder shall link it to that motif.
- **FR-CNT-04 — Spike 6 regrouped:** The builder shall regroup the sayings of the 48 spike 6 motifs together with the ungrouped sayings.
- **FR-CNT-04 — Dated motifs kept:** The importer shall keep the identifier and existing members of every dated motif as story 6 leaves them.
- **FR-CNT-04 — Lone sayings:** IF a saying shares no prediction, image or advice with any other saying, THEN the builder shall leave it outside every motif.
- **FR-CNT-04 — Swedish label:** Each new motif shall carry a Swedish label naming what its sayings share.
- **FR-CNT-04 — Variant page:** WHEN a saying belongs to a motif, its page shall list the other sayings of each of its motifs, and link to any motif that contradicts them.
- **FR-CNT-04 — Report:** The importer shall report, per language, how many sayings belong to a motif and how many to none.

## Invariants & Boundaries

- Binding invariants: `INV-4` (Swedish), `INV-6` (git is master)
- Must not change: the saying files in `graph/sayings/` stay byte-identical, except those of sayings the owner removes and u11296, whose translation the owner corrected (2026-12-26); motifs live only in the motif file.
- Must not change: `sayings.jsonl` ids and existing digests stay as story 6 leaves them; new grouping goes into new digest files.
- Must not change: `:Motif` and `:hasMotif` stay the way sayings are grouped, extended with the terms from story 6 (`:hasMotifKind`, `:contradictsMotif`); no pairwise `:variantOf` links return.
- Must not change: no saying is removed or filtered, on date or on truth (FR-CNT-02). The owner removed 631 that are not weather sayings (2026-12-26).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| Every saying assessed | The 8,171 sayings to group (8,071 in no motif, 100 in spike 6 motifs) | Each appears in the new grouping digests, with one or more motifs or marked as alone | Automated count |
| Shared prediction | The English "Red sky at night" saying | Its motif holds the Swedish and German evening-red sayings | Manual page check |
| Several motifs | "Aftonrodnad gör morgon söt, och morgonrodnad gör tröjan blöt" | In the evening-red motif, the morning-red motif and the motif for the full rhyme | Automated query |
| Same saying | "Evening red and morning gray will set the traveller on his way" | In the evening-red motif | Automated query |
| Opposites apart | "Röd himmel efter solnedgång bådar storm" | Not in the evening-red fair-weather motif; the two motifs contradict each other | Automated query |
| Motif kind | Any motif | Exactly one kind | Build check (SHACL) |
| Join existing motifs | An undated saying that states a dated motif's rule | Linked to that dated motif | Automated query on a chosen example |
| Dated motifs kept | The dated motifs as story 6 leaves them | Same identifiers, no member lost | Automated comparison with the story 6 motif file |
| Lone sayings | A saying that shares nothing with another | No `:hasMotif` link; page shows no variants | Automated query |
| Swedish label | Any new motif | Label is tagged @sv | Build check (SHACL) |
| Report | A full import | Counts in and out of motifs, per language | CLI output |
| Must not change | A full import | 0 files changed under `graph/sayings/`, except for the owner's removals and u11296; a second import writes 0 files | CLI output and git diff |

Verify: Open the English "Red sky at night" saying page: it lists the Swedish and German sayings with the same rule as variants, each with its Swedish text.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/epic-sayings-corpus.md, section Requirements
- plan — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-english-and-other-language-sayings-are-in-the-graph-translated-and-linked-as-variants-plan.md, owner decisions on the motif model

## Notes

- Decision (2026-12-26): Undated sayings may join existing motifs when they state the same rule.
- Decision (2026-12-26): The 48 spike 6 motifs are regrouped with the rest, not kept as they are.
- Decision (2026-12-26): The build starts in a fresh usage window with nothing else running, because the grouping is a large job.
- Decision (2026-12-26): This story is built next after story 4.1, before story 3.
- Decision (2026-12-26): As in story 2, the owner inspects a sample of about 10 new motifs before the story is done.
- Decision (2026-12-26): Google Gemini does the grouping through the Gemini API, to save Claude usage; Claude writes the batch script and a validator, then imports and checks the result.
- Decision (2026-12-26): The grouping runs in two stages, to cut the paid part. Stage 1, free and local: the embedding model `bge-m3` in the local Ollama (`http://localhost:11434/api/embed`) embeds every saying's Swedish text (`:swedishText`, else `:hasText`), and for each saying to be grouped lists its nearest sayings and nearest dated-motif members as candidates. Stage 2, Gemini: decides on these small candidate sets which sayings state the same rule, which join a dated motif, which stay alone, and writes the Swedish labels. Gemini never receives the whole pool at once.
- Decision (2026-12-26): The local stage only proposes candidates and never decides. A trial (2026-12-26) showed why: `bge-m3` embedded all 13,143 sayings in about 3.5 minutes at no cost, and its close matches were mostly right, but it put together opposite rules (early versus late leaf fall), different saints' days (S:t Mårten and S:t Matteus), sun ring and moon ring, and figures of speech with no prediction. At a cosine distance of 0.15 it grouped only 1,158 of 8,071 sayings, so the candidate lists must be generous (for example the top 10–20 neighbours rather than a fixed threshold). The local `gemma4:e4b` was tried as the judge and got 5 of 8 test pairs right at about 15 seconds a pair, too weak and too slow, so the judge stays Gemini.
- Decision (2026-12-26): Stage 1 includes the members of the 48 spike 6 motifs (motif ids `spike6-m*` in `graph/variants/motifs.ttl`) among the sayings to group; the trial left them out by mistake.
- Decision (2026-12-26): The trial script, a starting point for stage 1, is kept at `tools/grouping/local_group_trial.py` (reads the graph only; run with `uv run`).
- Decision (2026-12-26): The script reads the key from the Windows user variable GEMINI_API_KEY; the key never appears in chat, logs or files.
- Decision (2026-12-26): A pilot batch on Gemini 3.8 Flash runs first; the owner compares its motifs with story 2's and sees the real cost before the full run.
- Decision (2026-12-26): Gemini's output passes the validator (every saying accounted for, no unknown ids, dated motifs intact, Swedish labels) before it enters the graph.
- Decision (2026-12-26): The graph records that Gemini grouped the new motifs, as translations record Claude.
- Decision (2026-12-26, party session): A saying may be in several motifs; differences are not forced. This replaces "one rule, one motif".
- Decision (2026-12-26, party session): "Evening red and morning gray" is the same saying as the evening-red rule, not a rule of its own.
- Decision (2026-12-26, party session): New ontology terms are allowed. Story 6 adds `:hasMotifKind` (Förutsägelse, Bild, Råd) and `:contradictsMotif`; this story uses them on every motif.
- Decision (2026-12-26, party session): The pilot is three batches (red sky, an untidy undated topic, one rich in dated motifs) plus a merge across them. It reports the average number of motifs per saying; a high average (about 4) means the motifs are too loose, and the build stops there.
- Finding (2026-12-26): A rough word search finds 144 evening-red and morning-red sayings to group, 47 of them naming both, so the red-sky sayings do not fit in one batch of 120.
- Finding (2026-12-26): The trial script misses the spike 6 motifs because it looks for ids like `m00275`, while the graph has `spike6-m00275`.
