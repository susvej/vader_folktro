# Project Brief: Väderlore & väderhistoria (working title)

**Status:** draft 2, 23 December 2026 (decisions from epic and story planning; see §15) · **Owner:** the builder · **Source:** the brainstorm session ([ideas.md](ideas.md), [brainstorm-summary.md](brainstorm-summary.md)) · **Tickets:** [initiative-vaderlore-och-historia.md](../initiative-vaderlore-och-historia.md)

## How to read the tags

Every requirement has this shape:

`ID` · **MoSCoW** · **Phase** · **Status** · ← trace

| Field | Values |
|---|---|
| **ID** | `FR-<area>-nn` (functional) or `NFR-<area>-nn` (non-functional) |
| **MoSCoW** | M = Must · S = Should · C = Could · W = Won't (this time) |
| **Phase** | **P1** = public website (the MVP) · **P2** = Kerstin's agent, built after the gate (see §4) |
| **Status** | **Decided** = the builder decided it · **Accepted** = the coach proposed it and the builder accepted it · **Proposed** = derived, not yet confirmed · **ASSUMPTION** (§11) · **RESEARCH** (§12) |
| **Trace** | `L##` = a line in ideas.md · `A-nn` = an assumption · `RT-nn` = a research task · `OQ-nn` = an open question · `E#` = the epic it maps to ([epic-outline.md](epic-outline.md)) |

---

## 1. Summary

A **public Swedish website**, followed later by a **private conversational agent**, for Kerstin and anyone else who's curious. It brings together:

1. **Väderlore, testat (weather lore, tested).** Traditional weather sayings in Swedish, English and other languages are collected and checked against prior work, real meteorological data or observation. Each gets a verdict, and the method is made transparent.
2. **Väder som ändrade historien (weather that changed history).** Short, factual stories where the weather decided what happened.

Content comes in bite-sized, daily and browsable form, not long texts. Everything rests on an **RDF knowledge graph** that records where each item came from (PROV-O) and the source and licence of every item. In P1 the graph is kept as Turtle/TriG files in git and the website is generated from them at build time, with no triple store or SPARQL endpoint; those arrive with the agent in P2.

## 2. Goals

| ID | Goal | ← |
|---|---|---|
| G1 | Give Kerstin a daily, bite-sized dose of weather lore and weather history in Swedish that she enjoys, and that gives her **anecdotes to share** with her husband and friends | L8, L50 |
| G2 | Be **scientifically rigorous** enough to satisfy a retired meteorologist: no invented claims, uncertainty stated, methods transparent | L8, L131–133 |
| G3 | Supply material Kerstin can use **with her scouts**, especially sayings children can test outdoors | L38–44 |
| G4 | Support Kerstin as a **climate coach** with facts she can post and show, such as long temperature trends and "held better then than now" | L46, L125 |
| G5 | Build a **durable, properly attributed and licence-clean** public knowledge base | L12, L147–150 |
| G6 | Be a **learning vehicle for the builder**: knowledge-graph modelling and, in P2, an agent that writes to the graph via SPARQL Update | L89, L92 |

**Measuring success.** There's no activity tracking, so success is judged **qualitatively**: does Kerstin like the site, use it in the darker months, and pass the stories on? Her explicit approval is the gate to P2 (§4).

## 3. Users

- **Primary: Kerstin.** She lives in Stockholm, and her "hemma" region is Stockholm, Uppsala, Södertälje, Norrtälje and Västerås.
  - A retired meteorologist and expert user, who will spot scientific nonsense instantly.
  - A scout leader.
  - Newly certified as a coach in climate change and sustainable living.
  - A keen gardener whose use of the site is **seasonal**, likely to fall away in the gardening season.
  - Loves history and trivia but **won't read long texts**.
  - Reads English well. Swedish is the main language.
- **Secondary: public visitors** to the open site, such as other scout leaders and Kerstin's friends (L142).
- **Maintainer: the builder,** an ontologist and linguist who has built similar LLM agents before.

## 4. Phases and the gate

1. **P1: public website (the MVP).** All the content and knowledge-graph work is done here.
2. **Gate:** Kerstin approves the site → **the content is locked** → P2 starts (L156). *What "lock" means exactly is OQ-08 and A-06.*
3. **P2: Kerstin's agent.** A separate product, grounded in the same knowledge graph.

## 5. MVP scope (P1)

**In scope** (all P1 requirements marked M, plus the S items we can manage):
- the daily saying with guess and click-to-reveal
- the daily history item tied to the date
- a page per saying and per event
- the four-step verdict scale, with Ordagrant/Testbart
- prior work checked first, using the T1–T3 tiers
- variants linked across languages
- first-hand sources (attestations)
- the old day names
- the "Om sajten / Källor" page
- corrections by email
- the knowledge-graph foundation as Turtle/TriG files in git, with the site generated from them at build time (no triple store in P1)
- no login, no app, works on phone and desktop, accessible, backed up

