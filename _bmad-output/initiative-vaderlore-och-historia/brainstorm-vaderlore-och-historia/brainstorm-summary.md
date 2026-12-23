# Brainstorm summary: Väderlore & väderhistoria för Kerstin

**Session:** 21–23 December 2026 · Creative Partner mode · source log: [ideas.md](ideas.md). The `L##` references below are line numbers in that log.

**Topic:** a public Swedish website, followed later by a private conversational agent for Kerstin. It combines two strands:
- **Weather lore, tested:** traditional weather sayings in Swedish, English and other languages, checked against real data and prior work.
- **Weather that changed history:** short factual stories where the weather decided the outcome.

**Key**

| Mark | Meaning |
|---|---|
| ✅ | the builder chose or confirmed it |
| ⭐ | the builder's explicit favourite |
| 💡 | the coach suggested it and the builder accepted it |
| ❌ | rejected |
| ❓ | left open |

**MoSCoW** (M = Must, S = Should, C = Could) comes from the convergence step. **P1** is the website; **P2** is the agent, built after Kerstin approves the site and the content is locked.

## Techniques used

1. **Almanackspromenaden (Almanac Walk), invented:** eight stops through the year, from midwinter to Anders.
2. **Ordspråket inför rätta (Put the Saying on Trial), invented:** the case was *Kvällsrött och morgongrått / Red sky at night*.
3. **Trippelstormen (Triple Storm), invented:** knowledge-graph design driven by triples, where every node or link has to make a feature possible.
4. **Tre vittnen till stormen (Three Witnesses to the Storm), invented:** Karl X Gustav's march across the frozen Belts, 1658.
5. **Worst Possible Idea:** the agent, rigour, access and operations.
6. **Convergence:** affinity clustering, then MoSCoW.

## Ideas by theme

### A. The daily experience on the website
- ✅ A "this weather in the past" corner for **hemma**: Stockholm plus Uppsala, Södertälje, Norrtälje and Västerås (L30). **S**
- ✅ Today's weather from the SMHI API compared with the same date historically, using temperature and precipitation or cloudiness (L31). **S**
- ✅ A daily history item tied to the date, matched as an exact day, a month and year, or a season (L32). **M**
- ✅ A daily saying: Kerstin guesses, then clicks to reveal. Her guess isn't recorded (L33). **M**
- ❌ A reveal in several layers with a chart; it should stay one simple reveal (L35, L37).
- ✅ **Plan for 365 days of content** and re-evaluate later (L34). **M**, with a risk attached.
- ✅ Old Swedish day names (Sjusovardagen, Kyndelsmäss, Tjugondag Knut) alongside the modern date (L56). **M**
- ✅ Multilingual variants side by side on prediction days such as Kyndelsmäss (L45). **S**
- ✅ Historical temperature trends Kerstin can post about as a climate coach (L46). This becomes a **static story, S** (L159).
- 💡 Shareable cards with the source credit built in (L47). **C**
- 💡 A "then and now" comparison for holidays tied to nature (L61). **C**
- 💡 An optional icon on the phone's home screen (L139). **C**
- ❌ Streaks, badges or a "while you were away" digest. **No activity tracking at all** (L51–52).
- ✅ It isn't a garden guide (L48). Usage is seasonal and the site must tolerate long breaks (L49). The real payoff is **anecdotes to share** with the builder's dad and friends (L50).

### B. Testing and verdicts
- ✅ **Check for prior work first**: has someone already analysed the saying? (L66) **M**
- 💡 Source credibility tiers **T1–T3**, each with a reason. The AI suggests a tier and a person confirms it (L70, L72). **M**
- ✅ A credible external source can be enough for a verdict (L73). **M**
- ✅ Sayings are **not tested word for word**; each is turned into a testable claim, for example Sjusovardagen (L57). 💡 Every tested saying shows **Ordagrant** (the literal wording) and **Testbart** (the claim we tested) (L59). **M**
- ✅ Two ways to test: we run the test ourselves, or we give a **testrecept** (test recipe) so Kerstin can do it (L58). **S**
- ✅ An observation test when no data exists, such as 30 days of watching the sky (L74). It must be feasible for children and the season; Swedish summer sunsets are too late for scouts (L78). **S**
- ✅ The season matters: a verdict may need a seasonal qualification (L79). 💡 Verdicts can carry conditions (L80). **S**
- 💡 A testability class per saying: data, observation, prior work, or not testable (L76). **M**
- ✅ **The verdict scale:** Stämmer / Stämmer delvis / Stämmer inte, plus a fourth step (L83). ❓ For the fourth label, the coach suggested *Går inte att avgöra* (L84).
- ❌ A per-saying list of questions scouts usually ask; too complicated (L82).
- ⭐ **"Held better then than now"**: did sayings from the Little Ice Age era fit the early data better than recent data? (L125, L127) **C**
- ✅ Duplicating sayings SMHI has already tested is fine; citing them is about honesty, not a comparison feature (L63).

