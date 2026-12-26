---
id: 8
type: story
title: "Sayings that share an idea are gathered under parent motifs, such as rain in sunshine"
parent: epic-sayings-corpus
covers: [FR-CNT-04]
okrs: []
invariants: [INV-4, INV-6]
context: [_bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-undated-sayings-are-grouped-into-motifs-across-languages-plan.md]
after: [5, 6]
refined: false
hitl: true
risk: medium
---

# Sayings that share an idea are gathered under parent motifs, such as rain in sunshine

## Description

After story 5, 3,553 of 12,512 sayings belong to no motif, and 946 motifs have only two sayings. Many of them are not alone in their idea, only in their wording or image. "När soln skiner då det regnar, så kommer en sjöman hem" (Hildebrandsson 1883, Kalmar) is a singleton, yet it is one of many folk explanations of rain in sunshine: when it rains while the sun shines, something unusual is happening somewhere. The graph already holds that family as separate motifs: "djävulen slår sin hustru", "djävulen slår sin mormor", "häxan kärnar smör", "häxorna bakar pannkakor", "en skräddare kommer till himlen", "herden gläder sig", "marknad i helvetet". Shown alone, such a saying is hard to understand; shown in its family, it explains itself.

This story adds parent motifs: a motif that gathers motifs, and single sayings, sharing a broader idea. It builds the first one, "Regn i solsken: något ovanligt händer", and searches the singletons and small motifs for other large families of the same kind.

## Requirements

- **FR-CNT-04 — Parent link:** The ontology shall gain a link from a motif to a broader parent motif (for example `:broaderMotif`); a motif may have one or more parents, and a parent is itself a `:Motif` with a Swedish label and a kind.
- **FR-CNT-04 — Rain in sunshine:** The parent motif "Regn i solsken: något ovanligt händer" shall gather every rain-in-sunshine motif (the seven above and any others found), and the sayings of that idea that are in no motif, the sailor saying included, through `:hasMotif`.
- **FR-CNT-04 — Children kept:** Every existing motif shall keep its identifier, label, kind and members; a parent adds links, it moves nothing.
- **FR-CNT-04 — Other families:** The builder shall search the singletons and the motifs of two or three sayings for other families that share a broader idea, and propose them to the owner with their size and examples.
- **FR-CNT-04 — Owner approves families:** Only families the owner approves shall enter the graph.
- **FR-CNT-04 — Page:** WHEN a saying's motif has a parent, its page shall name the parent and list the parent's other motifs and sayings, grouped by motif.
- **FR-CNT-04 — Report:** The import shall report the number of parent motifs, the motifs and sayings under them, and how many singletons are left, per language.

## Invariants & Boundaries

- Binding invariants: `INV-4` (Swedish), `INV-6` (git is master)
- Must not change: motif identifiers and memberships from stories 2, 5 and 6; saying files in `graph/sayings/` stay byte-identical.
- Must not change: no saying is removed or filtered (FR-CNT-02).
- Boundary: a parent gathers a shared idea (an explanation, a belief, a kind of sign), not merely a shared topic; "everything about wind" is not a family.
- Boundary: this story comes before story 7, which freezes the sayings.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| Rain in sunshine | "När soln skiner då det regnar, så kommer en sjöman hem" | Linked to the parent; its page shows the devil, witch, tailor and other rain-in-sunshine sayings, grouped by motif | Manual page check |
| Children kept | The motif file before and after | Same motif ids and members; only parent links added | Automated comparison |
| Other families | The search over singletons and small motifs | A list of proposed families, each with size, languages and examples, shown to the owner | Owner review |
| Swedish label | Any parent motif | Label tagged @sv, kind set | Build check (SHACL) |
| Report | A full import | Parent count, members, singletons left per language | CLI output |
| Must not change | A full import | 0 files changed under `graph/sayings/`; a second import writes 0 files | CLI output and git diff |

Verify: Open the sailor saying's page: it shows that rain in sunshine is explained in many ways across languages, and lists them.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/epic-sayings-corpus.md, section Requirements
- story 6 — motif kinds (Förutsägelse, Bild, Råd) and the rule that a saying may have several motifs

## Notes

- Decision (2026-12-26): The owner asked for this story after finding the sailor saying hard to understand on its own.
- Decision (2026-12-26): Following `CLAUDE.md`, the search for families uses the cheapest method that keeps quality, and the options are shown to the owner before the plan is approved. Proposed method:
  1. Script, free: families already visible in motif labels with a shared prefix, such as "Regn i solsken: …".
  2. Local `bge-m3`, free: embed the singletons, the small motifs' members and all motif labels, and cluster at a looser distance than story 5 used, to find ideas shared across different images. It only proposes; it confuses opposites and different saints' days.
  3. Gemini: judges each proposed family (one shared idea or not, which members belong) and writes the Swedish parent label.
  4. Owner: approves the families before import.
- Open question: whether the parent needs its own kind (for example "Förklaring" or "Tro") or uses Bild. The builder proposes; the owner decides.
- Related: sayings that are hard to understand even within a family may need a short explanation (NFR-UX-01, about 100 words); finding and writing those is a separate story.
