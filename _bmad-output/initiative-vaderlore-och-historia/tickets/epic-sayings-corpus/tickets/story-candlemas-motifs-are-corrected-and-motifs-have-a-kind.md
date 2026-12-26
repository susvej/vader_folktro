---
id: 6
type: story
title: "Candlemas motifs are corrected, and motifs have a kind"
parent: epic-sayings-corpus
covers: [FR-CNT-03, FR-CNT-04]
okrs: []
invariants: [INV-4, INV-6]
context: [_bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-english-and-other-language-sayings-are-in-the-graph-translated-and-linked-as-variants-plan.md]
after: [2]
refined: true
hitl: true
risk: low
---

# Candlemas motifs are corrected, and motifs have a kind

## Description

The owner reviewed the Candlemas (kyndelsmäss) motifs from story 2 and found missing motifs, one misplaced saying and one mistranslation. Most of it is fixed by giving sayings more motifs, not by moving them. To hold motifs that share an image or advice rather than a prediction, the ontology gains two terms. This comes before story 5, so that Gemini works from corrected examples.

## Requirements

- **FR-CNT-04 — Motif kind:** The ontology shall gain `:hasMotifKind`, from a motif to one of three concepts: Förutsägelse (prediction), Bild (image) or Råd (advice).
- **FR-CNT-04 — Contradiction:** The ontology shall gain the symmetric `:contradictsMotif`, between two prediction motifs where the same sign gives opposite outcomes for the same thing (flax and flax, not flax and spring). Where that is not certain, no link is made.
- **FR-CNT-04 — Definition:** The descriptions of `:Motif` and `:hasMotif` shall say that a motif is a shared prediction, image or advice, and that a saying may have several.
- **FR-CNT-04 — Candlemas kinds:** Every Candlemas motif shall have one kind.
- **FR-CNT-04 — New motifs:** The Candlemas sayings shall gain the motifs in the table below, and keep the ones they have.
- **FR-CNT-04 — Misplaced saying:** "Ist Lichtmess sehr kalt, so kommt grössere Kälte nicht bald" shall move from the motif "tö och mildväder bådar ont" to "då är det som kallast och mest vinter".
- **FR-CNT-03 — Translation:** "Wenn Lechtmess is lecht; is de Bûr 'n Knecht" shall have the Swedish translation "Är Kyndelsmäss ljus, får bonden ta tjänst som dräng."
- **FR-CNT-04 — Page:** WHEN a saying belongs to a motif, its page shall show the motif's kind, and link to any motif that contradicts it.

### New Candlemas motifs

| Motif | Proposed kind | Sayings found so far |
| --- | --- | --- |
| Kyndelsmäss: djur tittar ut (björn, varg, grävling, räv) | Bild | About 16 in "klart ger mer vinter", plus those in "björnen river eller lagar sitt ide" and the Italian bear saying |
| Kyndelsmäss: laga handskarna | Råd | 2 (German, Polish), now in "då är det som kallast" |
| Kyndelsmäss: hellre vargen i fållan, eller hustrun på bår, än sol | Bild | 7 (4 wolf, 3 wife), now in "klart ger dåligt år" |
| Kyndelsmäss: spara eller slösa foder | Råd | All sayings about saving, using up, buying or having left fodder, hay and straw, now spread over several motifs, "halva fodret ska finnas kvar" included |
| Kyndelsmäss: takdropp | Bild | Dripping-roof sayings, now in three motifs or none |
| Kyndelsmäss: kallt är bra | Förutsägelse | "Välsignar man ljusen i snö, så vigs palmerna i klöver"; "Är Kyndelsmäss mycket kall, så kommer större köld inte snart"; and those in "storm och snö ger tidig vår" that mention cold |
| Kyndelsmäss: varmt är dåligt | Förutsägelse | Most of "tö och mildväder bådar ont" |
| Kyndelsmäss: kallt är bra och varmt är dåligt | Förutsägelse | "Kyndelsmäss kall, vintern blid: Kyndelsmäss varm, vintern efter påsk"; the bear that builds or destroys its den; "Frost på Kyndelsmäss, lägg foderresterna i gödseln…" |

