# Suggested epic outline: Väderlore & väderhistoria

This outline is derived from [project-brief.md](project-brief.md). Stories aren't written yet. The only story-level notes included are the ones the builder asked for. Requirement IDs refer to the brief.

| Phase | Epics |
|---|---|
| **P1: public website (MVP)** | E1–E8 |
| **Gate** | Kerstin approves the site → the content is locked |
| **P2: Kerstin's agent** | E9 |
| **Later** | E10 |

Suggested order: E1 → E2 → (E3, E5, E6 in parallel) → E4 → E7 → E8 → gate → E9.

---

### E1: Groundwork and prior-work research (P1)

Find out what already exists and what can legally be used before building anything.

- **Story 1, decided as the first thing to do:** survey how far others have already done this work (RT-01): similar sites, books and apps in Swedish, English and other languages, and the verdicts already given on sayings. Apply the build-on, don't-copy rule.
- **Other research tasks:** RT-02 (sources in other languages), RT-03 and RT-12 (lore sources, editions and scan rights), RT-04 to RT-06 (SMHI series, the API, precipitation), RT-11 (content volume), RT-13 (hosting).
- **Covers:** §10, NFR-LIC-02, assumptions A-01, A-02, A-03.

### E2: Knowledge graph foundation (P1)

The ontology and the infrastructure behind it.

- **What the ontology covers:**
  - sayings, sources, attestations, topics (SKOS), verdicts (as their own n-ary node)
  - external verdicts with T1–T3 tiers, test methods and testability class
  - events (a reused event ontology), dates with uncertain precision, climate periods
  - PROV-O provenance, and a licence on everything
- **Infrastructure:** git as the master copy, a triple store that can be rebuilt, dereferenceable IRIs.
- **Story notes the builder asked for:**
  - **`:variantOf` is symmetric** (`owl:SymmetricProperty`), so no language or saying is asserted as the origin. An optional `:derivedFrom` is used only with evidence.
  - **`:hasTopic` is the joint between the sayings graph and the history graph.**
- **Covers:** FR-KG-01–11, NFR-LANG-02, NFR-LIC-01, NFR-DUR-01. Research tasks RT-07 and RT-08.

### E3: Building the corpus of sayings (P1)

Collect sayings in Swedish, English and other languages, record their attestations, translate them, mark observability and testability class, and add the old day names.

- **Story note the builder asked for:** sayings with **no evidence, or that are false, are perfectly fine to record**. Gathering must not filter by whether a saying is true (FR-CNT-02).
- **Covers:** FR-CNT-01–10, FR-TST-06, NFR-LIC-04, NFR-UX-01.

### E4: Testing and verdicts (P1)

- **What it includes:**
  - a prior-work search per saying, recorded as external verdicts
  - the T1–T3 tiers
  - the four-step verdict scale
  - several attributed verdicts per saying
  - conditions attached to verdicts
  - a handful of our own statistical tests
  - test recipes and observation protocols
  - Kerstin's corrections recorded as attributed verdicts
- **Story note the builder asked for:** when tests are added to the claims, state explicitly that **sayings are not tested word for word**. Each shows Ordagrant against Testbart (FR-TST-05).
- **Covers:** FR-TST-01–12, FR-EXP-01–02, NFR-RIG-01. Open questions OQ-01 and OQ-05.

### E5: Weather data pipeline (P1)

- **What it includes:**
  - getting the SMHI series, described with DCAT, the licence, and a note that the data was processed
  - scripts that produce derived results, with provenance
  - the **static story on historical temperature trends** (a Should)
  - "today compared with the past" for the "hemma" region
- **Covers:** FR-DAT-01–03, FR-HIS-07, FR-WEB-05, FR-KG-11, NFR-LIC-03, NFR-OPS-01.

### E6: Weather that changed history (P1)

- **What it includes:**
  - research and factual write-ups of the history seeds
  - dates with their precision
  - the type of evidence for each claim
  - climate context only when a source supports it
  - links to sayings through shared topics
- **Covers:** FR-HIS-01–08. Research task RT-10.

### E7: Website experience (P1)

- **What it includes:**
  - Dagens ordspråk, with guess and click-to-reveal
  - the daily history item matched to the date
  - pages per saying and per event
  - browsing
  - variants side by side
  - the observable filter
  - the "Om sajten / Källor" page
  - the corrections email link
  - Swedish interface, mobile-first and accessible
- **Covers:** FR-WEB-01–09, NFR-LANG-01, NFR-ACC-01–04, NFR-UX-01–02. Open questions OQ-07 and OQ-11.

### E8: Operations, privacy and compliance (P1)

- **What it includes:**
  - hosting, deployment, and scheduling the daily content
  - off-site backups and a tested restore
  - no tracking
  - Kerstin's consent to be named
  - a licence and attribution audit before launch
  - keeping costs low
- **Covers:** NFR-DUR-03, NFR-PRIV-01–02, NFR-COST-01, NFR-OPS-01, NFR-LIC-01–03. Open questions OQ-03 and OQ-04.

---

**The gate:** Kerstin approves the site, and the content is locked (OQ-08, A-06, A-09).

---

### E9: Kerstin's conversational agent (P2)

- **How it behaves:**
  - Swedish, and grounded in the graph
  - no invented content, and says "jag vet inte"
  - keeps three kinds of statement apart
  - a collegial tone, neither impolite nor fawning
  - a quote check against source nodes
- **Access and writing:**
  - secret-link access, rate limits and a spending cap
  - writes through SPARQL Update, proposed to go to a staging graph the builder reviews
  - nightly export of its writes to git
- **Covers:** FR-AGT-01–10, NFR-SEC-01, NFR-DUR-02. Open question OQ-02.

### E10: Later ideas (Could)

- shareable cards (FR-WEB-10)
- the holiday "then and now" comparison (FR-WEB-11, RT-09)
- an optional home-screen icon (FR-WEB-12)
- **"held better then than now"** ⭐ (FR-TST-10)
- "how did it travel?", with a tight time limit (FR-CNT-09)
- an optional `:derivedFrom` (FR-KG-03)
- printable scout material and children's quizzes, if in scope (OQ-06)
