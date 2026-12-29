# Story 3.10: plan and pilot (2026-12-27)

Branch `story/3-10-modern-swedish`. Nothing committed. Status: round one and two of the pilot and the January sayings done; see the end.

## Files

| File | Content |
|---|---|
| `tools/modern-swedish/pilot.py` | selects the 50 sayings (`select`) and calls Gemini (`gemini`), replies cached |
| `tools/modern-swedish/claude_pilot.py` | B: Claude alone, written before the Gemini replies were read |
| `tools/modern-swedish/claude_split_pilot.py` | A: Claude's explanations of the flagged sayings |
| `pilot-input.jsonl`, `pilot-gemini.jsonl`, `replies/` | input, Gemini answers, raw replies (here) |
| `pilot-compare.md` | A and B side by side (here) |

## Pilot result

Judged by Claude, which also wrote B and the explanations: not an independent check.

| | A: Gemini + Claude | B: Claude alone |
|---|---|---|
| Translations wrong or still old Swedish | 9 of 50 (nos. 0, 2, 3, 4, 11, 14, 29, 31, 46) | 5 marked doubtful (13, 20, 27, 33, 36); others not independently checked |
| "blädror" replaced | 0 of 2 | 2 of 2 |
| Flagged for explanation | 32 of 50 (6 of the 20 random) | 30 explanations written |
| Missed explanations | 1 of 18 unflagged (no. 45) | not measured |
| Unsure flags | 0 of 50, so useless for checking | |
| Gemini cost | 5,267 in + 9,887 out tokens = about 0.04 USD, 0.0008 USD a saying | none |
| Claude tokens, pilot (estimated from characters) | about 2,500 in + 1,100 out | about 5,300 in + 3,500 out |
| Claude tokens, full run (estimate) | about 160,000-180,000, checks included | about 600,000, plus re-reading of context |

Full run, Gemini: about 3 USD before 2027-01-01, about 6 USD after (introductory price, from third-party
pages; check ai.google.dev/pricing). Flagged sayings in the full run: perhaps 1,000-1,500 (small sample).

## Options per part

| Part | Option | Quality risk | Note |
|---|---|---|---|
| Choose sayings, context, word lines, checks, storage | script | low | free |
| Translation, word list, flags | Gemini | medium, lower with the fixes below | cheap |
| | Claude | low to medium | about 3-4 times the Claude tokens |
| | gemma4 (local) | high | weak Swedish |
| Explanations | Claude | low to medium | recommended |
| | Gemini | medium | not tried |
| Find old words left in translations | script, bge-m3 not needed | low | free |

Recommendation: the split, after these fixes and a second run of the same 50 (cents):

1. Prompt: the translation must replace old words ("blädror" to "bubblor", "långsamt regn" to "långvarigt regn") and old grammar.
2. Thinking level "medium" instead of "low".
3. Word kinds: a sound or spelling form of the same word ("e" for "är", "Stjärnur") is "form" and gets no line.
4. Do not flag a saying for explanation when the word list already explains it.
5. Script check: a word listed or explained as old must not remain in the translation; old spellings
   (hv, dt, w, äro, skola) must not remain. Claude redoes the sayings that fail.

## Build, after the choice

1. Update tickets 3.10 (takes the Swedish part of 3.9) and 3.9 (other languages, January).
2. Full Gemini run (same script, all sayings, batches of 25), then Claude's explanations in batches.
3. Check at least 150 results; report error rates; leave out and list doubtful parts.
4. Store in `graph/modern/` (separate from the importer's files): `:modernText`, `:wordNote`,
   `:explanation`, each with who wrote it (Gemini or Claude), no check by a person. Ontology and shapes.
5. Saying page: translation, word lines, explanation, marked as ours and unchecked. Modern text into
   `data-x` in `Site.filtered_sayings`; `filter.js` unchanged.
6. Verify (check, pytest, site, audit: 4 expected NFR-LIC-03 findings); ask before commit, merge, push.

Explanations can be left out of the build without touching translations.

## Open questions for the owner

1. A (split) or B (Claude alone)?
2. Dagens ordspråk: show translation, word lines and explanation there too?
3. "Våtarv" and "herreman" occur only in Swedish translations of English and Danish sayings, which are
   in 3.9 (January). Pull those explanations into this story, or wait?
4. Plant and animal names in explanations are not yet checked against a reference (full run).

## 2026-12-27, later: the owner's new split

"Claude does all the things for only the chosen January sayings. Then you do the pilot (not retranslating
the January sayings)."