**Should, where possible in P1:**
- "today compared with the past"
- a handful of our own statistical tests
- test recipes and observation tests
- conditions attached to verdicts
- the temperature-trend story
- variants side by side
- the observable filter for scouts
- events linked to sayings
- "spread everywhere but untrue"

## 6. Out of scope (Won't, this time)

| Item | Why | ← |
|---|---|---|
| A garden guide or garden-planning features | It would be a different product | L48 |
| Activity tracking, streaks, badges, a "while you were away" digest | Kerstin's activity must not be tracked | L51–52 |
| Recording Kerstin's guesses | Not needed | L33 |
| Login or user accounts on the website | A barrier for the main user | L137 |
| A native app or app-store install | A barrier for the main user | L138 |
| A public agent | The agent is Kerstin's | L145 |
| Invented or dramatised narration | Rigour; history-book style instead | L120–121 |
| A layered reveal, or charts in the reveal | Keep it simple | L37 |
| Per-saying lists of "questions scouts ask" | Too complicated | L82 |
| Recording or reporting scout activity results | The forest is the goal in itself | L41 |
| Forcing scout activities into fixed pairs of sayings | Too restrictive | L43 |
| An elaborate comparison view against SMHI's verdicts | Kerstin won't cross-check them; citing is enough | L63 |
| The agent in P1 | It comes after the gate | L156 |
| A large effort on "how did it travel?" | Likely hard; keep it within a tight time limit | L155 |
| Printable scout material and children's quizzes | Out of scope (OQ-06 answered, 23 Dec 2026) | OQ-06 |
| Mobile-first design | Dropped; the site must work on phone and desktop (NFR-ACC-02) (23 Dec 2026) | NFR-ACC-03 |
| A triple store or SPARQL endpoint in P1 | The site is generated from the Turtle files at build time; the store comes with the agent in P2 (23 Dec 2026) | §15 |

---

## 7. Functional requirements

### 7.1 Content: gathering sayings (→ E3)

- **FR-CNT-01** · M · P1 · Decided · ← L10, L13–15
  Collect traditional weather sayings in **Swedish, English and other languages**. Each saying records its language as a language tag.
- **FR-CNT-02** · M · P1 · Decided · ← L158, L41, L53
  Sayings with **no supporting evidence, or that are false, are fully valid entries** and must be recorded. Gathering must not filter sayings by whether they're true.
- **FR-CNT-03** · M · P1 · Decided · ← L14–15
  Non-Swedish sayings and quotes are shown **in the original language**, with the analysis in Swedish. Sayings in languages other than English get a **Swedish translation**. English sayings may have an optional short Swedish gloss.
- **FR-CNT-04** · M · P1 · Decided · ← L45, L98
  Link each saying to its **variants** in other languages, and within a language. The link is symmetric (see FR-KG-03).
- **FR-CNT-05** · M (≥1 per saying) / S (several) · P1 · Decided · ← L94–95, L105
  Record **first-hand attestations** for each saying: the source, edition, locator, date, original wording and Swedish translation, with a link to a scan where one exists. **Several attestations per saying** across time are supported, so they can be shown as a timeline.
- **FR-CNT-06** · S · P1 · Decided · ← L44
  Mark every saying as **observable** (testable outdoors by looking) **or not**.
- **FR-CNT-07** · M · P1 · Decided · ← L56
  Sayings tied to calendar days show the **old Swedish day name** (Sjusovardagen, Kyndelsmäss, Tjugondag Knut and so on) alongside the modern date.
- **FR-CNT-08** · S · P1 · Decided · ← L53
  A story type **"spread everywhere, yet not true"**: a saying found in many languages even though there's no evidence for it.
- **FR-CNT-09** · C · P1 · Accepted · ← L54–55, L155
  A **"how did it travel?"** line: the likely route, and the oldest attestation per language, flagged as a hypothesis where uncertain. **Tight time limit; low investment.**
- **FR-CNT-10** · M (target) · P1 · Decided + ASSUMPTION A-03 · ← L34
  Plan for a **365-day experience**, so that every day has something. Re-evaluate once the volume is known (RT-11). *Decided 23 Dec 2026:* this is a target. The schedule is **static**: a proposal is made, the builder chooses, and a saying that fits the day has top priority (OQ-07).

### 7.2 History: weather that changed history (→ E6)

- **FR-HIS-01** · M · P1 · Decided · ← L121
  Short, **factual history-book style** stories with **no invented or dramatised text**. Quoting actual history books isn't required.
- **FR-HIS-02** · M · P1 · Accepted · ← L32, L112
  Each event carries a date at a stated **precision**: exact day, month and year, season, or year. This is used for matching on date.
- **FR-HIS-03** · M · P1 · Decided · ← L123, L126, L128
  Climate-period context, such as the Little Ice Age, is given **only when a cited source supports it**, together with its uncertainty. Otherwise it's left out.
- **FR-HIS-04** · S · P1 · Decided · ← L110
  Events are linked to sayings through **shared topics** (FR-KG-04).
