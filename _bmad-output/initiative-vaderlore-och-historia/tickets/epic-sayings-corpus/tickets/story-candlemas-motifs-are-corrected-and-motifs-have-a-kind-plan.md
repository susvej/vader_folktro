---
title: 'Candlemas motifs are corrected, and motifs have a kind'
type: feature
ticket: '6'
created: '2026-12-26'
status: built
baseline_revision: '8b524bc827e88954b53653a8efc57f95cde07224'
route: full
route_source: auto
risk: low
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-english-and-other-language-sayings-are-in-the-graph-translated-and-linked-as-variants-plan.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-CNT-03, FR-CNT-04; INV-4, INV-6

**Problem:** The Candlemas motifs from story 3.2 miss the images and advice that sayings share, hold a misplaced saying, and one saying is mistranslated. The ontology can only say that a motif is one prediction.

**Approach:** Add a motif kind (Förutsägelse, Bild, Råd) and a link between contradicting motifs. Apply the owner's Candlemas notes in the digests, mostly by giving sayings more motifs, and re-import.

**Decisions (owner, 2026-12-26):**
- `kyndelsmass-to-badar-ont` becomes the "varmt är dåligt" motif: same id, new label "Kyndelsmäss: varmt är dåligt, tö och mildväder bådar ont". No second motif beside it.
- Two sayings leave it: u11663 to `kyndelsmass-kallaste-tiden` and "kallt är bra", u09756 to "kallt är bra". The three "both" sayings are in "varmt är dåligt", "kallt är bra" and "both".
- The dripping-roof flax sayings (u00248, u11679) get their own motif, "Kyndelsmäss: takdropp ger gott lin", and keep the motifs they have.

## Boundaries & Constraints

**Always:** INV-4 (Swedish labels and page text), INV-6 (graph files in git are the master; digests regenerate the motif file). Existing motif ids stay. New motif labels open with "Kyndelsmäss:". `:contradictsMotif` only between prediction motifs where the same sign gives opposite outcomes for the same thing; no link when unsure.

**Never:** Kinds for other days' motifs, or a check that requires a kind (story 3.5). Undated sayings (story 3.5). Changes to `sayings.jsonl`, or to any saying file but the retranslated one. Gemini calls.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-CNT-04 | Several motifs | u08246, wolf in the stable | in `klart-ger-daligt-ar` and the wolf-or-wife motif; page lists both with their kind | No error expected |
| FR-CNT-04 | Misplaced | u11663, "sehr kalt" | in `kallaste-tiden` and "kallt är bra", not in `to-badar-ont` | No error expected |
| FR-CNT-04 | Both halves | u10538, "kall, vintern blid; varm, vintern efter påsk" | in the warm, the cold and the both motif | No error expected |
| FR-CNT-04 | Contradiction | sun gives good / poor flax | linked; each saying's page shows the other motif and links to its sayings | No error expected |
| FR-CNT-04 | Bad digest | unknown kind; contradiction with an unknown, same or non-prediction motif | import stops, naming file, line and motif | non-zero exit |
| FR-CNT-03 | Translation | u11681 | "Är Kyndelsmäss ljus, får bonden ta tjänst som dräng."; still marked unchecked | No error expected |
| INV-6 | Re-import | same digests | 0 files written | No error expected |

</frozen-after-approval>

## Code Map

- `research/content-volume/digests/variants-candlemas.jsonl` -- 20 motifs, one JSON line each; add `kind` and optional `contradicts`. `translations-candlemas-b.jsonl:66` -- u11681.
- `src/vaderlore/import_sayings.py` -- `VariantGroup` (469), `read_variant_groups` (480), `Motif` (900), `build_motifs` (922), `motifs_turtle` (959, header text too), `report_other` (1066). Other digests have no `kind`: keep it optional.
- `graph/ontology/vaderlore.ttl:117-127` -- `:Motif`, `:hasMotif`. Pattern to copy: `:hasTestabilityClass` with its scheme in `graph/schemes/verdicts.ttl:130` and `sh:in` in `graph/shapes/shapes.ttl:104`. The loader reads every `.ttl` under `graph/`.
- `src/vaderlore/site.py:609` `variants` -- one block per motif. Motifs have no page of their own. `tests/test_site.py:443` expects "Motiv: Kyndelsmäss: ".
- `tests/conftest.py:28` `make_small_graph` -- drops motifs outside its selection; it must also drop `:contradictsMotif` links to them.
- `graph/sayings/` also holds the import reports, which will change.

## Tasks & Acceptance

