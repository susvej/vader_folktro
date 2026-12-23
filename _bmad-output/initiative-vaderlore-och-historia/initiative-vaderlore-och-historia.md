---
type: initiative
title: "Kerstin gets a daily, rigorous Swedish site of tested weather lore and weather history, then her own agent"
okrs: []
sources:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/epic-outline.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/ideas.md
companions: []
risk: medium
---

# Väderlore & väderhistoria

## Description

A public Swedish website (P1) of tested weather sayings and weather-that-changed-history stories, built on an RDF knowledge graph kept as Turtle/TriG files in git, followed after a gate by Kerstin's private conversational agent (P2). The project brief is the source of truth: every requirement ID below and in the epics is the brief's ID, unchanged.

## Outcome

Kerstin reads a bite-sized, sourced weather saying and history item each day in Swedish, and passes the anecdotes on; she approves the site, which unlocks P2.

## OKRs

None. The brief (section 2) judges success qualitatively, with no activity tracking: Kerstin likes the site, uses it in the darker months and passes stories on. Her explicit approval is the gate to P2.

## Capabilities

| ID | Capability / Workstream | Owning Children | OKRs Moved |
| --- | --- | --- | --- |
| E1 | Groundwork and prior-work research: what exists and what can legally be used | epic-groundwork-and-prior-work-research | — |
| E2 | Knowledge graph foundation, and the graph published as pages | epic-knowledge-graph-foundation | — |
| E3 | Corpus of sayings in Swedish, English and other languages | epic-sayings-corpus | — |
| E4 | Testing and verdicts | epic-testing-and-verdicts | — |
| E5 | Weather data pipeline | epic-weather-data-pipeline | — |
| E6 | Weather that changed history | epic-weather-that-changed-history | — |
| E7 | Website daily experience | epic-website-experience | — |
| E8 | Operations, privacy and compliance, ending at the gate | epic-operations-privacy-compliance | — |
| E9 | Kerstin's conversational agent (P2) | epic-kerstins-agent | — |
| E10 | Later ideas (Could) | epic-later-ideas | — |

## Invariants

- **INV-1 — Sourced claims:** The site shall publish no factual claim without a stored, cited source (NFR-RIG-01).
- **INV-2 — Source and licence:** Every saying, attestation, data series and external verdict shall carry its source and licence (FR-KG-09, NFR-LIC-01).
- **INV-3 — Build on, don't copy:** IF content would reproduce text or photos from SMHI or another site, THEN the builder shall not publish it (NFR-LIC-02).
- **INV-4 — Swedish:** The interface, analysis and explanations shall be in Swedish (NFR-LANG-01).
- **INV-5 — No user tracking:** The site shall record no visitor activity, guesses or profiles beyond standard server logs (NFR-PRIV-01).
- **INV-6 — Git is master:** The Turtle/TriG files in git shall be the master copy of all content (NFR-DUR-01).
- **INV-7 — Open access:** The website shall work in an ordinary browser without login or app install (NFR-ACC-01, NFR-ACC-02).

## Done when

- Every P1 Must requirement in the brief is delivered by a done story, or carries a dated decision moving or dropping it.
- The site is live, generated from the graph files in git, with Dagens ordspråk and a daily history item for every scheduled day.
- The pre-launch licence, attribution and consent audit passes (INV-2, INV-3).
- A restore from the off-site backup has been tested (INV-6).
- Kerstin has approved the site and the content is locked (the gate, brief section 4).

## Boundaries

- Non-goal: everything in brief section 6 (Won't, this time), including a garden guide, tracking, login, a native app, a public agent and invented narration.
- Non-goal: printable scout material and children's quizzes (OQ-06 out of scope, decision 2026-12-23).
- Non-goal in P1: a triple store or SPARQL endpoint; the site is generated from the Turtle files at build time.
- Touch point: SMHI open data and "Kuriosa om väder" — consumed and cited only; owner: epic-weather-data-pipeline, epic-testing-and-verdicts.

## References

- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
- outline — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/epic-outline.md
- brainstorm log — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/ideas.md

## Notes

- Decision (2026-12-23): Epics E1–E10 follow the epic outline; E9 and E10 are epics only, no stories until the gate.
- Decision (2026-12-23): NFR-ACC-03 (mobile-first) is dropped; the site works on phone and desktop per NFR-ACC-02. A-07 no longer drives design.
- Decision (2026-12-23): NFR-LANG-02, NFR-LIC-04 and NFR-COST-01 are confirmed (were Proposed).
- Decision (2026-12-23): NFR-ACC-04 (accessibility target, A-10) is decided by its own story, epic-website-experience story 1.
- Decision (2026-12-23): OQ-07 answered — the daily schedule is static; a proposal is made and the builder chooses; a saying that fits the day takes top priority.
- Decision (2026-12-23): OQ-03 answered — standard server logs are fine; "no tracking" means no burden or profiling of users.
- Decision (2026-12-23): OQ-06 answered — printable scout material and children's quizzes are out of scope.
- Decision (2026-12-23): OQ-01 — a placeholder label is used for the fourth verdict until epic-knowledge-graph-foundation story 3 decides it.
- Decision (2026-12-23): FR-CNT-10 (365 days) is a target: a schedule proposal re-checked after the content-volume spike (RT-11).
- Decision (2026-12-23): "Keep the graph, drop the infrastructure" — P1 keeps RDF as Turtle/TriG in git and generates the site at build time; no triple store or SPARQL endpoint in P1.
- Decision (2026-12-23): FR-KG-07 (reused event ontology) and FR-KG-08 (formal date model), with RT-08, move to P2 (epic-kerstins-agent); P1 uses a minimal local event class and records each date with its precision (FR-HIS-02).
- Decision (2026-12-23): FR-CNT-09 is a time-boxed story in E3; FR-TST-10 and the optional :derivedFrom (FR-KG-03 Could part) are in E10 only.
- Decision (2026-12-23): Spikes RT-01..RT-04 stay separate; RT-03 with RT-12 and RT-04 with RT-06 are merged; RT-05 sits in E5, RT-09 in E10.
- Decision (2026-12-23): To keep epic order acyclic, the first live slice sits at the end of E2, "spread everywhere, yet not true" sits in E4, and "today compared with the past" sits in E7.
- Decision (2026-12-23): The brief is updated to draft 2 (its section 15) to match these decisions; the brainstorm folder now sits inside this initiative.
- Decision (2026-12-23): Epic files carry no epic-level gates in P1 (E1–E8); each ticket pins its own prerequisites, so independent work can run in parallel. E9 and E10 stay gated on E8.
- Open question: OQ-09 — the site's name and domain; the IRI base and the first deploy wait on it. Owner: the builder.
- Open question: OQ-04 — the hosting budget. Owner: the builder.
- Open question: OQ-08 — what "lock the contents" means and how content changes after the lock. Owner: the builder.
- Open question: OQ-10 — who translates non-Swedish sayings and how a translation's source is recorded. Owner: the builder.
- Open question: OQ-11 — which ways of browsing the site needs. Owner: the builder.
- Open question: No UX design (DESIGN.md / EXPERIENCE.md) exists for the website; without one the builder decides layout and states. Owner: the builder.
