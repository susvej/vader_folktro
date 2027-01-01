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
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-weather-that-changed-history/tickets/story-the-verified-seeds-are-short-factual-event-pages-linked-to-sayings-plan.md`
  resolved: 2026-12-24, the builder downloaded the PDF; it was read in full and the event was added as event:1743-1748-nigardsbreen (precision years, 1743/1748, as the paper dates the farm's destruction to 1743 and the maximum to 1748). `precision:decade` still has no real event.
  summary: Jostedalsbreen at its maximum about 1750 (farms Nigard and Tungøyane) was left out of the 6.2 events because its condition, reading [46] Gjerde, Hoel & Nesje 2023 (The Holocene 33(11), doi:10.1177/09596836231185830) in full first, could not be met; write it once the paper is read. `precision:decade` (EDTF 175X) has no real event until then.
  evidence: Only the abstract was reachable on 2026-12-24 (SAGE, BORA/NVA and the repository PDF refused automated download); the NVA repository record lists the published PDF as CC BY 4.0, so it can be downloaded in a browser. The omission is also noted in tests/test_events.py.
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-swedish-sayings-are-in-the-graph-with-attestations-day-names-observable-flag-and-class-plan.md`
  summary: Spike 6 rows whose feast name contradicts their date (e.g. "Jul" on 10 May, "Dymmelveckan" on 24 Oct, "Fyrtio martyrer" on 18 Apr) now get the almanac name of the date silently; list and fix them in a review pass.
  evidence: Story 3.1 review pass 2, triage row 17; the day-name table always wins, so the conflict no longer shows in the graph or the import report.
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-swedish-sayings-are-in-the-graph-with-attestations-day-names-observable-flag-and-class-plan.md`
  summary: `vaderlore-import` and tests/test_import.py read the untracked `corpus/` folder (Folke licences, page images), so a clean checkout cannot regenerate graph/sayings/sv.
  evidence: Story 3.1 review pass 2, triage row 20; settles when the other session commits `corpus/` or the needed licence/scan data is copied into a tracked file.
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-swedish-sayings-are-in-the-graph-with-attestations-day-names-observable-flag-and-class-plan.md`
  summary: The importer deletes any file in graph/sources/ that carries its generated header and is not in the current run; story 3.2 must not reuse that header for its own sources without per-importer ownership.
  evidence: Story 3.1 review pass 2, triage row 21; `write` keys removal only on the header constant.
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-the-unread-pools-are-mined-wander-s-commentary-the-rest-of-f-plan.md`
  summary: merge.py's append mode refuses a corrected stored digest or a new event in events.jsonl (row counts must match), so the only way to apply one is `--fresh`, which renumbers every id and renames every saying IRI in the graph; add an id-keeping path (e.g. carry ids over by digest file and row position, or by text) before such a fix is needed.
  evidence: Story 3.4 review pass 1, triage row 2; the old feast/date conflicts listed above are such digest fixes.
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-undated-sayings-are-grouped-into-motifs-across-languages-plan.md`
  summary: A story about comments on sayings (none exists yet): explain old words and context, starting with trängeny (u06189), the root ends of the sheaves (u13910) and mouron (u11296). Also a verdict proposal for u11296 and eight sayings whose wording needs context.
  evidence: Owner's notes on the 3.5 pilot, 2026-12-26, kept in research/content-volume/owner-notes-2026-12-26.md.
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/tickets/story-widespread-untrue-sayings-are-told-as-spread-everywhere-yet-not-true-plan.md`
  summary: The Sjusovare verdict (June 27) mentions German institutes' partial support without citing them, and its analysis speaks of Scandinavia while German variants carry the mark.
  evidence: verdicts-mapped.jsonl rests the verdict on naar-det-regner-paa-syvsoverdagen on the Yr and TV 2 sources only; fix in story 4.6 by adding the German sources or rewording the comment. Owner, 2026-12-26: acceptable as it is; optional.

- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-website-experience/tickets/story-a-static-year-schedule-is-proposed-and-the-builder-chooses-it-plan.md`
  summary: The lookup's fallback saying can be tied to a month, season or movable feast, not undated.
  evidence: `fallback_sayings` sees only `:calendarDay` and `:dayName`; about 600 of the observable Swedish sayings it can pick are month, season or movable in unique-sayings.jsonl.

- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-website-experience/tickets/story-the-start-page-shows-dagens-ordsprak-with-click-to-reveal-and-the-daily-history-item-plan.md`
  summary: The start page's reveal does not show story 4.5's mark "Spritt överallt, men stämmer inte"; a marked variant says "Vi har inte prövat det här ännu" and only links to the assessed variant.
  evidence: `Site.answer` reads only the saying's own verdicts; `Site.stories_of` holds the mark and is used by saying pages alone. No January 2027 saying is marked; later months and fallback sayings may be.

- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/tickets/story-every-saying-has-a-verdict-or-a-recorded-no-prior-work-outcome-plan.md`
  summary: A tier changed on the 4.6 review page keeps the tier reason written for the proposed tier.
  evidence: `review.apply` rewrites only the **Tn** label; `TIER_REASON_SV` and the survey row's text are published as written.
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/tickets/story-every-saying-has-a-verdict-or-a-recorded-no-prior-work-outcome-plan.md`
  summary: A saying added after the first survey would get a no-prior-work record dated 2026-12-23.
  evidence: `outcomes.turtle` falls back to SURVEY_DATE for any saying not in searched.jsonl; settle by checking whether new sayings are ever added without a search.
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-operations-privacy-compliance/tickets/story-the-site-passes-a-licence-attribution-and-privacy-audit-before-launch-plan.md`
  summary: Make "Samma ämne" useful, all three (owner, 2026-12-27): name the topic in the heading; choose the 12 shown by the same calendar day or shared words (script, or bge-m3 similarity); give sayings finer topics (such as loon, cuckoo, swallows) beside the broad ones.
  evidence: The section shows the first 12 by ID among all sayings with the topic ("animals" tags 1,795); only about 14 broad topics are in real use, only 2 sayings have more than one, and motifs have no topics. Example: saying det-bada-ocksa-styggt-vader-nar-b5adda, about a loon.
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-operations-privacy-compliance/tickets/story-the-site-passes-a-licence-attribution-and-privacy-audit-before-launch-plan.md`
  summary: Make the Isof "Ställe" usable (owner, 2026-12-27): instead of "uppteckning ifgh04624_203992_5", show a link such as "Uppteckning IFGH 4624, Marstrands stad, Bohuslän, 1941" to https://sok.folke.isof.se/records/<id>; place and year come by script from the downloaded import data.
  evidence: About 1,260 saying files carry such a locator, which a reader cannot use. The link for ifgh04624_203992_5 opens the right record (checked 2026-12-27), dropping the "_5", so the reader still searches the record (about 50 pages). Whether 5 is the page number is unchecked.
- source_plan: none
  summary: New story, wanted before 2027-01-01 and built after 8.2 (owner, 2026-12-27): a filter panel on "Alla ordspråk" for topics (one or more), month, calendar day, saints' day and source. Suggested beside these: free-text search, language, verdict, year of the citation, has page image, observable.
  evidence: Of 12,511 sayings about 3,200 have a calendar day and 3,700 a day name (which also holds weekdays and movable feasts). Month-only precision is in the import data, not the graph; province is not in the graph. The page is already 2.6 MB, the full list must show without scripts, and the audit's scan and tests allow only today.js, so they must learn the second script.
- source_plan: `tickets/epic-testing-and-verdicts/tickets/story-testable-sayings-carry-a-test-recipe-or-an-observation-protocol-plan.md`
  summary: A saying with two signs, such as the red sky at evening and morning (Matt 16), gets a protocol for only one of them.
  evidence: Both Matthew red-sky files are coded evening_sky only, so the morning half has no protocol (quick review, 2026-12-27).

- source_plan: tickets/epic-testing-and-verdicts/tickets/story-a-handful-of-sayings-are-tested-on-historical-series-with-method-and-provenance-plan.md
  summary: Own tests of the 17 testable January sayings (research/own-tests/january-test-design.md), as a story of their own.
  evidence: Owner decision 2026-12-27; two to three times the size of story 4.4, needs German and English series, and should wait until an expert has read the method.

- source_plan: none
  summary: Show the saint a saying itself names beside the Swedish day name, such as "Ferdinand (i källan: Rosamunde), 3 april" (owner, 2026-12-27; not needed before 2027-01-01).
  evidence: The site gives every saying on a date the Swedish day name. bringt-rosamunde-sturm-und-wind-so-db6562 names Rosamunde, and Reinsberg 1864 puts it on 3 April (scan checked). The import data already has the feast name ("feast" in sayings.jsonl).
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-operations-privacy-compliance/tickets/story-the-site-passes-a-licence-attribution-and-privacy-audit-before-launch-plan.md`
  summary: Correct the Reinsberg 1864 page numbers, which follow the scan's image numbering, not the printed page (owner, 2026-12-27; not needed before 2027-01-01).
  evidence: The attestation of bringt-rosamunde-sturm-und-wind-so-db6562 says "s. 130 (bild 131)"; the scan shows printed page 118. 1,467 saying files cite source:reinsberg-1864; only this page is checked. The scan link leads to the right page. The audit checks that a locator exists, not that it is right.