**Execution:**
- [x] `graph/ontology/vaderlore.ttl`, `graph/schemes/motifs.ttl`, `graph/shapes/shapes.ttl` -- the two terms, the three kinds, the wider `:Motif` and `:hasMotif` descriptions; a motif has at most one kind, from the scheme, and contradicts only a declared motif
- [x] `src/vaderlore/import_sayings.py` -- read, validate and write `kind` and `contradicts`
- [x] the two digests -- memberships per Design Notes, kinds, contradictions, the translation
- [x] `src/vaderlore/site.py` -- the kind beside each motif label; "Andra sade tvärtom" with the contradicting motif and links to its sayings
- [x] `tests/` -- matrix rows; `conftest.py`
- [x] re-import, check, site
- [x] owner reads all Candlemas motifs (approved 2026-12-26)

**Acceptance Criteria:**
- FR-CNT-04: WHEN the import runs, every `kyndelsmass-*` motif shall have exactly one kind.
- FR-CNT-04: WHEN compared with the baseline `motifs.ttl`, no motif id shall be missing, and the only `:hasMotif` links missing shall be u11663 and u09756 to `kyndelsmass-to-badar-ont`.
- INV-6: WHEN the import has run, exactly one saying file shall differ from the baseline.

## Implementation Notes

- New motif ids: `kyndelsmass-` + `djur-tittar-ut`, `laga-handskarna`, `hellre-varg-eller-bar-an-sol`, `spara-eller-slosa-foder`, `takdropp`, `kallt-ar-bra`, `kallt-ar-bra-varmt-ar-daligt`, `takdropp-ger-gott-lin`.
- Digest fields: `kind` (`prediction`, `image`, `advice`) and `contradicts` (a list of motif ids; stating one side is enough).
- "En variant har bedömts" on a saying's page ignores motifs of kind image or advice; motifs with no kind still count.

## Plan Change Log

## Review Triage Log

| Lens | Finding | Verdict | Route | Evidence |
|---|---|---|---|---|
| quick | `site.py` `assessed_by_motif`: a verdict carries over a shared image to sayings that predict something else | medium | patch, fixed | u02335 has a verdict and joined `djur-tittar-ut`; u00255, u00378, u09748 and u10545 would have shown it. After the fix none of the four pages does, and u04533, which shares the prediction, still does. Tested in `test_verdicts.py`. |
| quick | `site.css`: `.contradicts` has no style | low | patch, fixed | Only `.motif` had a rule; both now share it. |

## Design Notes

Members of the new motifs, by `unique_id`:
- **djur tittar ut** (Bild, 23): u02335 u03345 u04533 u04534 u07541 u07543 u07544 u08247 u08248 u08249 u09747 u09749 u09751 u10543 u10544 u11684 u11685 u11686 u11689 u00255 u00378 u09748 u10545
- **laga handskarna** (Råd, 2): u00249 u11659
- **hellre vargen i fållan, eller hustrun på bår, än sol** (Bild, 7): u00258 u00259 u02803 u08246 u02528 u09740 u10539
- **spara eller slösa foder** (Råd, 20): u00090 u00091 u09659 u09660 u00246 u00254 u04528 u04531 u03345 u07544 u07930 u08243 u08244 u09741 u10543 u11672 u11673 u11687 u12266 u14140
- **takdropp** (Bild, 14): u00247 u00248 u00250 u03599 u03603 u06369 u06499 u06589 u06727 u07015 u09759 u09760 u11679 u13596
- **kallt är bra** (Förutsägelse, 6): u09756 u11663 u08242 + the three "both" sayings
- **kallt är bra och varmt är dåligt** (Förutsägelse, 3): u10538 u09748 u00254
- **takdropp ger gott lin** (Förutsägelse, 2): u00248 u11679

Kinds of the 20 present motifs: `bjornen-ide` and `larkan-sjunger` Bild, `halva-fodret-kvar` Råd, the rest Förutsägelse. Contradictions: `sol-ger-gott-lin` / `sol-ger-daligt-lin`; `storm-ger-tidig-var` / `ovader-ger-mer-vinter`.

## Verification

**Commands** (test files run at the same time, in separate processes):
- `uv run pytest tests/test_import.py`, `tests/test_check.py`, `tests/test_site.py`, `tests/test_verdicts.py`, `tests/test_events.py`, `tests/test_pipeline.py` -- expected: pass
- `uv run vaderlore-import` twice -- expected: second run writes 0 files
- `uv run vaderlore-check` -- expected: 0 problems
- `uv run vaderlore-site` -- expected: builds; the page for u08246 lists both motifs
