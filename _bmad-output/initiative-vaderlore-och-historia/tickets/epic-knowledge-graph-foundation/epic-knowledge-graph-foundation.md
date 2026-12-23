---
type: epic
title: "Sayings, verdicts and events live as Turtle files in git under one model, and a static site built from them is live"
parent: initiative-vaderlore-och-historia
covers: [E2]
okrs: []
invariants: [INV-1, INV-2, INV-4, INV-5, INV-6, INV-7]
sources:
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/epic-outline.md
  - _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/ideas.md
companions: []
after: []
refined: true
risk: high
---

# Knowledge graph foundation, published as pages

## Description

The ontology and its files: sayings, sources, attestations, topics, verdicts and events, with PROV-O and a licence on everything, kept as Turtle/TriG in git. No triple store or SPARQL endpoint in P1: a static site is generated from the files at build time, and the last story puts that site live.

## Outcome

The builder adds a saying or an event to the Turtle files, commits it, and its page appears on the public site with source and licence shown.

## Invariants

- Binding: INV-1, INV-2, INV-4, INV-5, INV-6, INV-7 — see the initiative.

## Requirements

- **RT-07 — Weather data modelling:** The builder shall decide whether measurements live in the graph or are referenced, after reviewing reusable weather vocabularies.
- **FR-KG-01 — Single source of truth:** The graph files shall be the single source the website renders in P1.
- **FR-KG-02 — Sayings core model:** The model shall define :Saying with :hasID, :hasPrimarySource to :Source with bibliographic properties, :hasTopic, :hasTruthVerdict, :hasTruthComment and :hasPossibleTestMethod.
- **FR-KG-03 — Symmetric variants:** The model shall declare :variantOf as owl:SymmetricProperty, asserting no origin or older saying.
- **FR-KG-04 — Topics are the joint:** The model shall connect sayings and events through shared :hasTopic values from a multilingual SKOS concept scheme.
- **FR-KG-05 — Verdict node:** The model shall represent each verdict as its own node with value, conditions, basis, attribution and date.
- **FR-KG-06 — Attestation node:** The model shall represent each first-hand occurrence as an :Attestation with source, locator, tagged original wording, date and Swedish translation.
- **FR-KG-09 — Provenance:** The model shall attach PROV-O provenance, source and licence to every saying, attestation, data series and external verdict.
- **FR-KG-10 — Climate periods:** The model shall link climate periods to events and sayings only through a cited source.
- **FR-TST-02 — Tiers in the model:** The model shall store each external verdict's T1–T3 tier with its reason and confirmer.
- **FR-TST-04 — Verdict scale:** The model shall hold the four verdict values as a SKOS scheme.
- **FR-TST-05 — Ordagrant and Testbart:** The model shall store a literal claim and a testable claim for each tested saying.
- **FR-TST-06 — Testability class:** The model shall store one of four testability classes per saying.
- **FR-TST-11 — Several verdicts:** The model shall allow several attributed verdicts per saying.
- **FR-HIS-02 — Date precision:** The model shall store each event's date with its precision: day, month and year, season, or year.
- **FR-HIS-06 — Evidence type:** The model shall store the evidence type of each event claim.
- **NFR-LANG-02 — Language tags:** The build check shall reject any text literal without a language tag.
- **NFR-LIC-01 — Source and licence shown:** Every saying, data series and external verdict page shall show its source and licence.
- **NFR-DUR-01 — Git master:** The Turtle/TriG files in git shall be the master copy; the site shall be rebuildable from them alone.
- **FR-WEB-03 — Stable pages:** The site shall serve a page per saying and per event at a stable URL built from its ID, and each IRI shall resolve to its page.
- **FR-WEB-08 — Om sajten / Källor:** The site shall show an Om sajten / Källor page acknowledging SMHI's Kuriosa om väder and listing every source, dataset and licence.
- **FR-WEB-09 — Corrections channel:** Every page shall offer an email link for sending corrections to the builder.
- **NFR-LANG-01 — Swedish interface:** The site shall present its interface in Swedish.
- **NFR-ACC-01 — No login:** The site shall require no login or account.
- **NFR-ACC-02 — Ordinary browser:** The site shall work in ordinary browsers on phone and desktop without an app install.
- **NFR-PRIV-01 — No tracking:** The site shall include no analytics or tracking scripts.
- **NFR-COST-01 — Low cost:** The site shall run on the hosting chosen in spike 1.5 within its recorded monthly cost.

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved |
| --- | --- | --- | --- | --- |
| 1 | Weather data modelling spike | RT-07 | — | — |
| 2 | Sayings core model in git, with build check | FR-KG-01, FR-KG-02, FR-KG-03, FR-KG-04, FR-KG-06, FR-KG-09, NFR-LANG-02, NFR-DUR-01 | INV-2, INV-6 | — |
| 3 | Verdict and testing model | FR-KG-05, FR-TST-02, FR-TST-04, FR-TST-05, FR-TST-06, FR-TST-11 | INV-1, INV-2 | — |
| 4 | Event model, minimal and local | FR-KG-04, FR-KG-10, FR-HIS-02, FR-HIS-06 | INV-1, INV-2 | — |
| 5 | First live slice | FR-WEB-03, FR-WEB-08, FR-WEB-09, NFR-LIC-01, NFR-LANG-01, NFR-ACC-01, NFR-ACC-02, NFR-PRIV-01, NFR-COST-01, NFR-DUR-01 | INV-2, INV-4, INV-5, INV-6, INV-7 | — |

## Done when

- A seed set of sayings in at least two languages and one event pass the build check and appear as pages on the live site.
- Querying variants of a saying from either side returns the other (symmetric :variantOf).
- A saying and an event sharing a topic are reachable from each other through that topic.
- The live site is rebuilt from a fresh clone of the git repository alone.

## Boundaries

- Non-goal: a triple store or SPARQL endpoint in P1 (decision 2026-12-23).
- Non-goal: a reused event ontology (FR-KG-07) and a formal date model (FR-KG-08); both moved to P2, epic-kerstins-agent.
- Non-goal: the optional directional :derivedFrom (FR-KG-03 Could part); epic-later-ideas.
- Non-goal: the daily experience, browsing and filters; epic-website-experience.
- Touch point: DCAT descriptions of data series — modelled in epic-weather-data-pipeline story 1 after spike 1 here.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/initiative-vaderlore-och-historia.md, section Capabilities
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, sections 7.6, 7.3, 8

## Notes

- Decision (2026-12-23): Builder's story note kept — :variantOf is symmetric and :hasTopic is the joint between the sayings and history graphs (FR-KG-03, FR-KG-04).
- Decision (2026-12-23): The first live slice sits here, not in epic-website-experience, so the site exists early and epic order stays acyclic.
- Decision (2026-12-23): P1 uses a minimal local event class; FR-KG-07 and FR-KG-08 move to P2.
- Parked: FR-KG-07, FR-KG-08 — moved to P2 (epic-kerstins-agent), decision 2026-12-23.
- Open question: OQ-09 — the domain sets the IRI base; story 2 uses a placeholder base until it is known. Owner: the builder.
- Open question: No UX design exists for the site; the builder decides layout in story 5 unless Sally (UX) is brought in. Owner: the builder.
