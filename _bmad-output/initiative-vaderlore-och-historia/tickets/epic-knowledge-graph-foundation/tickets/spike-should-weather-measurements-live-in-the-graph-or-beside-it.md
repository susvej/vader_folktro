---
id: 1
type: spike
title: "Should weather measurements live in the graph or beside it?"
parent: epic-knowledge-graph-foundation
covers: [RT-07]
related: [FR-KG-11, FR-DAT-01, A-05]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: []
refined: true
hitl: true
risk: medium
---

# Should weather measurements live in the graph or beside it?

## Description

The brief's hypothesis (A-05, FR-KG-11) is that raw series stay as files or behind an API, described with DCAT, while the graph stores derived results. Waiting on the answer: 2.2 (namespace and file layout), 5.1 (series to derived results).

**Question for deep recon:** How do existing open weather databases model and serve observations and statistical series, and which vocabularies (W3C SOSA/SSN, RDF Data Cube, DCAT, WMO Codes Registry, CF standard names) fit a small graph that stores derived results such as per-date averages and test statistics?

## Approach

1. Run bmad-deep-recon with the question above.
2. Model one derived result (the Uppsala mean temperature for one date) in the two strongest candidates.
3. Choose; record why the others were dropped.

## Acceptance Criteria

1. **Candidate comparison:** Each vocabulary is compared on fit, maturity, tooling and size.
   Verify: _bmad-output/initiative-vaderlore-och-historia/research/weather-data-modelling/
2. **Working example:** One derived result is written in Turtle in the chosen pattern.
   Verify: the example file in the research folder.
3. **Recorded decision:** A-05 is confirmed or replaced, and the decision is linked from 5.1.
   Verify: the summary in the research folder.
4. **Owner sign-off:** The builder confirms.
   Verify: sign-off line in the summary.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-knowledge-graph-foundation/epic-knowledge-graph-foundation.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-KG-11, RT-07, A-05
