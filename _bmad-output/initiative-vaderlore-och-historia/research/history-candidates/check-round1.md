# Round 1 check of the candidate events, 2026-12-29

`tools/verify-events/verify.py` compared each English entry with its linked Wikipedia article
(numbers by script, claims by Gemini). On six entries with 8 planted errors it caught all 8.
The full run on 52 entries cost about $0.43; its raw output is `check-round1.json`, made before
the corrections. This is not verification for publishing.

Corrected in both languages: entries 2, 3, 4, 7, 8, 12, 13, 15, 20, 22, 24, 31, 32, 33, 34, 35,
48 and 50.

Kept, but the linked article does not show them; confirm from another source before use:

- 1 Salamis: the wind unsettling the Persian ships.
- 9 Campanius: the Delaware, no instruments, the grandson (Ludlum has these).
- 10 London fire: the dry summer before it.
- 11 Boston: a southeasterly storm (Ludlum has this).
- 14 Hard winter: the whole account; the article is about Morristown, not the winter.
- 17 France: the July 1788 hail, the severe winter, the price peak on 14 July.
- 18 Gabriel: that the rain postponed the rising.
- 21 Waterloo: that a Tambora link is disputed.
- 25 Irish famine: the mild, wet weather.
- 30 Titanic: moonless, unusually much ice.
- 52 Sweden 2018: failed harvests and grazing.
