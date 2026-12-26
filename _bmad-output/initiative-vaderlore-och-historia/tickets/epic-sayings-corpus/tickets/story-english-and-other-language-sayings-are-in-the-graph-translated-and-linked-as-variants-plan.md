---
title: 'English and other-language sayings are in the graph, translated and linked as variants'
type: feature
ticket: '2'
created: '2026-12-25'
status: built
baseline_revision: '6eac6b6e091f23a267335bc1c0f03a5d89b37cb4'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-swedish-sayings-are-in-the-graph-with-attestations-day-names-observable-flag-and-class-plan.md
  - _bmad-output/initiative-vaderlore-och-historia/research/content-volume/brief.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** FR-CNT-01, FR-CNT-02, FR-CNT-03, FR-CNT-04, FR-CNT-05, NFR-LIC-04, NFR-LANG-02; INV-2, INV-3, INV-4

**Problem:** The graph holds 3,508 Swedish sayings and one English one. Spike 6 and story 3.4 left about 9,770 unique non-Swedish weather sayings (de 3,892, en 3,785, fr 525, pl 523, it 234, nl 172, da 163, is 159, fi 112, others ~200) in `sayings.jsonl`, untranslated, and the spike's cross-language motifs link only 585 pairs: the 221 Candlemas sayings fall into 197 motifs, so the Kyndelsmäss page would show almost no variants.

**Approach:** Extend story 3.1's importer to every language (same IDs, resolution rules, licences per source), add the cleared non-Swedish sources, attach Swedish translations, and link variants through a shared `:Motif`. Figurative rows stay out, as in 3.1.