- **FR-HIS-05** · S · P1 · Accepted · ← L113
  First-hand sources about events (chronicles, letters, diaries) are stored as attestations where available, in the original language with Swedish alongside.
- **FR-HIS-06** · S · P1 · Accepted · ← L114
  The **type of evidence** is recorded for each claim: instrumental data, documentary or chronicle, or proxy or reconstruction. Events before 1722 have no instrumental series.
- **FR-HIS-07** · S · P1 · Decided · ← L46, L159
  A **static story on historical temperature trends**, drawn from the long Uppsala/Stockholm series, that Kerstin can show and post about.
- **FR-HIS-08** · M · P1 · Decided + RESEARCH RT-10 · ← L20
  The history seeds to research and write up:
  - Karl X Gustav's march across the Belts, 1658
  - Armfeldt's Carolean army, 1718–19
  - the famine years, 1867–69
  - the D-Day forecast, 1944
  - battles decided by fog, storm or frost
  - events of the Little Ice Age

### 7.3 Website: the daily experience and pages (→ E7)

- **FR-WEB-01** · M · P1 · Decided · ← L33, L37
  **Dagens ordspråk** (the saying of the day). It shows a saying; Kerstin guesses whether it holds and **clicks a button to reveal** the verdict. The guess is **not recorded**. The reveal is a **single, simple** step with no chart.
- **FR-WEB-02** · M · P1 · Decided · ← L32
  **A daily history item** tied to today's date at the best precision available: exact date, then month and year, then season.
- **FR-WEB-03** · M · P1 · Decided/Accepted · ← L100, L107
  **A page per saying and per event** at a stable URL built from its ID. A saying's IRI dereferences to its page.
- **FR-WEB-04** · M · P1 · Decided · ← L33
  Visitors can **explore and browse** more sayings and stories beyond the daily items. *How they browse (by topic, date, language or verdict) is open; see OQ-11.*
- **FR-WEB-05** · S · P1 · Decided + RESEARCH RT-05, RT-06 · ← L30–31, L36
  **"Today compared with the past"** for the "hemma" region (Stockholm; Uppsala, Södertälje, Norrtälje, Västerås). Today's observed or forecast weather from SMHI's open data is compared with historical values for the same date, for a few measures: temperature, and precipitation or cloudiness.
- **FR-WEB-06** · S · P1 · Decided · ← L45
  **Variants side by side** on prediction days such as Kyndelsmäss.
- **FR-WEB-07** · S · P1 · Accepted · ← L39, L44, L163
  **Filter sayings by "observable"**, so Kerstin can plan scout activities.
- **FR-WEB-08** · M · P1 · Decided · ← L16–17
  An **"Om sajten / Källor" page** ("about the site / sources"). It acknowledges SMHI's "Kuriosa om väder" as a precedent and lists every source, dataset and licence.
- **FR-WEB-09** · M · P1 · Decided · ← L87
  **A corrections channel:** a low-tech way to send corrections, such as an email link to the builder.
- **FR-WEB-10** · C · P1 · Accepted · ← L47
  **Shareable cards:** a saying with its verdict, or a trend fact, as an image or link with the source credit built in.
- **FR-WEB-11** · C · P1 · Accepted + RESEARCH RT-09 · ← L60–61
  **A "then and now" comparison for holidays tied to nature,** such as snow at Valborg, or leaf-out and ice break-up then and now.
- **FR-WEB-12** · C · P1 · Accepted · ← L139
  An optional **"add to home screen"** icon, never required.

### 7.4 Testing and verdicts (→ E4)

- **FR-TST-01** · M · P1 · Decided · ← L66, L71, L161, L164
  Testing a saying **starts with a search for prior work**. Findings are stored as **external verdicts**, each with its source, credibility tier, date accessed, and whether it cites data or only asserts.
- **FR-TST-02** · M · P1 · Accepted · ← L69–70, L72
  **Source credibility tiers**, each with a stated reason:
  - **T1:** primary data, national weather services, peer-reviewed research
  - **T2:** reputable institutional secondary sources (libraries, museums, encyclopaedias, university outreach)
  - **T3:** popular sites, blogs and news

  An LLM may *propose* a tier; a person (the builder or Kerstin) confirms it. Tiers aren't inferred from the domain name or URL alone.
- **FR-TST-03** · M · P1 · Decided · ← L73
  A credible external verdict, such as a T2 source, **can be enough** for our verdict. An own test isn't always required.
- **FR-TST-04** · M · P1 · Decided + OQ-01 · ← L83–84
  **The verdict scale:** *Stämmer* / *Stämmer delvis* / *Stämmer inte* / a **fourth value** for "can't be tested or decided" (the label is still open; the proposal is *Går inte att avgöra*).
- **FR-TST-05** · M · P1 · Decided · ← L57, L59, L160
  **Sayings are not tested word for word.** Each tested saying shows **Ordagrant** (the literal claim) and **Testbart** (the testable claim we actually checked). *Example:* "If it rains on Sjusovardagen it rains for seven weeks" becomes "if it rains on 27 July, the following seven weeks get more rain than when it doesn't."