### C. Origin and language
- ✅ Sayings from other languages are welcome, shown in the original with a Swedish translation (L15).
- ✅ **"Spread everywhere, yet not true"** as a story type (L53). **S**
- 💡 A "how did it travel?" line (L54–55). **C, with a tight time limit**, because it may turn out to be hard (L155).
- ✅ **Many first-hand sources per saying**, not just the oldest (L94). 💡 These form a timeline of occurrences (L95). **S** (at least one source is **M**)

### D. Weather that changed history
- ❌ Invented or dramatised narration (L120). ✅ **A factual, history-book style** (L121). **M**
- ✅ The climate period, such as the Little Ice Age, makes the weather the main character (L123). ✅ It is stated **only when a source supports it**, with its uncertainty (L126, L128). **M**
- 💡 Events before measurements began (1658) need proxy evidence, with the type of evidence recorded (L114).
- ❓ The farmer's perspective produced no ideas (L129).

### E. Scouts
- ✅ A winter activity: scouts go into the forest and check sayings by observing (L38). ✅ A "no evidence" result is fine, because being outdoors is the goal (L41).
- ❌ Every activity using a fixed pair of sayings; too restrictive (L43).
- ✅ Every saying is marked as **observable or not** (L44). 💡 Kerstin can filter for observable sayings (L39). **S**
- 💡 *Synthesis:* the observable marker together with testability class 2 *is* the scout feature (L163).

### F. Agent (P2, Kerstin's own)
- ✅ The website and the agent are **separate products over one shared knowledge graph** (L85–86).
- ✅ Nature-tied holidays as a conversation topic (L60). **C**
- ✅ It **may write to the graph through SPARQL Update** (L88, L90, L92). ❓ Staging graph or direct write? The coach proposes staging after the content lock (L91, L167).
- ✅ **The worst outcomes, flipped:** no untrue claims, no invented content, neither impolite nor fawning (L131–133). 💡 It says "det vet jag inte" ("I don't know"), keeps three kinds of statement apart, may disagree with Kerstin if it has a source, and every quote must point to a source in the graph (L134–136).
- ✅ The agent is **Kerstin's, not public**, behind a secret link (L145).

### G. Knowledge graph and data
- ✅ **Symmetric `:variantOf`**, so no language is treated as the origin (L98). 💡 An optional directional `:derivedFrom`, only with evidence (L103).
- ✅ `:Saying :hasPrimarySource :Source`, with bibliographic datatype properties (L99). `:hasID` gives the URL slug (L100).
- ✅ **`:hasTopic`** links to topics with multilingual SKOS labels (L101). ✅ It is **the joint between sayings and events** (L110).
- ✅ `:Saying :hasTruthVerdict / :hasTruthComment / :hasPossibleTestMethod` (L102).
- 💡 Accepted as a group (L108): the verdict as its own node, an `:Attestation` node, topics as a SKOS concept scheme aligned to Wikidata, and dereferenceable IRIs.
- ✅ `:WeatherRelatedEvent` as a subclass of an existing event ontology (L109). 💡 Dates with uncertain precision via EDTF or OWL-Time (L112).
- ✅ Look at existing open weather databases and ontologies (L115). 💡 A hybrid hypothesis: raw series stay outside the graph, described with DCAT; the graph stores derived results (L116–117).

### H. Access, privacy and operations
- ✅ No login (L137). ✅ No app (L138). ✅ **A public site** (L142).
- 💡 Kerstin's name as a public source needs her consent under GDPR (L143).
- ✅ The worst case for the builder is **losing all the content**. 💡 Flipped: the graph's master copy lives in git, the agent's writes are exported nightly, and there are off-site backups with a tested restore (L147–150).
- ✅ Corrections reach the builder by **email** and are added as quotes with Kerstin as the source (L87).

## Decisions from convergence

- **The phases:** website first. When Kerstin is happy with it, the content is locked, and then the agent is built (L156).
- **Story 1** is to research how far others have already done this work (L161).
- The requirements for gathering content must state that **sayings with no evidence are fine to record** (L158).
- The testing story must state that **sayings aren't tested word for word** (L160).
- The knowledge-graph story must include **symmetric `:variantOf` and `:hasTopic` as the joint** (L162).

## Synthesis (the links that matter most)

1. **Prior work first, on two levels:** the same model covers the whole project (story 1) and each saying (external verdicts with T1–T3).
2. **Negative results are what produce the anecdotes:** no evidence, "Stämmer inte", "spread everywhere but untrue", "held better then".
3. **One derived-data pipeline:** the trend story, today compared with the past, our own tests and "held better then" all come from it.
4. **The observable marker plus observation tests are the scout material.**
5. **Website → content lock → agent:** this keeps the risk low and turns the agent into the learning project.