**Decisions (owner, 2026-12-25):**
- OQ-10: Claude translates each non-Swedish saying's main wording (`:hasText`) into Swedish, English included (about 9,770 sayings). The translation sits on the saying as a separate `@sv` literal with `:translatedBy agent:claude` and no `:translationCheckedBy`, so it reads as not yet checked by a person. Attestations keep only their verbatim original. This needs the model and shape change below.
- Model (follows from OQ-10, additions only): widen `:swedishText` and `:translatedBy` to sayings, as 3.1 widened `:calendarDay`. The shape moves the translation rule from attestations to sayings: a saying whose `:hasText` is not Swedish needs one `:swedishText @sv` and `:translatedBy`; an attestation no longer needs one (relaxing story 2.2's rule; an existing attestation translation, as on Matt. 16, stays valid). The Matt. 16 English saying gets its saying-level translation, as 3.1 added `:observable` to it.
- Variants: Claude groups the dated sayings (day, movable feast, month, season) across all languages by what they predict. Undated sayings keep spike 6's motif grouping. The links are written to their own generated file whose header says they are machine-made and how; no per-link provenance term is added.
- Motif (owner, 2026-12-25, replaces pairwise `:variantOf`): each group, dated or a spike 6 motif, becomes one `:Motif` instance with a Swedish label naming what it predicts (e.g. "Kyndelsmäss: klart väder ger mer vinter"; one motif per prediction, not per day), written by Claude in the grouping step. Each member saying gets one `:hasMotif` link to it (more than one allowed when a saying predicts two things). Variants of a saying are the other sayings of its motif(s). `:variantOf` stays in the ontology but is no longer asserted for these groups. New class and property are additions only.

## Boundaries & Constraints

**Always:** INV-2 (licence per source and attestation), INV-3, INV-4. Original wording verbatim with its language tag; translation a separate `@sv` literal on the saying (NFR-LANG-02) with `:translatedBy`. Variant groups expressed as `:Motif` + `:hasMotif`, never pairwise. Swedish saying IDs and files from 3.1/3.4 unchanged. Importer deterministic. No truth filter, no date filter.

**Never:** No edits to `sayings.jsonl` ids or digests. No writes in `corpus/` or `tools/`. No travel routes or oldest-attestation claims (story 3.3). No verdicts (epic 4). No figurative sayings. Existing ontology terms not changed or removed.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-CNT-04 | Kyndelsmäss and its Candlemas variants | sv, en, de, fr sayings for 2 Feb predicting the same thing | each page lists the others under Varianter | No error expected |
| FR-CNT-03 | A German saying | Wander or Reinsberg row | page shows the German original and the Swedish translation | No error expected |
| FR-CNT-05 | A saying with three attestations | rows with years | attestations listed in date order | No error expected |
| NFR-LANG-02 | Translation inside the original literal | fixture: German saying whose `:hasText` holds both, no separate `@sv` literal | build check fails, naming the saying | non-zero exit |
| NFR-LIC-04 | Row from a source not on 1.2/1.3 sheets | fixture | skipped, listed in the report | No error expected |
| FR-CNT-04 | Saying linked to a missing or unlabelled motif | fixture: `:hasMotif` to an undeclared node, and a `:Motif` without a Swedish label | build check fails, naming the saying or motif | non-zero exit |

</frozen-after-approval>

## Code Map

- `src/vaderlore/import_sayings.py` -- 3.1 importer: `wanted` (line 239, `lang == "sv"`), `SOURCES` (Swedish only, line 108+), `resolve` (365), `saying_turtle` / `source_turtle`, `write` (removes stale files carrying its header; deferred-work note: per-importer ownership if a second importer reuses it). Generalise rather than copy: one importer, output `graph/sayings/<lang>/`.
- `graph/sayings/the-sky-is-red-matt-16.ttl` -- golden English saying: attestation with `:swedishText` + `:translatedBy agent:claude`, no `:translationCheckedBy`.
- `graph/shapes/shapes.ttl:221-264` -- every attestation whose original is not Swedish needs `:swedishText` and `:translatedBy` (English included today).
- `graph/ontology/vaderlore.ttl:110` `:variantOf` (symmetric, loader computes the inverse), `:244-263` translation terms.
- `src/vaderlore/site.py:403` attestation block already shows original, translation, translator; `:479` lists variants; check date order of attestations (FR-CNT-05).
- `research/other-language-sources/source-sheet.md`, `research/lore-sources/source-sheet.md` -- clearance and citations for each source id (Inwards, Dunwoody, Garriott, Swainson; Wander, Reinsberg, Müldener, Hellmann, Harrebomée, Mau, Aasen, Wiedemann, Adalberg, Lönnrot, Árnason, Le Roux, Mau).
- `research/content-volume/sayings.jsonl` -- read only; rows carry `gloss` (English), `translation` (source-printed), `motif_id`.
- Scale: ~15,300 non-Swedish attestations; graph grows from 3,508 to ~13,300 sayings. `pytest` takes 11 min today.

## Tasks & Acceptance

**Execution:**
- [x] `graph/ontology/vaderlore.ttl`, `graph/shapes/shapes.ttl`, `graph/sayings/the-sky-is-red-matt-16.ttl` -- widen the two terms; move the translation rule to sayings; add `:Motif` and `:hasMotif`, with a shape requiring a Swedish label on every motif and a declared motif behind every `:hasMotif`; add the golden file's saying translation -- per Decisions
- [x] `src/vaderlore/import_sayings.py` -- tracer first: import the Candlemas (2 Feb) sayings of every language end to end, then widen to all. Take every language; add each cleared 1.2/1.3 source (citation, copy URL, licence, year) to `SOURCES`; write `graph/sayings/<lang>/`; read translations and variant groups (below); a saying with no translation for its current main text stops the import; Swedish output stays byte-identical
- [x] `research/content-volume/scripts/prep_translate.py` + translation fan-out (subagents, ~700 sayings each) -- `digests/translations-*.jsonl`: `unique_id`, the exact main text translated, Swedish text. Translate faithfully, keep rhyme where easy, never improve the content
- [x] variant fan-out (subagents, slices by anchor) -- `digests/variants-*.jsonl`: groups of `unique_id`s that predict the same thing for the same day, feast, month or season, each with a stable motif id and a Swedish label; every language; singletons omitted; group by prediction across languages, Swedish included (the tracer's two largest Candlemas groups held no Swedish saying)
- [x] `graph/variants/motifs.ttl` (replaces `variants.ttl`) -- generated by the importer: one `:Motif` per group and per spike 6 motif of undated sayings, and one `:hasMotif` per member saying
- [x] `src/vaderlore/daynames.py` -- add the 112 fixed dates the non-Swedish rows bring (243 in all), same source and rule (subagent fetches the sv.wikipedia date articles)
- [x] `src/vaderlore/site.py` -- show the saying's Swedish translation under its original; variants from the shared motif, under the motif's label; attestations in date order (FR-CNT-05)
- [x] `tests/` -- matrix rows; keep 3.1/3.4 tests pinned to Swedish rows

**Acceptance Criteria:**
- FR-CNT-01: the system shall tag every imported saying text and original text with its source language.
- FR-CNT-03: WHEN the build check runs, every saying whose text is not Swedish shall have one `:swedishText @sv` and `:translatedBy`.
- FR-CNT-04: WHEN the Kyndelsmäss page is opened, it shall list English, German and French Candlemas variants, each showing its original and Swedish.
- INV-4: `vaderlore-check` shall report 0 problems after the import, and no file in `graph/sayings/sv/` shall be renamed or deleted.

## Implementation Notes

## Plan Change Log

- 2026-12-25, owner: after the Candlemas tracer (1,176 pairs from one 49-saying group), variants move from pairwise `:variantOf` to a `:Motif` per group with one `:hasMotif` per saying; the self-link/both-ways matrix row becomes the missing/unlabelled-motif row. Grouping must include Swedish sayings by prediction. Tracer redone before widening.
- 2026-12-25, owner: motif tracer accepted after visual inspection of the 10 largest motifs; widen to all languages. Árnason (1.3 sheet row IS-3, "owner to confirm") confirmed cleared by the owner.
- 2026-12-25, owner: after the widening (13,143 sayings, 1,289 motifs; full pytest 57 min, check 47 s, site 164 s), before review: site tests run on a small graph with one full-graph site build kept (target pytest ~10–15 min); motif labels must not open with a calendar name for a different saint than the saying names; the other-language report lists movable sayings with no day name, as the Swedish report does; the site build must not leave `site/` missing when the final rename fails on Windows.
- 2026-12-25, owner: the Always line now says the translation goes on the saying, in line with the OQ-10 and Model decisions (review finding 9).

## Review Triage Log

| # | Finding (quick lens, iteration 0) | Verdict | Evidence | Route |
|---|---|---|---|---|
| 1 | Hellmann rows quoted in the 1896 introduction get `:attestedDate 1508` via `text_year` | medium | 33 of 133 taken Hellmann rows (la 13, de 6, en 5, it 4, fr 2, nl 2, grc 1) have the note "Quoted by Hellmann in the introduction; … not the 1508 print" and no year, so `_resolve` gives them 1508 | patch |
| 2 | "Holy Thursday" mapped to Skärtorsdagen | low | Older English "Holy Thursday" is Ascension Day; the one row, a06094 (Inwards p. 64), sits between Easter and Ascension Day | patch |
| 3 | `SourceInfo.cleared()` clears non-Swedish rows from Swedish sources, against docstring and report wording | low | 11 rows (Bondepraktikan 1662/1892 la, Hildebrandsson 1883/1894 de/en/fr/no). Both sources are on the spike 1.2 sheet (S1/S2, S6), so the licence holds; only the stated rule is wrong | patch (wording) |
| 4 | Wander volumes 2 and 5 carry CC0 | medium | Spike 1.3 row G-1 records the DTA CC0 header for vols 1, 3 and 4 only; vols 2 and 5 (1,028 attestations) are public domain by date but their CC0 is unverified (INV-2) | patch |
| 5 | Weekday sayings sit in Claude-made group motifs while `dated` treats them as undated | low | 94 `rorlig-<weekday>` lines in motifs.ttl; `prep_translate.py --variants` skips `not s.dated`, so a rerun would drop them | patch |
| 6 | Saint-name label rule (change log) not enforced in code | low | Current data checked by the lens: all 36 candidate labels name a saint their members name. A validator adds complexity for an unlikely case | reject |
| 7 | `test_candlemas_motif_links_swedish_english_german_and_french` accepts any motif on any day | low | It asserts only that some motif has sv, en, de, fr members | patch |
| 8 | `test_verify_case_red_sky_sayings_carry_their_verdicts` runs SHACL on the full real graph | low | Ends with `check_graph(loaded) == []` on `real_graph`, repeating `test_real_graph_passes` (about 1–2 min) | patch |
| 9 | Frozen "Always" line still puts the translation on the attestation | false (code) | Names no code defect: the code follows the owner's OQ-10 and Model decisions; the stale line is in the human-owned frozen block, flagged to the owner | reject |

## Design Notes

- One importer for every language: the 3.1 rules (IDs, majority wording, class, day names, licences, years) already hold for any language; only `wanted` and the output folder change. Swedish output staying byte-identical is the regression check.
- Translations and variant groups are inputs in `content-volume/`, not edits to the graph, so a re-import regenerates everything. A translation is keyed by `unique_id` and the exact text it translated; when new rows later change a saying's main wording, the import stops and names it, rather than show a stale translation.
- Motif hub instead of pairwise links: the tracer's 49-saying Candlemas group gave 1,176 `:variantOf` pairs; one `:hasMotif` per saying keeps the graph linear in sayings, gives the group a name, and is what 3.3 (travel), 4.5 (verdict on a widespread saying) and 7.4 (variants side by side) build on.
- Scale risk: about 13,300 sayings and 20,000 attestations; check, site and tests will slow (tests take 11 min today). Measure after the tracer and report.

## Verification

**Commands:**
- `uv run vaderlore-import`, `uv run vaderlore-check`, `uv run pytest`, `uv run vaderlore-site`