- **FR-TST-06** · M · P1 · Accepted · ← L75–76
  **A testability class** per saying:
  1. testable on historical data
  2. testable by observation, with a protocol
  3. settled by credible prior work
  4. not testable (vague or symbolic)
- **FR-TST-07** · S · P1 · Decided · ← L58, L166
  **Our own statistical tests** on historical series, documented with method and provenance. *A handful in P1, with more later; which ones is OQ-05.*
- **FR-TST-08** · S · P1 · Decided · ← L58, L74, L78
  **Test recipes** ("if you find the data, here is how to test it") and **observation protocols**, such as 30 days of watching the sky. Protocols state whether they are feasible by season and by age, since summer sunsets come too late for children.
- **FR-TST-09** · S · P1 · Decided/Accepted · ← L79–80
  Verdicts may carry **conditions**, such as season or wind direction, instead of a single global label.
- **FR-TST-10** · C · P1 · Decided (⭐) · ← L125, L127
  **"Held better then than now":** test whether sayings from the Little Ice Age era fit the early part of the series better than recent decades.
- **FR-TST-11** · M · P1 · Accepted · ← L104
  **Several attributed verdicts per saying** (ours, SMHI's, Kerstin's), each with its value, basis, conditions, attribution and date.
- **FR-TST-12** · M · P1 · Decided · ← L16, L63
  Where SMHI or another site has tested a saying: show **our own analysis**, then **cite and link** their verdict ("källa: SMHI", page title, date) and note whether we agree. No elaborate comparison feature is needed.

### 7.5 Expert contributions (→ E4, E7)

- **FR-EXP-01** · M · P1 · Decided · ← L87
  Kerstin's corrections are added to the knowledge graph as **quotes or verdicts with Kerstin as the source**, with provenance.
- **FR-EXP-02** · M · P1 · Accepted · ← L143, L168
  Naming Kerstin publicly as a source requires her **consent** (see NFR-PRIV-02).

### 7.6 Knowledge graph (→ E2)

- **FR-KG-01** · M · P1 · Decided · ← L85–86
  **One shared knowledge graph is the single source of truth.** The website renders it in P1, and the agent is grounded in it in P2.
- **FR-KG-02** · M · P1 · Decided · ← L99–102
  **The core model for sayings:**
  - `:Saying :hasID` (the slug)
  - `:hasPrimarySource → :Source`, where `:Source` has bibliographic datatype properties (`:hasTitle` and so on)
  - `:hasTopic`
  - `:hasTruthVerdict`, `:hasTruthComment`, `:hasPossibleTestMethod`
- **FR-KG-03** · M (`:variantOf`) / C (`:derivedFrom`) · P1 · Decided/Accepted · ← L98, L103, L162
  **`:variantOf` is symmetric** (`owl:SymmetricProperty`), so no saying or language is asserted as the older one or the origin. An optional directional **`:derivedFrom`** (`rdfs:subPropertyOf prov:wasDerivedFrom`) is asserted **only with evidence**, and carries a confidence or qualification.
- **FR-KG-04** · M · P1 · Decided/Accepted · ← L101, L106, L110, L162
  **`:hasTopic` is the joint between the sayings graph and the history graph:** sayings and events share topics. Topics form a **SKOS concept scheme** of weather phenomena, with multilingual labels (`skos:prefLabel`/`altLabel` @sv, @en, @de, …), aligned to Wikidata (`skos:exactMatch`) where possible.
- **FR-KG-05** · M · P1 · Accepted · ← L104
  **A verdict is its own node (n-ary):**
  - its value from a SKOS scheme of the four verdict values
  - its conditions
  - its basis: own test, external source or observation
  - who it's attributed to (`prov:wasAttributedTo`)
  - its date
- **FR-KG-06** · M · P1 · Accepted · ← L105, L113
  **An `:Attestation` node** for each first-hand occurrence, of a saying or about an event: the source, locator, original wording with language tag, date and Swedish translation.
- **FR-KG-07** · M · **P2** · Decided + RESEARCH RT-08 · ← L109, L111 · → E9
  `:WeatherRelatedEvent` is a subclass of an **existing event ontology's** Event class, giving start and end dates, place and so on. Places come from Wikidata or GeoNames. *Moved to P2, 23 Dec 2026:* P1 uses a minimal local event class with date, precision, place, evidence type and topics.
- **FR-KG-08** · M · **P2** · Accepted + RESEARCH RT-08 · ← L112 · → E9
  **Dates with uncertain precision** are modelled with EDTF or OWL-Time. *Moved to P2, 23 Dec 2026:* P1 records each date with its precision (FR-HIS-02) in a minimal form.
- **FR-KG-09** · M · P1 · Decided · ← L12
  **Provenance (PROV-O)** for everything that comes from outside. **Every saying, attestation, data series and external verdict carries its source and licence.**
- **FR-KG-10** · S · P1 · Accepted · ← L124, L128
  **Climate periods** (the Little Ice Age, volcanic winters and so on) are nodes, linked to events and sayings **only with a cited source** (FR-HIS-03).
