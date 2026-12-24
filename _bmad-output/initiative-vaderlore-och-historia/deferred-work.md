- source_plan: tickets/epic-knowledge-graph-foundation/tickets/story-sayings-sources-attestations-and-topics-live-as-turtle-in-git-plan.md
  summary: Turn the English topic texts on sayings and events into a controlled list (an enum, such as a SKOS scheme with sv/en/de labels and Wikidata alignment) once the content is in.
  evidence: Builder's decision at the 2.2 modelling review (2026-12-24) defers the SKOS part of FR-KG-04 until all topics are known.
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-knowledge-graph-foundation/tickets/story-sayings-sources-attestations-and-topics-live-as-turtle-in-git-plan.md`
  resolved: 2026-12-24, builder's decision: no specific licence is needed for new translations; :translationCheckedBy is recorded only if the builder checks one.
  summary: Decide how a new Swedish translation is licensed when the attested original is public domain (for example a separate licence such as CC0 on the translation), and model it.
  evidence: The KJV attestation's dct:license is the Public Domain Mark, which also covers the :swedishText made by agent:claude; PDM is meant for existing public-domain works, not new text (review finding 10, 2026-12-24).

- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-knowledge-graph-foundation/tickets/story-events-dates-with-precision-and-climate-periods-have-a-minimal-model-plan.md`
  summary: Tiers of event sources (seed sheet T1–T3) are kept only in source-file header comments; model them as data when event attestations arrive (FR-HIS-05, epic 6).
  evidence: `:hasTier` applies to verdicts only (2.3); the 2.4 sources record tier and reason in comments, so they cannot be queried or checked.
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-knowledge-graph-foundation/tickets/story-events-dates-with-precision-and-climate-periods-have-a-minimal-model-plan.md`
  summary: Event dates accept only single EDTF dates (day, month, season, year); ranges and uncertain dates (e.g. 1695/1697, 1867/1869) fail the check and must be supported for epic 6 history seeds.
  evidence: `_EDTF_FORMS` in src/vaderlore/check.py; README tells authors to use the start or central year for now.