These motifs hold only for Candlemas, not for cold, warmth or fodder on other days, and their labels say so.

Two dripping-roof sayings (German, Polish) say that the flax will shine. They also belong with the flax sayings.

## Invariants & Boundaries

- Binding invariants: `INV-4` (Swedish), `INV-6` (git is master)
- Must not change: motif identifiers from story 2; no saying leaves a motif, apart from the misplaced one above.
- Must not change: files in `graph/sayings/`, apart from the one retranslated saying.
- Out of scope: kinds for motifs of other days, and the build check that requires a kind on every motif. Story 5 does both.
- Out of scope: red sky and other undated sayings (story 5).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| Several motifs | "Auf Lichtmeß sieht der Schäfer den Wolf lieber im Stalle als die Sonne" | In "klart ger dåligt år" and in the wolf-or-wife motif | Automated query |
| Gloves | The German and Polish glove sayings | Share the motif "Kyndelsmäss: laga handskarna" | Automated query |
| Flax | The two dripping-roof flax sayings | In a flax motif as well as their present one | Automated query |
| Misplaced saying | "Ist Lichtmess sehr kalt…" | In "då är det som kallast och mest vinter", not in "tö och mildväder bådar ont" | Automated query |
| Contradiction | "solsken ger gott lin" and "solsken ger dåligt lin" | Linked with `:contradictsMotif`; each page links to the other motif | Automated query and page check |
| Translation | "Wenn Lechtmess is lecht…" | "Är Kyndelsmäss ljus, får bonden ta tjänst som dräng.", marked as not yet checked | Page check |
| Nothing lost | Story 2's motif file | Same identifiers; only the misplaced saying has left a motif | Automated comparison |
| Must not change | A full import | 1 file changed under `graph/sayings/`; a second import writes 0 files | CLI output and git diff |

Verify: The page for the wolf-in-the-fold saying lists both the bad-year motif and the wolf-or-wife motif. The owner reads through all Candlemas motifs before the story is done.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/epic-sayings-corpus.md, section Requirements
- motifs — _bmad-output/initiative-vaderlore-och-historia/research/content-volume/digests/variants-candlemas.jsonl
- translation — _bmad-output/initiative-vaderlore-och-historia/research/content-volume/digests/translations-candlemas-b.jsonl, unique_id u11681

## Notes

- Decision (2026-12-26, party session): Sayings may be in several motifs, rather than forcing differences.
- Decision (2026-12-26, party session): New ontology terms are allowed.
- Decision (2026-12-26, owner's notes): Cold is good, warm is bad, and both together are three motifs.
- Decision (2026-12-26, party session): "Ist Lichtmess sehr kalt…" goes in "då är det som kallast och mest vinter".
- Decision (2026-12-26, party session): "is de Bûr 'n Knecht" is translated "får bonden ta tjänst som dräng". This is a reading of the saying, not confirmed by a source.
- Decision (2026-12-26, owner): The cold, warm and both-together motifs are for Candlemas specifically, not for any day.
- Decision (2026-12-26, owner): Storm and snow alone do not count as cold; only sayings that mention cold join "kallt är bra".
- Decision (2026-12-26, owner): Contradictions are linked only where we know the two are opposites. An early spring does not mean poor flax.
- Contradictions to link: "solsken ger gott lin" and "solsken ger dåligt lin"; "storm och snö ger tidig vår" and "vinterväder och oväder ger mer vinter". Not linked: thaw giving a good year (milk, butter, peas) and thaw giving poor harvests, since they are not about the same thing.
- Decision (2026-12-26, owner): The hay and fodder sayings are all one motif, whether they give advice or say how much should be left.