- **FR-KG-11** · S · P1 · Accepted + ASSUMPTION A-05 + RESEARCH RT-07 · ← L115–117, L166
  **The hybrid data pattern:**
  - Raw series stay as files or behind an API.
  - Each series is described in the graph with **DCAT**: publisher, licence, access URL, date downloaded, and "processed by" provenance.
  - The graph stores **derived results**, such as test statistics and averages per date, linked to verdicts and to the script that produced them.

  This is to be confirmed or replaced after RT-07.

### 7.7 Weather data pipeline (→ E5)

- **FR-DAT-01** · S · P1 · Accepted · ← L117, L166
  **One derived-data pipeline.** Scripts read the raw series and produce derived results, recording provenance (which dataset and version, which script and version, when). It feeds FR-HIS-07, FR-WEB-05, FR-TST-07 and FR-TST-10.
- **FR-DAT-02** · S · P1 · Decided + RESEARCH RT-05 · ← L31
  **Fetch current weather** for the "hemma" region from SMHI's open data.
- **FR-DAT-03** · M · P1 · Decided + RESEARCH RT-04 · ← L19
  Use the **historical series**: Uppsala from 1722 (daily temperature and air pressure, observed and homogenised) and Stockholm from 1756. Use other SMHI open data as needed, including **precipitation** (RT-06).

### 7.8 Agent (P2, Kerstin's) (→ E9)

- **FR-AGT-01** · M · P2 · Decided · ← L85
  The agent is a **separate product** from the website and is grounded in the same knowledge graph.
- **FR-AGT-02** · M · P2 · Decided · ← L13
  It converses **in Swedish by default**.
- **FR-AGT-03** · M · P2 · Decided · ← L131–132
  Every factual claim rests on a **fact in the graph or a cited source**. It refuses rather than guesses. **It never invents** quotes, sources or sayings, and quotes only word for word from stored attestations.
- **FR-AGT-04** · M · P2 · Accepted · ← L134
  It openly says *"det vet jag inte"* ("I don't know") or *"det finns inte i mina källor"* ("that's not in my sources"). It keeps **three kinds of statement** apart: from the graph (cited), general meteorological knowledge (flagged), and speculation (flagged or avoided).
- **FR-AGT-05** · M · P2 · Decided/Accepted · ← L133, L135
  **Tone:** respectful, collegial and matter-of-fact, **neither impolite nor fawning** (no flattery). It treats Kerstin as an expert colleague: it may disagree with her when it has a source, and it accepts corrections.
- **FR-AGT-06** · M · P2 · Accepted · ← L136
  **A quote check:** every quote or citation in its output must point to a node in the graph (an attestation or source IRI). A quote that doesn't is blocked or flagged.
- **FR-AGT-07** · S · P2 · Decided + OQ-02 · ← L88, L90–92, L167
  The agent may **write to the graph via SPARQL Update**, for example to record Kerstin's corrections, with PROV-O attribution. *Proposed:* after the content lock, writes go to a **staging named graph** that the builder reviews and promotes.
- **FR-AGT-08** · M · P2 · Decided · ← L145
  **Access is for Kerstin only**, for example through a secret link. It isn't public.
- **FR-AGT-09** · C · P2 · Decided · ← L60
  Holidays tied to nature as a topic of conversation.
- **FR-AGT-10** · M · P2 · Decided · ← L156
  The agent is built **only after the gate** (§4).

---

## 8. Non-functional requirements

### Language (→ E7, E3, E9)
- **NFR-LANG-01** · M · P1+P2 · Decided · ← L13
  All of the interface, analysis and explanation is **in Swedish**.
- **NFR-LANG-02** · M · P1 · Decided (23 Dec 2026) · ← L13–15
  Every text literal in the graph carries a **language tag**. Original-language text and its translations are stored as separate literals linked to the same node.

### Attribution and licensing (→ E1, E2, E3, E8)
- **NFR-LIC-01** · M · P1 · Decided · ← L12
  Every saying, data series and external verdict **carries its source and licence**, and both are shown on the site.
- **NFR-LIC-02** · M · P1 · Decided · ← L16–17
  **Build on others' work, don't copy it.** Never copy text or photos from SMHI or any other site. Facts and short quotes are allowed with attribution. The same rule applies to every similar site found in RT-01.
- **NFR-LIC-03** · M · P1 · Decided + ASSUMPTION A-01 · ← L16
  For **SMHI open data under CC BY 4.0**, credit SMHI and **state that the data has been processed**.
- **NFR-LIC-04** · M · P1 · Decided (23 Dec 2026) + RESEARCH RT-12 · ← L18
  Before quoting historical works, check the **licence of the specific edition and scan**: a modern edition or a scan can carry rights even when the original text is old.
- **NFR-LIC-05** · C · P1 · Accepted · ← L47
  Shared cards carry the attribution with them.

### Access, devices and accessibility (→ E7, E8)
- **NFR-ACC-01** · M · P1 · Decided · ← L137
  **No login or account** is needed to use the website.
