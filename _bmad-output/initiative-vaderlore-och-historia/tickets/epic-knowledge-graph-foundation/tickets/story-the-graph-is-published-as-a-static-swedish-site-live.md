---
id: 5
type: story
title: "The graph is published as a static Swedish site, live"
parent: epic-knowledge-graph-foundation
covers: [FR-WEB-03, FR-WEB-08, FR-WEB-09, NFR-LIC-01, NFR-LANG-01, NFR-ACC-01, NFR-ACC-02, NFR-PRIV-01, NFR-COST-01, NFR-DUR-01]
related: [OQ-09, RT-13]
okrs: []
invariants: [INV-2, INV-4, INV-5, INV-6, INV-7]
context: [_bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md]
after: ["1.5", 3, 4]
refined: true
hitl: false
risk: high
---

# The graph is published as a static Swedish site, live

## Description

The first end-to-end slice: Turtle in git, built into pages, live on the hosting chosen in spike 1.5. It proves the riskiest path (graph to public page) before the content epics fill it.

## Requirements

- **FR-WEB-03 — Saying page:** WHEN the site builds, the builder shall produce one page per saying at a URL built from its :hasID.
- **FR-WEB-03 — Event page:** WHEN the site builds, the builder shall produce one page per event at a URL built from its ID.
- **FR-WEB-03 — IRI resolves:** WHEN a visitor opens a saying's IRI, the site shall serve that saying's page.
- **NFR-LIC-01 — Credit shown:** Each saying and event page shall show its source and licence.
- **FR-WEB-08 — Källor page:** The site shall serve an Om sajten / Källor page acknowledging SMHI's Kuriosa om väder as precedent.
- **FR-WEB-08 — Sources listed:** The Om sajten / Källor page shall list every source, dataset and licence present in the graph.
- **FR-WEB-09 — Corrections link:** Every page shall show an email link for corrections to the builder.
- **NFR-LANG-01 — Swedish:** Every interface text shall be in Swedish.
- **NFR-ACC-01 — No login:** The site shall serve every page without login.
- **NFR-ACC-02 — Browsers:** The site shall render every page in current phone and desktop browsers without an app install.
- **NFR-PRIV-01 — No trackers:** The site shall load no analytics or tracking scripts.
- **NFR-DUR-01 — Rebuildable:** WHEN the build runs from a fresh clone, the builder shall produce the same site.
- **NFR-COST-01 — Within budget:** The deployment shall use the hosting recorded in spike 1.5.

## Invariants & Boundaries

- Binding invariants: INV-2, INV-4, INV-5, INV-6, INV-7
- Out: Dagens ordspråk, the schedule and browsing (epic-website-experience).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| FR-WEB-03 | Open a seed saying's IRI | Its page is served | Manual browser check |
| FR-WEB-08 | Add a new source to the graph and rebuild | It appears on Om sajten / Källor | Automated build test |
| NFR-PRIV-01 | Inspect page source and network requests | No analytics or tracking requests | Manual check |
| NFR-DUR-01 | Build from a fresh clone | Output identical to deployed site | Automated diff |

Verify: Open a seed saying's IRI on a phone and on a desktop; the Swedish page shows source and licence, the corrections link and no login prompt.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-knowledge-graph-foundation/epic-knowledge-graph-foundation.md, section Requirements
- brief — _bmad-output/initiative-vaderlore-och-historia/brainstorm-vaderlore-och-historia/project-brief.md, FR-WEB-03, FR-WEB-08, FR-WEB-09, NFR-ACC-01, NFR-ACC-02, NFR-PRIV-01

## Notes

- Unknown: OQ-09 — the site's name and domain; deploy and IRI base wait on it.
- Open question: No UX design exists; the builder decides layout unless Sally (UX) is brought in.
