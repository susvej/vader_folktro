# Search pilot: Gemini or Claude for finding published assessments (story 4.6)

Run 2026-12-26. Ten sayings that already have verdicts in the graph (chosen across the Swedish, Norwegian, German and English works), searched without the stored answers. Every cited page was opened by script and the quoted passage looked for (found = at least 80 % of its words).

| | Claude (Sonnet agent, web search and fetch) | Gemini 3.8 Flash (Google search) |
| --- | --- | --- |
| Citations | 30 | 32 |
| Passage found on the page | 30 | 8 |
| Page opens, passage not there | 0 | 9 |
| Page does not open | 0 | 15 (10 of them "404 not found") |
| Sayings where a stored source was found (same address) | 3 of 10 | 1 of 10 |
| Sayings with no answer | 1 (none published found) | 2 (Gemini's copyright filter) |

**Result: Claude searches.** 8 of 32 Gemini citations could be verified, so checking them would mean searching again.

## Limits

- Ten sayings, one Gemini model, one day.
- The two did not work the same way. The Claude agent opened the pages and checked its quotes before answering; Gemini answered from search results. The difference measured is between these two methods as much as between the models.
- "Stored source found" counts only the same address. Both also cited other pages from the same publishers.
- A few pages that did not open may block scripts (2 "403", 1 "429", 1 time-out).
- Claude's passages support their verdicts, some only loosely (the storm-cloud saying, the calm-before-storm saying). The stored answers were not re-judged.

## The Gemini runs

Only the fourth run used Google search, and it is the one reported above. Runs 1 to 3 answered from memory: with a JSON-only answer requested, search was never called, even when the prompt asked for it. Any later Gemini search must ask in plain prose, format in a second call, and check `webSearchQueries` in the response.

## Cost

- Claude: about 140,000 tokens and 4 minutes for 10 sayings.
- Gemini: small for runs 2 to 4; run 1 used about 3 million tokens by reading pages (about 2 to 3 USD at list price, an estimate).