- **NFR-ACC-02** · M · P1 · Decided · ← L138
  It runs in an **ordinary web browser** on phone and desktop. **No app install.**
- **NFR-ACC-03** · ~~M~~ **W** · P1 · **Dropped (23 Dec 2026)** · ← cluster H
  ~~**Mobile-first** design that also works on desktop.~~ Not mobile-first; NFR-ACC-02 (phone and desktop) still applies.
- **NFR-ACC-04** · M · P1 · Decided (23 Dec 2026) + ASSUMPTION A-10 · ← L12
  **Accessible for an older user:** large readable text, good contrast, large tap targets, simple navigation. The target (WCAG 2.2 AA proposed) is **decided in its own story** (E7 story 1).

### Content and UX qualities (→ E7, E3, E6)
- **NFR-UX-01** · M · P1 · Decided · ← L8
  **Bite-sized:** no long texts. Each daily item can be read at a glance. *The proposed rule of thumb is under about 1 minute or about 100 words per item (A-11).*
- **NFR-UX-02** · M · P1 · Decided · ← L49, L52
  **Tolerates absence:** no streaks and no guilt, and nothing piles up while Kerstin is away for weeks.
- **NFR-RIG-01** · M · P1+P2 · Decided · ← L8, L131
  **Scientific rigour:** no claim without a source, uncertainty stated, methods transparent (FR-TST-05), and content reviewed to an expert standard.

### Privacy (→ E8)
- **NFR-PRIV-01** · M · P1+P2 · Decided · ← L52
  **No tracking** of Kerstin's (or anyone's) activity: no analytics profiles, no streaks. Standard server logs are fine; the point is not to burden users (OQ-03 answered, 23 Dec 2026).
- **NFR-PRIV-02** · M · P1 · Accepted · ← L143, L168
  **GDPR:** the only personal data is Kerstin's name as a cited source, which needs her documented consent (A-04).

### Durability and operations (→ E2, E8)
- **NFR-DUR-01** · M · P1 · Accepted · ← L147–148
  **The master copy of the graph is Turtle/TriG files in git,** with every change a commit. In P1 the site is built straight from these files; the triple store (P2) is a cache that can be rebuilt.
- **NFR-DUR-02** · M · P2 · Accepted · ← L149
  The agent's SPARQL Updates are **exported to git nightly**, so nothing exists only in the live store.
- **NFR-DUR-03** · M · P1 · Accepted · ← L150
  **Automated off-site backups** and a **tested restore procedure**. Open formats only; no lock-in to a single provider.
- **NFR-OPS-01** · S · P1 · Proposed · ← L49, L147
  **Low maintenance:** the site keeps working unattended, for example with the daily content scheduled a year ahead. If the SMHI API is unavailable, the "today compared with the past" corner degrades gracefully.
- **NFR-COST-01** · M · P1+P2 · Decided (23 Dec 2026) + OQ-04 · ← L12, L140
  **Low running cost** on a hobby-sized budget.
- **NFR-SEC-01** · M · P2 · Accepted · ← L140
  The agent has **rate limits and a monthly spending cap**, plus the secret-link access in FR-AGT-08.

---

## 9. Data sources and licences

All entries must be verified in the research tasks before use. ✔ = stated by the builder; ? = unverified.

