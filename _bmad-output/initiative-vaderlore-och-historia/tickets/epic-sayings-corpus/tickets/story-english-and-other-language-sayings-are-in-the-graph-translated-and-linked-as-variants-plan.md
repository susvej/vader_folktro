---
title: 'English and other-language sayings are in the graph, translated and linked as variants'
type: feature
ticket: '2'
created: '2026-12-25'
status: ready-for-dev
baseline_revision: '6eac6b6e091f23a267335bc1c0f03a5d89b37cb4'
route: full
route_source: auto
risk: medium
review: ''
review_source: ''
lenses_ran: []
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

**Approach:** Extend story 3.1's importer to every language (same IDs, resolution rules, licences per source), add the cleared non-Swedish sources, attach Swedish translations, and link variants with symmetric `:variantOf`. Figurative rows stay out, as in 3.1.

**Decisions (owner, 2026-12-25):**
- OQ-10: Claude translates each non-Swedish saying's main wording (`:hasText`) into Swedish, English included (about 9,770 sayings). The translation sits on the saying as a separate `@sv` literal with `:translatedBy agent:claude` and no `:translationCheckedBy`, so it reads as not yet checked by a person. Attestations keep only their verbatim original. This needs the model and shape change below.
- Model (follows from OQ-10, additions only): widen `:swedishText` and `:translatedBy` to sayings, as 3.1 widened `:calendarDay`. The shape moves the translation rule from attestations to sayings: a saying whose `:hasText` is not Swedish needs one `:swedishText @sv` and `:translatedBy`; an attestation no longer needs one (relaxing story 2.2's rule; an existing attestation translation, as on Matt. 16, stays valid). The Matt. 16 English saying gets its saying-level translation, as 3.1 added `:observable` to it.
- Variants: Claude groups the dated sayings (day, movable feast, month, season) across all languages by what they predict; every pair inside a group gets one `:variantOf`. Undated sayings keep spike 6's motif links (pairs within a motif). The links are written to their own generated file whose header says they are machine-made and how; no per-link provenance term is added.

## Boundaries & Constraints

**Always:** INV-2 (licence per source and attestation), INV-3, INV-4. Original wording verbatim with its language tag; translation a separate `@sv` literal on the attestation (NFR-LANG-02) with `:translatedBy`. `:variantOf` asserted once per pair, never a direction. Swedish saying IDs and files from 3.1/3.4 unchanged. Importer deterministic. No truth filter, no date filter.

**Never:** No edits to `sayings.jsonl` ids or digests. No writes in `corpus/` or `tools/`. No travel routes or oldest-attestation claims (story 3.3). No verdicts (epic 4). No figurative sayings. Existing ontology terms not changed or removed.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| FR-CNT-04 | Kyndelsmäss and its Candlemas variants | sv, en, de, fr sayings for 2 Feb predicting the same thing | each page lists the others under Varianter | No error expected |
| FR-CNT-03 | A German saying | Wander or Reinsberg row | page shows the German original and the Swedish translation | No error expected |
| FR-CNT-05 | A saying with three attestations | rows with years | attestations listed in date order | No error expected |
| NFR-LANG-02 | Translation inside the original literal | fixture: German saying whose `:hasText` holds both, no separate `@sv` literal | build check fails, naming the saying | non-zero exit |
| NFR-LIC-04 | Row from a source not on 1.2/1.3 sheets | fixture | skipped, listed in the report | No error expected |
| FR-CNT-04 | Variant asserted both ways or to itself | fixture | build check still passes once / fails on self-link | non-zero exit on self-link |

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
- [ ] `graph/ontology/vaderlore.ttl`, `graph/shapes/shapes.ttl`, `graph/sayings/the-sky-is-red-matt-16.ttl` -- widen the two terms; move the translation rule to sayings; reject a `:variantOf` from a saying to itself; add the golden file's saying translation -- per Decisions
- [ ] `src/vaderlore/import_sayings.py` -- tracer first: import the Candlemas (2 Feb) sayings of every language end to end, then widen to all. Take every language; add each cleared 1.2/1.3 source (citation, copy URL, licence, year) to `SOURCES`; write `graph/sayings/<lang>/`; read translations and variant groups (below); a saying with no translation for its current main text stops the import; Swedish output stays byte-identical
- [ ] `research/content-volume/scripts/prep_translate.py` + translation fan-out (subagents, ~700 sayings each) -- `digests/translations-*.jsonl`: `unique_id`, the exact main text translated, Swedish text. Translate faithfully, keep rhyme where easy, never improve the content
- [ ] variant fan-out (subagents, slices by anchor) -- `digests/variants-*.jsonl`: groups of `unique_id`s that predict the same thing for the same day, feast, month or season; every language; singletons omitted
- [ ] `graph/variants/variants.ttl` -- generated by the importer from the groups plus spike 6 motifs for undated sayings; one `:variantOf` per pair
- [ ] `src/vaderlore/daynames.py` -- add the 112 fixed dates the non-Swedish rows bring (243 in all), same source and rule (subagent fetches the sv.wikipedia date articles)
- [ ] `src/vaderlore/site.py` -- show the saying's Swedish translation under its original; attestations in date order (FR-CNT-05)
- [ ] `tests/` -- matrix rows; keep 3.1/3.4 tests pinned to Swedish rows

**Acceptance Criteria:**
- FR-CNT-01: the system shall tag every imported saying text and original text with its source language.
- FR-CNT-03: WHEN the build check runs, every saying whose text is not Swedish shall have one `:swedishText @sv` and `:translatedBy`.
- FR-CNT-04: WHEN the Kyndelsmäss page is opened, it shall list English, German and French Candlemas variants, each showing its original and Swedish.
- INV-4: `vaderlore-check` shall report 0 problems after the import, and no file in `graph/sayings/sv/` shall be renamed or deleted.

## Implementation Notes

## Plan Change Log

## Review Triage Log

## Design Notes

- One importer for every language: the 3.1 rules (IDs, majority wording, class, day names, licences, years) already hold for any language; only `wanted` and the output folder change. Swedish output staying byte-identical is the regression check.
- Translations and variant groups are inputs in `content-volume/`, not edits to the graph, so a re-import regenerates everything. A translation is keyed by `unique_id` and the exact text it translated; when new rows later change a saying's main wording, the import stops and names it, rather than show a stale translation.
- Pairwise links: the largest group is expected in the tens (≈ 800 pairs at 40); acceptable, and symmetric links need no hub.
- Scale risk: about 13,300 sayings and 20,000 attestations; check, site and tests will slow (tests take 11 min today). Measure after the tracer and report.

## Verification

**Commands:**
- `uv run vaderlore-import`, `uv run vaderlore-check`, `uv run pytest`, `uv run vaderlore-site`
