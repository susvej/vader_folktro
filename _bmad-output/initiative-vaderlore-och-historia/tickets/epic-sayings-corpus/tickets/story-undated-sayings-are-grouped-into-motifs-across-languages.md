---
id: 5
type: story
title: "Undated sayings are grouped into motifs across languages"
parent: epic-sayings-corpus
covers: [FR-CNT-04]
okrs: []
invariants: [INV-4, INV-6]
context: [_bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-english-and-other-language-sayings-are-in-the-graph-translated-and-linked-as-variants-plan.md]
after: [2]
refined: true
hitl: true
risk: medium
---

# Undated sayings are grouped into motifs across languages

## Description

After story 2, 8,071 of the 13,143 sayings belong to no motif, most of them undated weather signs such as "red sky at night". This story groups them into motifs by the rule they state, not by date, so that variants of the best-known sayings find each other across languages. Story 3 (how sayings travelled) and story 4.5 (spread everywhere, yet not true) build on these motifs.

## Requirements

- **FR-CNT-04 — Every saying assessed:** The builder shall assess every saying that belongs to no motif, in every language, for a motif.
- **FR-CNT-04 — One rule, one motif:** The builder shall put two sayings in the same motif only when they state the same weather rule.
- **FR-CNT-04 — Not date-bound:** The builder shall group sayings without requiring that they carry a date.
- **FR-CNT-04 — Join existing motifs:** WHERE a saying states the rule of an existing motif, the builder shall link it to that motif.
- **FR-CNT-04 — Spike 6 regrouped:** The builder shall regroup the sayings of the 48 spike 6 motifs together with the ungrouped sayings.
- **FR-CNT-04 — Dated motifs kept:** The importer shall keep the identifier and existing members of every dated motif from story 2.
- **FR-CNT-04 — Lone sayings:** IF a saying shares its rule with no other saying, THEN the builder shall leave it outside every motif.
- **FR-CNT-04 — Swedish label:** Each new motif shall carry a Swedish label naming its rule.
- **FR-CNT-04 — Variant page:** WHEN a saying belongs to a motif, its page shall list the other sayings of that motif.
- **FR-CNT-04 — Report:** The importer shall report, per language, how many sayings belong to a motif and how many to none.

## Invariants & Boundaries

- Binding invariants: `INV-4` (Swedish), `INV-6` (git is master)
- Must not change: the saying files in `graph/sayings/` stay byte-identical; motifs live only in the motif file.
- Must not change: `sayings.jsonl` ids and existing digests stay as they are; new grouping goes into new digest files.
- Must not change: the motif model from story 2 (`:Motif` and `:hasMotif`); no pairwise `:variantOf` links return.
- Must not change: no saying is removed or filtered, on date or on truth (FR-CNT-02).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| Every saying assessed | The 8,071 sayings in no motif after story 2 | Each appears in the new grouping digests, with a motif or marked as alone | Automated count |
| One rule, one motif | The English "Red sky at night" saying | Its motif holds the Swedish and German evening-red sayings | Manual page check |
| Join existing motifs | An undated saying that states a dated motif's rule | Linked to that dated motif | Automated query on a chosen example |
| Dated motifs kept | The 1,241 dated motifs from story 2 | Same identifiers, no member lost | Automated comparison with the story 2 motif file |
| Lone sayings | A saying with a unique rule | No `:hasMotif` link; page shows no variants | Automated query |
| Swedish label | Any new motif | Label is tagged @sv | Build check (SHACL) |
| Report | A full import | Counts in and out of motifs, per language | CLI output |
| Must not change | A full import | 0 files changed under `graph/sayings/`; a second import writes 0 files | CLI output and git diff |

Verify: Open the English "Red sky at night" saying page: it lists the Swedish and German sayings with the same rule as variants, each with its Swedish text.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/epic-sayings-corpus.md, section Requirements
- plan — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-english-and-other-language-sayings-are-in-the-graph-translated-and-linked-as-variants-plan.md, owner decisions on the motif model

## Notes

- Decision (2026-12-26): Undated sayings may join existing motifs when they state the same rule.
- Decision (2026-12-26): The 48 spike 6 motifs are regrouped with the rest, not kept as they are.
- Decision (2026-12-26): The build starts in a fresh usage window with nothing else running, because the grouping is a large subagent fan-out.
- Decision (2026-12-26): This story is built next after story 4.1, before story 3.
- Decision (2026-12-26): As in story 2, the owner inspects a sample of about 10 new motifs before the story is done.
- Decision (2026-12-26): Google Gemini does the grouping through the Gemini API, to save Claude usage; Claude writes the batch script and a validator, then imports and checks the result.
- Decision (2026-12-26): The script reads the key from the Windows user variable GEMINI_API_KEY; the key never appears in chat, logs or files.
- Decision (2026-12-26): A pilot batch on Gemini 3.8 Flash runs first; the owner compares its motifs with story 2's and sees the real cost before the full run.
- Decision (2026-12-26): Gemini's output passes the validator (every saying accounted for, no unknown ids, dated motifs intact, Swedish labels) before it enters the graph.
- Decision (2026-12-26): The graph records that Gemini grouped the new motifs, as translations record Claude.