- source_plan: tickets/epic-testing-and-verdicts/tickets/story-a-handful-of-sayings-are-tested-on-historical-series-with-method-and-provenance-plan.md
  summary: A person's approval (reviewed_by) of our verdict on a tested saying does not reach the graph.
  evidence: apply_own_tests replaces the ours record with the test result, which has no reviewed_by. No tested saying has an approval today. An approval must be tied to the text it approved (quick review, 2026-12-27).
- source_plan: none
  summary: Call Claude just "Claude" everywhere, without "AI-assistent från Anthropic", which is repeated too much (owner, 2026-12-28; done the same day as "Claude (AI)", and Gemini as "Gemini (AI)").
  evidence: The long form was in the agent label in graph/agents/agents.ttl (sv "Claude (AI-assistent från Anthropic)", en "Claude (AI assistant by Anthropic)"), which saying pages show, in the Om sajten text in src/vaderlore/about.py ("en AI-assistent från Anthropic"), and is expected by tests/test_verdicts.py.

- source_plan: none
  summary: Swap the pictures with example sayings on Om sajten every month, each month showing one of the top 12 topics (owner, 2026-12-28; fix after 2027-01-01).
  evidence: The pictures are now a fixed set of bird sayings (BIRDS and bird_cards in src/vaderlore/about.py). To settle when the story is written: pictures and example sayings for 12 topics, which topic goes with which month, and how the static site changes on the first of the month.

- source_plan: none
  summary: Show the geographic place each saying comes from, such as the parish (socken), preferably with a Google Maps link; when only the country is known (such as Tyskland), the country alone is fine (note from Kerstin, passed on by the owner, 2026-12-28; fix after 2027-01-01).
  evidence: Kerstin's example is https://vader.vejdemo.se/saying/arter-skulle-sas-i-nedan-vid-ee8980/, which shows only "Ställe: frågelista NM 27, dokument 1-3, s. 77, mening adb83006". The import data (research/content-volume/sayings.jsonl) has no place for that record, so it would have to be looked up in the source. Place names exist there for 2,270 Swedish records (see story-a-map-shows-where-sayings-come-from and the Isof "Ställe" item above); they are not in the graph. A saying's language does not give its country (German is not only Germany).
- source_plan: `_bmad-output/initiative-vaderlore-och-historia/tickets/epic-testing-and-verdicts/tickets/story-the-testable-february-sayings-are-tested-on-historical-series-plan.md`
  summary: Side notes and uncertainty texts under the "today" (Sweden) answer can rest on a variant computed on another country's series, e.g. 8 February.
  evidence: `side_note` and the uncertainty text scan every variant of the test, and variants run on the history series; older than story 4.8.
