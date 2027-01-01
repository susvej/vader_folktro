---
type: epic
title: "Kerstin converses in Swedish with an agent grounded in the locked graph, behind a secret link"
parent: initiative-vaderlore-och-historia
covers: [E9]
okrs: []
invariants: [INV-1, INV-4, INV-6]
sources:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/epic-outline.md
companions: []
after: [epic-operations-privacy-compliance]
refined: false
risk: high
---

# Kerstin's conversational agent (P2)

## Description

Phase 2, built only after the gate (FR-AGT-10): a separate product grounded in the same graph. No stories until Kerstin approves the site and the content is locked.

## Outcome

Kerstin talks with the agent as an expert colleague in Swedish, gets only sourced answers, and records corrections into the graph.

## Scope (from the brief, not yet sliced)

- Behaviour: FR-AGT-01 to FR-AGT-06, FR-AGT-09 (Swedish, grounded, no invention, "det vet jag inte", three kinds of statement, collegial tone, quote check, holidays tied to nature).
- Access and writing: FR-AGT-07 (SPARQL Update, staging graph proposed, OQ-02), FR-AGT-08 (secret link), NFR-SEC-01 (rate limits, spending cap), NFR-DUR-02 (nightly export of writes to git).
- Moved here from P1 (decision 2026-12-23): FR-KG-07 (reuse an existing event ontology), FR-KG-08 (formal date model, EDTF or OWL-Time) and spike RT-08 (event ontology, date model, place source).
- Infrastructure the agent needs: a triple store and SPARQL endpoint loaded from the git files (none exist in P1).

## Done when

- To be set when the epic is refined after the gate.

## Boundaries

- Non-goal: a public agent (brief section 6).
- Non-goal: any work before the gate.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/initiative-vaderlore-och-historia.md, section Capabilities
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, section 7.8, section 12 (RT-08)

## Notes

- Decision (2026-12-23): Epic only; stories wait for the gate.
- Open question: OQ-02 — agent writes to a staging graph for review (proposed) or straight into the main graph. Owner: the builder.
- Open question: OQ-04 — the LLM API budget. Owner: the builder.
- Decision (2026-12-31): The builder wants a small trial before the gate: a NotebookLM notebook for Kerstin only, read-only, no record of corrections, at zero or a few dollars. Sources are made by tools/notebooklm_export.py. The full agent still waits for the gate.
