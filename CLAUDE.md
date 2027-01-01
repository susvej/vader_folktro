# CLAUDE.md

## Lower token cost, same quality

Claude runs on a Claude Pro plan (owner, 2027-01-01: about four weeks of Pro use left from that date). Running into the usage limit is acceptable: work can wait a few days. Gemini is paid per token, so it is no longer a way to save Claude usage.

The goal is to keep quality and lower Claude token cost. Before planning or building any task that handles many items (sayings, pages, sources, verdicts, translations) or repeats the same step, investigate whether part of it can run without Claude:

1. **Deterministic scripts** (counting, joining, filtering, carrying a value along existing links): free and exact. Prefer them whenever the rule can be written down.
2. **Local models in Ollama** (`http://localhost:11434`, free, on this machine): RTX 5060 (8 GB video memory), 80 GB RAM.
   - `bge-m3` (embeddings): good at finding similar sayings, candidates and near-duplicates across languages. Trial 2026-12-26: 13,143 sayings in about 3.5 minutes; it only proposes, because it confuses opposite rules and different saints' days.
   - `gemma4:e4b` (text): fine for simple translation and sorting with spot checks; weak as a judge (5 of 8 test pairs right, about 15 s a pair) and weak at Swedish prose. Not good enough to extract sayings: on 27 pages of Ström 1926 (trial 2026-12-26, `tools/local-trials/extract_trial.py`) it found 32 of the 68 sayings of the stored extraction, missed most figurative ones, and added 47 rows, mostly farm proverbs without weather; no false finds on pages without sayings. Usable at most as a page filter (which pages hold sayings), not as the extractor.
   - `qwen3-vl:8b` (reads images): failed at text extraction (empty answers in JSON mode, runaway output without it). As an OCR engine for old typefaces it is untested.
3. **Gemini API** (paid per token): use it only where it would give **better quality than Claude alone**, for example as an independent second judge, and **ask the owner first**, saying what gets better and roughly what it costs. Never use it just to save Claude usage. This also holds for existing commands that call Gemini. Key in the Windows user variable `GEMINI_API_KEY`.
4. **Claude**: writes the scripts, checks samples, does reasoning, research and public Swedish text, and the bulk judgement that scripts and local models cannot do safely (in small, prepared batches; spread over days if the limit is reached).

Use a cheaper option only where the risk of quality loss is low. Where a local model or script would carry a medium or high risk of quality loss, keep Claude for that part, or let the cheap step only propose and something stronger decide. Measure before relying on it: run the cheap option on a sample that already has a known good answer and report what it found and missed.

**Present the options to the owner** before the plan is approved: for each part of the task, the options (script, local model, Claude, and Gemini only if it would raise quality), with pros, cons, the quality risk (low, medium, high) and the expected saving, and a recommendation. The owner decides.

Coding sessions save most by running on a cheaper Claude model (Sonnet) and keeping context small; local models do not help there.