| Source | Use | Licence or status | Verify |
|---|---|---|---|
| **Bondepraktikan** (Swedish edition 1662; 50+ editions to the late 1800s; experience-based rules from 1733 on) | sayings, attestations | the text is old; **the edition and scan licence is ?** | RT-03, RT-12 |
| **H. Hildebrand Hildebrandsson**, the 1883 collection of Swedish folk weather signs; *Om väderleksmärken* (1894, Project Runeberg) | sayings, attestations | likely public domain; **the Runeberg terms are ?** | RT-03, RT-12 |
| **Märkesdagar** (weather sayings tied to saints' and calendar days) | dated sayings, old day names | depends on the source collection; **?** | RT-03 |
| **R. Inwards, *Weather Lore*** (3rd ed. 1898) | English sayings | public domain according to the builder; **?** (A-02) | RT-03 |
| **H.H.C. Dunwoody, *Weather Proverbs*** (US Signal Service, Project Gutenberg) | English and US sayings | US government work, Gutenberg; **?** (A-02) | RT-03 |
| **Sources in other languages** (German, Danish/Norwegian, Finnish, French, Latin, …) | variants | **unknown** | RT-02 |
| **SMHI, Uppsala daily temperature and pressure from 1722** (observed and homogenised) | tests, trends, today compared with the past | SMHI open data, **CC BY 4.0 ✔?** (A-01) | RT-04 |
| **SMHI, Stockholm series from 1756** | as above | as above | RT-04 |
| **SMHI open data, current observations and forecasts (API)** | "today compared with the past" | **CC BY 4.0 ?** | RT-05 |
| **Long precipitation series** for the region | tests such as Sjusovardagen | **unknown**: the Uppsala series is temperature and pressure | RT-06 |
| **Phenology data** (for example Svenska fenologinätverket, historical leaf-out and ice break-up records) | holiday "then and now" (C) | **unknown** | RT-09 |
| **Wikidata / GeoNames** | aligning places and topics | Wikidata is CC0; GeoNames is CC BY 4.0 **?** | RT-08 |

## 10. Existing similar work and how we relate to it

**The rule for all of it: build on others' work, don't copy it** (NFR-LIC-02, FR-TST-12).
- We write our own analysis.
- We cite and link external verdicts ("källa: X", page title, date).
- We may note whether we agree.
- We never copy text or photos. Facts and short quotes with attribution are fine.
- Open data is used under its licence, with credit and a statement that it was processed.
- Every precedent is acknowledged on the "Om sajten / Källor" page.

| Work | What it is | How we relate |
|---|---|---|
| **SMHI "Kuriosa om väder"** (smhi.se/kunskapsbanken/meteorologi/kuriosa-om-vader) | tests a few sayings, such as "Om Anders slaskar skall julen braska"; has a page on Bondepraktikan | an acknowledged precedent; stored as a **T1 external verdict** where they've tested a saying. Duplicating those sayings is fine (L63). We go further: hundreds of sayings, systematic tests, history stories, an agent |
| **Library of Congress, "Everyday Mysteries"** (loc.gov), on red sky at night | science reference librarians' Q&A | an example of a **T2 external verdict**; enough for a verdict in that case (L67, L73) |
| **Others: not yet surveyed** | Swedish, English and other-language sites, books and apps | **RT-01 = story 1** (L161) |

## 11. Assumptions (unverified; each needs confirming)

| ID | Assumption | Confirm via |
|---|---|---|
| A-01 | SMHI's historical and current open data is licensed CC BY 4.0, and derivative works are allowed | RT-04, RT-05 |
| A-02 | Inwards (1898) and Dunwoody are in the public domain, and the digitised copies can be quoted | RT-03, RT-12 |
| A-03 | There are enough dated sayings and events to fill 365 days in both strands | RT-11 |
| A-04 | Kerstin agrees to be named publicly as a source | ask Kerstin |
| A-05 | The hybrid data pattern (raw series outside the graph, derived results inside) is the right design | RT-07 |
| A-06 | "Lock the contents" means the content *and* data model are frozen at Kerstin's approval, and later changes go through a controlled review | OQ-08 |
| A-07 | Kerstin mainly uses a phone. *No longer drives design (NFR-ACC-03 dropped, 23 Dec 2026)* | ask Kerstin |
| A-08 | LLM tools may help with content work (translations, proposing tiers, drafting stories), always with human review and verbatim quotes from stored sources | builder |
| A-09 | Kerstin will give active feedback and an explicit approval, which the gate depends on | ask Kerstin |
| A-10 | WCAG 2.2 AA is the right accessibility target | builder |
| A-11 | About 1 minute or about 100 words is the right size for a "bite-sized" item | test with Kerstin |
| A-12 | Matching an item to the date is useful even at month or season precision (it was stated for history; assumed for sayings too) | test with Kerstin |

## 12. Research tasks

| ID | Task | Feeds | ← |
|---|---|---|---|
| **RT-01** | **(STORY 1) Survey existing similar work**, in Swedish, English and other languages: sites, books, apps. Record which sayings already have verdicts and how credible they are, and apply the build-on, don't-copy rule | NFR-LIC-02, FR-TST-01, §10 | L17, L161 |
| RT-02 | Find weather-lore sources in **other languages**, and check their availability and licences | FR-CNT-01 | L15 |
| RT-03 | Check the availability, editions and digitised copies of Bondepraktikan, Hildebrandsson (1883, 1894), märkesdagar collections, Inwards and Dunwoody | FR-CNT-05, §9 | L18 |
| RT-04 | Check the SMHI Uppsala and Stockholm series: variables, coverage, the homogenised versus observed versions, licence and attribution wording | FR-DAT-03, NFR-LIC-03 | L19 |
| RT-05 | Check SMHI's open-data APIs for current weather, and which stations in the "hemma" region have long records | FR-WEB-05, FR-DAT-02 | L36 |
| RT-06 | Find **long precipitation series** for the Stockholm/Uppsala region | FR-TST-07 | — |
| RT-07 | Find out how existing **open weather databases** model and serve data, and whether a **weather ontology** can be reused (SOSA/SSN, RDF Data Cube, DCAT, WMO Codes Registry, CF standard names). Confirm or replace A-05 | FR-KG-11 | L115–117 |
| RT-08 | Choose an **event ontology** (SEM, LODE, CIDOC-CRM, schema.org), a **date model** (EDTF or OWL-Time) and a source for **places** (Wikidata or GeoNames). *Moved to P2 (E9), 23 Dec 2026* | FR-KG-07, FR-KG-08 | L111–112 |
| RT-09 | Check the availability and licence of **phenology data** | FR-WEB-11 | L62 |
| RT-10 | Research and verify each **history seed** against sources, including any claims about climate context | FR-HIS-08, FR-HIS-03 | L20, L128 |
| RT-11 | Assess **content volume**: how many dated sayings and events exist, and whether 365 days can be filled | FR-CNT-10 | L34 |
| RT-12 | Check the **rights to editions and scans** (Runeberg, Gutenberg, Internet Archive, Litteraturbanken) | NFR-LIC-04 | — |
| RT-13 | Compare **hosting** options and their costs for a static site built from git, plus off-site backups (no endpoint or triple store in P1) | NFR-COST-01, NFR-DUR-03 | — |

## 13. Open questions

| ID | Question |
|---|---|
| OQ-01 | What is the label for the fourth verdict? (*Går inte att avgöra* is proposed; the alternatives are *Oprövat* and *Obevisat*.) *A placeholder is used until the verdict-model story (E2 story 3) decides.* |
| OQ-02 | Should the agent's SPARQL Updates go to a staging graph for review (proposed) or straight into the main graph? |
| OQ-03 | ~~Does "no tracking" also rule out anonymous aggregate statistics and server logs?~~ **Answered:** server logs are fine. |
| OQ-04 | What is the budget for hosting, and in P2 for the LLM API? |
| OQ-05 | Which handful of sayings get our own statistical tests in P1? |
| OQ-06 | ~~Are **printable scout material and children's quizzes** in scope?~~ **Answered:** out of scope. |
| OQ-07 | ~~Is the 365-day schedule curated by hand, generated by rules, or both?~~ **Answered:** static; a proposal is made and the builder chooses; a day-fitting saying has top priority. |
| OQ-08 | What exactly does "lock the contents" mean, and how is content changed after the lock? |
| OQ-09 | What are the site's name and domain? |
| OQ-10 | Who translates the non-Swedish sayings (the builder, an LLM with review), and how is a translation's source recorded? |
| OQ-11 | Which ways of browsing does the website need: by topic, date, language, verdict, observable? |
| OQ-12 | The farmer's perspective on history produced no ideas. Revisit it? |

## 14. Risks

| ID | Risk | Mitigation |
|---|---|---|
| R-01 | **Content volume:** 365 days across both strands is a large effort | RT-11; re-evaluate (FR-CNT-10); prioritise the dark months; match on date at month or season precision |
| R-02 | **Scientific errors** damage trust with an expert user | FR-TST-05 (Ordagrant/Testbart), T1–T3 tiers, uncertainty stated, Kerstin's corrections (FR-EXP-01) |
| R-03 | **LLM invention** creeps in during content work or translation | Verbatim attestations, human review (A-08); in P2, the quote check (FR-AGT-06) |
| R-04 | **A licensing mistake**: copied text or photos, or rights in an edition or scan | NFR-LIC-01–04, RT-12, the Källor page |
| R-05 | **Data gaps**: no long precipitation series, or events before 1722 | Testability class 4, evidence types (FR-HIS-06), test recipes |
| R-06 | **Changes or outages in the SMHI API** break the live corner | NFR-OPS-01 graceful degradation; it's a Should, not a Must |
| R-07 | **Losing the content** | NFR-DUR-01–03 |
| R-08 | **Agent cost or misuse** (P2) | FR-AGT-08, NFR-SEC-01 |
| R-09 | **The builder's time** and the maintenance burden | Phasing, static content scheduled ahead, low maintenance (NFR-OPS-01) |
| R-10 | **Rabbit holes** such as "how did it travel?" | A tight time limit (FR-CNT-09) |
| R-11 | **Seasonal use** slows Kerstin's feedback and approval | Time the launch for the autumn and winter months |
| R-12 | **Disputes over how a saying was turned into a testable claim** | Expected, and handled by transparency (Ordagrant/Testbart) and corrections |

## 15. Changes in draft 2 (23 December 2026)

Decided by the builder while planning epics and stories. The tickets live in [initiative-vaderlore-och-historia.md](../initiative-vaderlore-och-historia.md).

- **Keep the graph, drop the infrastructure.** P1 keeps RDF as Turtle/TriG files in git and generates the site from them at build time. No triple store or SPARQL endpoint until P2.
- **FR-KG-07, FR-KG-08 and RT-08 move to P2** (E9). P1 uses a minimal local event class and records each date with its precision.
- **NFR-ACC-03 (mobile-first) is dropped.** NFR-LANG-02, NFR-LIC-04 and NFR-COST-01 are confirmed. NFR-ACC-04's target is decided in its own story.
- **Answered:** OQ-03 (server logs fine), OQ-06 (out of scope), OQ-07 (static schedule chosen from a proposal). OQ-01 uses a placeholder until its story.
- **Epic placement differs from the outline in three places:** the first live site sits at the end of E2; "spread everywhere, yet not true" (FR-CNT-08) sits in E4; "today compared with the past" (FR-WEB-05, FR-DAT-02) sits in E7. FR-CNT-09 is a time-boxed story in E3; FR-TST-10 and `:derivedFrom` are in E10 only.
