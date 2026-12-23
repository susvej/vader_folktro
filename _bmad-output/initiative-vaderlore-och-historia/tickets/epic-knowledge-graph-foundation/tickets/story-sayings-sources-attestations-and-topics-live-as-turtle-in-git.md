---
id: 2
type: story
title: "Sayings, sources, attestations and topics live as Turtle in git and pass a build check"
parent: epic-knowledge-graph-foundation
covers: [FR-KG-01, FR-KG-02, FR-KG-03, FR-KG-04, FR-KG-06, FR-KG-09, NFR-LANG-02, NFR-DUR-01]
related: [RT-07, OQ-09]
okrs: []
invariants: [INV-2, INV-6]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["1.1"]
refined: true
hitl: false
risk: high
---

# Sayings, sources, attestations and topics live as Turtle in git and pass a build check

## Description

The core of the graph: the sayings model and its files in git, with a check run before every build. **Story notes (builder's decision):** :variantOf is symmetric, so no saying or language is the origin; :hasTopic is the joint between the sayings graph and the history graph.

## Requirements

- **FR-KG-01 — One source:** The repository shall hold all site content as Turtle/TriG files, with no other content store.
- **FR-KG-02 — Saying identity:** Each :Saying shall carry one :hasID slug that is unique across the graph.
- **FR-KG-02 — Primary source:** Each :Saying shall link through :hasPrimarySource to a :Source carrying bibliographic datatype properties such as :hasTitle.
- **FR-KG-02 — Verdict hooks:** The ontology shall declare :hasTruthVerdict, :hasTruthComment and :hasPossibleTestMethod on :Saying.
- **FR-KG-03 — Symmetric variants:** The ontology shall declare :variantOf as owl:SymmetricProperty.
- **FR-KG-03 — Variants both ways:** WHEN saying A is asserted :variantOf saying B, a query for variants of B shall return A.
- **FR-KG-04 — Topic scheme:** The graph shall hold topics as a SKOS concept scheme with skos:prefLabel in Swedish and labels in other languages.
- **FR-KG-04 — Wikidata alignment:** WHERE a matching Wikidata item exists, the topic shall carry skos:exactMatch to it.
- **FR-KG-06 — Attestation:** Each :Attestation shall record source, locator, date, original wording with language tag, and Swedish translation.
- **FR-KG-09 — Provenance:** Each saying, attestation and source shall carry a source, a licence and PROV-O provenance.
- **NFR-LANG-02 — Missing tag:** IF a text literal has no language tag, THEN the build check shall fail and name the node.
- **FR-KG-09 — Missing licence:** IF a saying, attestation or source lacks a licence, THEN the build check shall fail and name the node.
- **NFR-DUR-01 — Git master:** The repository shall be the only master copy of the content.
- **NFR-DUR-01 — Commits:** The builder shall make every content change as a git commit.

## Invariants & Boundaries

- Binding invariants: INV-2 (source and licence), INV-6 (git is master)
- Must not change: no triple store or SPARQL endpoint is introduced (P1 decision).
- Out: the directional :derivedFrom (epic-later-ideas); events (story 4); verdict nodes (story 3).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-KG-03 | A Swedish saying asserted :variantOf an English saying | Variants of the English saying include the Swedish one | Automated query test |
| FR-KG-02 | Two sayings with the same :hasID | Build check fails naming both | Negative test |
| NFR-LANG-02 | A rdfs:label with no language tag | Build check fails naming the node | Negative test |
| FR-KG-09 | An attestation with no licence | Build check fails naming the node | Negative test |
| FR-KG-04 | A topic with sv and de labels and a Wikidata match | Check passes; labels returned per language | Automated test |

Verify: Commit a seed saying in Swedish and its English variant with one attestation each; the check passes. Delete one licence triple; the check fails and names the attestation.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-knowledge-graph-foundation/epic-knowledge-graph-foundation.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, section 7.6 (FR-KG-01..06, FR-KG-09), NFR-LANG-02, NFR-DUR-01

## Notes

- Assumption: The IRI base is a placeholder until OQ-09 (domain) is answered; it is replaced before story 5 deploys.
- Assumption: The build check may use SHACL or a script; the builder chooses (not stated in the brief).
