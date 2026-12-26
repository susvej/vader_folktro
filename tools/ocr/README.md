# Re-OCR of the lore sources

`reocr.py` downloads page images of the scanned books found in spikes 1.2 and 1.3. It transcribes each page with Gemini (or Tesseract, if installed) and writes clean text to `corpus/<source-id>/`.

The sources are listed in `sources.toml`. Each entry gives the host, the page range and the language, and points back to its row in the source sheets. To add a book, add an entry.

## Setup

1. Install [uv](https://docs.astral.sh/uv/). The script declares its own dependencies, so it needs no project install.
2. Get a Gemini API key at <https://aistudio.google.com/apikey> and set it for the session:
   - PowerShell: `$env:GEMINI_API_KEY = "…"`
   - Git Bash: `export GEMINI_API_KEY=…`
3. Optional: run `uv run tools/ocr/reocr.py models` to see which models your key can use. The default model is `gemini-3.8-flash`. Pick another with `--model`, or set `GEMINI_MODEL`.

## Workflow

```sh
uv run tools/ocr/reocr.py list                          # the registry
uv run tools/ocr/reocr.py pages hildebrandsson-1883     # page count and image URLs
uv run tools/ocr/reocr.py sample bondepraktikan-1892    # 3 spread-out pages, to judge quality
uv run tools/ocr/reocr.py ocr bondepraktikan-1892       # the whole book (resumes if stopped)
uv run tools/ocr/reocr.py quality bondepraktikan-1892   # flags pages that look wrong
```

- `--pages 10-20,25` limits any command to those pages. Page numbers are image positions at the host, not printed page numbers.
- `ocr` skips pages that already have text. Use `--force` to redo them.
- `--engine tesseract` uses a local Tesseract instead (see below).
- `sample --engines gemini,tesseract` runs both engines on the same pages, so you can compare them.

## Output

```
corpus/
  .gitignore                    ignores .cache/
  .cache/<id>/                  page list and downloaded images (re-fetchable, not committed)
  <id>/source.json              registry entry
  <id>/pages/<engine>/0001.txt  one page of text
  <id>/pages/<engine>/0001.json engine, model, tokens, image URL, quality signals
  <id>/<id>.<engine>.txt        all pages joined, with "=== page N ===" markers
```

## Judging quality

The quality numbers are cheap signals and do not measure accuracy:

- `wordlike`: the share of tokens that look like words.
- `odd_chars`: stray symbols.
- `[?]`: words the model marked as unreadable.

They catch blank or garbled pages, but not plausible misreadings such as "Tlie" for "The". Open a few images from `corpus/.cache/<id>/img/` next to their `.txt` files and read them. Pay most attention to Fraktur, which appears in Bondepraktikan 1662, Reinsberg, Müldener and parts of the 1892 Bondepraktikan.

The Gemini prompt asks for a diplomatic transcription: original spelling, original line breaks, end-of-line hyphens kept, long s written as s, and unreadable words marked `[?]`. It asks for no corrections or commentary. Running a book again gives slightly different output. Temperature is 0, but that is not a guarantee.

Known habits of the output (run of 2026-12-24):

- Gemini sometimes keeps the long s (ſ) despite the prompt, and often marks italics with `*asterisks*`, mostly in Swainson, Inwards and the dictionaries. Strip both before matching text.
- **RECITATION refusals.** Gemini refuses some pages on every retry because it recognises the text from the web. This affected 35 pages, mostly in Inwards. An empty answer is retried twice at temperature 1, and the page is then filled with Tesseract. Its `.json` holds `"fallback"`, and the combined file marks it `(label X, tesseract fallback)`. These pages are all roman type, which Tesseract reads well.
- `spend` counts only successful requests. Refused and failed requests are also billed, so check AI Studio for the real figure.

## Hosts and manners

- Images are downloaded one at a time with a pause between them. They are cached, so a re-run does not fetch them again.
- Gemini calls run in parallel (`--workers`, default 4).
- HathiTrust is blocked in code: its terms forbid automated download. Use an Internet Archive copy instead.
- Credits that hosts ask for are in the `notes` field of `sources.toml` and in the source sheets.

## Tesseract (optional, free, offline)

On Windows, install the UB Mannheim build: <https://github.com/UB-Mannheim/tesseract/wiki>. The script looks for language models in `%LOCALAPPDATA%\tessdata` (or `TESSDATA_PREFIX`), so no admin rights are needed for them. That folder already has the `tessdata_best` models `eng`, `osd`, `swe`, `deu`, `deu_latf` (German Fraktur), `dan`, `nor`, `nld`, `fra`, `pol`, `est`, `fin`, `lat` and `isl`, plus the general `Fraktur` script model. Swedish Fraktur has no dedicated model, so `swe+Fraktur` is used. On old type, Tesseract is usually clearly worse than Gemini, so use it as a baseline.