**January (31 sayings, done):** `tools/modern-swedish/january.py` writes `january.jsonl` and
`january-review.md` (here). 16 modern versions, 10 with word lines, 25 explanations (11 hold our own
interpretation), 1 doubt (22 January 2027, slot no. 22). The explanation is folded on Dagens ordspråk, to keep it under 120 words.
Approved by the owner 2026-12-27; in graph/modern/ and on the site. The full run must skip these ids.

**Pilot, round two (done):** `pilot.py gemini2` and `pilot.py check`; `pilot2-gemini.jsonl`,
`pilot2-result.md`. None of the 50 is a January saying.

| | Round one | Round two |
|---|---|---|
| "blädror", "bublor", "långsamt" left in | 4 of 5 sayings | 0 |
| Translations wrong | 9 of 50 | 3 wrong (14, 31, 46), 3 still old-fashioned (4, 11, 29) |
| Misleading word lines | at least 46 | 13, 31, 45, 46 |
| Flagged for explanation | 32 | 26 (45 still missed) |
| Unsure flags | 0 | 0 |
| Gemini tokens (in, out incl. thinking) | 5,267 / 9,887 | 5,669 / 24,568 |
| Cost, 50 sayings | 0.04 USD | 0.10 USD |

Full run estimate: about 6.50 USD before 2027-01-01, 13 USD after. Check of the full run: Gemini's unsure
flags cannot be used; use `check`, plus a sample that is heavy on dialect and pre-1800 wording (where all
round-two errors were).

## 2026-12-27, the full run (the other Swedish sayings)

Branch `story/3-10-modern-swedish-all`. `tools/modern-swedish/full.py` (Gemini, round-two prompt),
`explain_input.py`, `full_build.py` writes `graph/modern/sayings.ttl`.

- Gemini: 3,383 of 3,383 answered; 381,953 tokens in, 1,096,975 out (thinking included).
- Word lines: Claude checked all 1,438 distinct old-word pairs and passed 487 (`pairs_ok.py`);
  a second reading of the finished lines removed about 150 of those (`pairs_bad.py`).
- Check of 160 results (65 dialect, 55 before 1800, 40 random): 4 translations wrong (2.5%),
  1 more found by a length check. About 5 explanations missed among about 65 unflagged.
- Graph: 2,508 modern versions, 384 sayings with word lines, 1,713 explanations (339 our
  interpretation). 35 flagged sayings have none, and 5 translations are left out:
  `full-owner-list.md`.
- Explanations are not checked against the sources one by one, and plant and animal names mostly
  not against a reference.

## 2026-12-29: proofreading

Branch `fix/3-10-proofread`. `tools/modern-swedish/verify.py` lets Gemini flag errors; the fixes are in
`verify-fixes.json`, which `full_build.py` applies (the owner's `full-corrections.json` wins over it).

- Trial on the 160 checked sayings: Flash found 1 of 4 known translation errors, Pro 0, a fresh Claude
  agent 1. Counting the errors the tools found, at least 11 of 160 (about 7%) were wrong, not 2.5%.
- Flash on all: 2,855 checked, 125 flagged (335,529 tokens in, 1,053,611 out). Claude judged each;
  95 sayings changed.
- A second pass by a fresh Claude agent on the 134 sayings before 1800: 11 reported, 9 applied.
- 103 sayings changed in all (some in both passes). Errors remain; no person has checked the texts.
