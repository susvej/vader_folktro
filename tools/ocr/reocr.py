# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "httpx>=0.27",
#     "pillow>=10.4",
#     "google-genai>=1.0",
# ]
# ///
"""Re-OCR the digitised lore sources into clean page text.

Fetches page images from the hosts the spikes found (IIIF manifests from
Internet Archive, KB, Wellcome and MDZ; Litteraturbanken facsimiles; Project
Runeberg; multi-page files on Wikimedia Commons). Transcribes each page with
Gemini (default) or a local Tesseract, and writes one text file per page plus
a combined file per source.

Run with uv (dependencies are declared above):

    uv run tools/ocr/reocr.py list
    uv run tools/ocr/reocr.py pages bondepraktikan-1892
    uv run tools/ocr/reocr.py sample bondepraktikan-1892 --n 3
    uv run tools/ocr/reocr.py ocr bondepraktikan-1892
    uv run tools/ocr/reocr.py quality bondepraktikan-1892
    uv run tools/ocr/reocr.py models

The source registry is tools/ocr/sources.toml. Output goes to corpus/<id>/.
See tools/ocr/README.md.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import tomllib
import unicodedata
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
REGISTRY = HERE / "sources.toml"
CORPUS = REPO / "corpus"
CACHE = CORPUS / ".cache"

USER_AGENT = "vaderlore-ocr/0.1 (small non-commercial research project)"
DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
DEFAULT_MAX_WIDTH = 2400
POLITE_DELAY = 0.5  # seconds between image downloads from one host

# Hosts we never fetch from automatically. HathiTrust's Acceptable Use Policy
# forbids automated download; use an Internet Archive copy instead.
BLOCKED_HOSTS = ("hathitrust.org", "babel.hathitrust.org")


# --------------------------------------------------------------------------
# Registry


@dataclass
class Source:
    id: str
    title: str
    kind: str  # ia | iiif | litteraturbanken | runeberg | commons
    ref: str
    lang: str = "sv"
    script: str = "antiqua"  # antiqua | fraktur | mixed
    pages: str = ""  # e.g. "107-214,220"; empty = all
    tesseract_lang: str = ""
    sheet_row: str = ""
    notes: str = ""
    thinking: str = ""  # Gemini thinking level for this source; empty = default


def load_registry() -> dict[str, Source]:
    with REGISTRY.open("rb") as fh:
        data = tomllib.load(fh)
    out = {}
    for entry in data.get("source", []):
        src = Source(**entry)
        out[src.id] = src
    return out


def get_source(sid: str) -> Source:
    reg = load_registry()
    if sid not in reg:
        sys.exit(f"Unknown source '{sid}'. Run 'list' to see the registry.")
    return reg[sid]


def parse_ranges(spec: str, total: int) -> list[int]:
    """'1-5,9' -> [1,2,3,4,5,9] (1-based, clipped to total). Empty = all."""
    if not spec:
        return list(range(1, total + 1))
    out: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return [p for p in dict.fromkeys(out) if 1 <= p <= total]


# --------------------------------------------------------------------------
# HTTP


def client() -> httpx.Client:
    return httpx.Client(
        headers={"User-Agent": USER_AGENT},
        follow_redirects=True,
        timeout=httpx.Timeout(60.0, connect=20.0),
    )


def get_with_retry(http: httpx.Client, url: str, tries: int = 6, params: dict | None = None) -> httpx.Response:
    if any(h in url for h in BLOCKED_HOSTS):
        raise RuntimeError(f"Refusing automated download from {url} (host terms).")
    delay = 2.0
    for attempt in range(1, tries + 1):
        try:
            r = http.get(url, params=params)
            if r.status_code in (429, 500, 502, 503, 504) and attempt < tries:
                ra = r.headers.get("retry-after", "")
                time.sleep(min(float(ra), 300) if ra.replace(".", "", 1).isdigit() else delay)
                delay *= 2
                continue
            r.raise_for_status()
            return r
        except httpx.TransportError:
            if attempt == tries:
                raise
            time.sleep(delay)
            delay *= 2
    raise RuntimeError(f"Failed to fetch {url}")


# --------------------------------------------------------------------------
# Page listing per host


@dataclass
class Page:
    n: int  # 1-based position in the source
    label: str
    urls: list[str]  # candidate image URLs, best first


def _iiif_image_urls(service_id: str, body_id: str, v3: bool, max_width: int) -> list[str]:
    urls = []
    if service_id:
        sid = service_id.rstrip("/")
        if max_width:
            urls.append(f"{sid}/full/{max_width},/0/default.jpg")
        urls.append(f"{sid}/full/{'max' if v3 else 'full'}/0/default.jpg")
    if body_id:
        urls.append(body_id)
    return urls


def list_iiif(http: httpx.Client, manifest_url: str, max_width: int) -> list[Page]:
    m = get_with_retry(http, manifest_url).json()
    pages: list[Page] = []
    if "items" in m:  # Presentation API 3
        for i, canvas in enumerate(m["items"], 1):
            label = _label(canvas.get("label"), i)
            try:
                body = canvas["items"][0]["items"][0]["body"]
            except (KeyError, IndexError):
                continue
            svc = body.get("service") or []
            svc = svc[0] if isinstance(svc, list) and svc else svc
            sid = (svc or {}).get("id") or (svc or {}).get("@id") or ""
            pages.append(Page(i, label, _iiif_image_urls(sid, body.get("id", ""), True, max_width)))
    else:  # Presentation API 2
        for i, canvas in enumerate(m["sequences"][0]["canvases"], 1):
            label = _label(canvas.get("label"), i)
            res = canvas["images"][0]["resource"]
            svc = res.get("service") or {}
            svc = svc[0] if isinstance(svc, list) and svc else svc
            sid = svc.get("@id") or svc.get("id") or ""
            pages.append(Page(i, label, _iiif_image_urls(sid, res.get("@id", ""), False, max_width)))
    return pages


def _label(lbl, i: int) -> str:
    if isinstance(lbl, str):
        return lbl
    if isinstance(lbl, dict):
        for v in lbl.values():
            if v:
                return str(v[0])
    return str(i)


def list_litteraturbanken(http: httpx.Client, ref: str) -> list[Page]:
    author, title = ref.split("/", 1)
    info = get_with_retry(
        http,
        f"https://litteraturbanken.se/api/get_work_info?authorid={author}&titlepath={title}",
    ).json()
    work = info["data"][0] if isinstance(info.get("data"), list) else info
    wid = work["lbworkid"]
    sizes = sorted(work.get("faksimil_sizes") or [4], reverse=True)
    pages = []
    for i, p in enumerate(work["pages"], 1):
        num = int(p["imagenumber"])
        urls = [
            f"https://litteraturbanken.se/txt/{wid}/{wid}_{s}/{wid}_{s}_{num:04d}.jpeg"
            for s in sizes
        ]
        pages.append(Page(i, str(p.get("pagename", i)), urls))
    return pages


def list_runeberg(http: httpx.Client, book: str) -> list[Page]:
    html = get_with_retry(http, f"https://runeberg.org/{book}/").text
    names = list(dict.fromkeys(re.findall(r'href="(\d{4}[a-z]?)\.html"', html)))
    return [
        Page(
            i,
            name,
            [
                f"https://runeberg.org/img/{book}/{name}.1.jpg",  # ~1400 px
                f"https://runeberg.org/img/{book}/{name}.5.png",  # ~560 px fallback
            ],
        )
        for i, name in enumerate(names, 1)
    ]


def list_commons(http: httpx.Client, file_title: str, max_width: int) -> list[Page]:
    api = "https://commons.wikimedia.org/w/api.php"
    r = http.get(
        api,
        params={
            "action": "query",
            "prop": "imageinfo",
            "titles": file_title,
            "iiprop": "size|url",
            "format": "json",
        },
    )
    r.raise_for_status()
    page = next(iter(r.json()["query"]["pages"].values()))
    info = page["imageinfo"][0]
    count = int(info.get("pagecount") or 1)
    width = max_width or 2000
    pages = []
    for n in range(1, count + 1):
        # Resolved lazily in fetch_image via the API (thumb URL per page).
        pages.append(Page(n, str(n), [f"commons:{file_title}|page{n}-{width}px"]))
    return pages


def resolve_commons(http: httpx.Client, token: str) -> str:
    file_title, param = token[len("commons:"):].split("|", 1)
    time.sleep(1.0)  # Commons rate-limits page renders; be slow
    r = get_with_retry(
        http,
        "https://commons.wikimedia.org/w/api.php",
        params={
            "action": "query",
            "prop": "imageinfo",
            "titles": file_title,
            "iiprop": "url",
            "iiurlparam": param,
            "format": "json",
        },
    )
    r.raise_for_status()
    page = next(iter(r.json()["query"]["pages"].values()))
    return page["imageinfo"][0]["thumburl"]


def list_pages(src: Source, max_width: int = DEFAULT_MAX_WIDTH) -> list[Page]:
    cache_file = CACHE / src.id / f"pages-{max_width}.json"
    if cache_file.exists():
        return [Page(**p) for p in json.loads(cache_file.read_text(encoding="utf-8"))]
    with client() as http:
        if src.kind == "ia":
            pages = list_iiif(http, f"https://iiif.archive.org/iiif/{src.ref}/manifest.json", max_width)
        elif src.kind == "iiif":
            pages = list_iiif(http, src.ref, max_width)
        elif src.kind == "litteraturbanken":
            pages = list_litteraturbanken(http, src.ref)
        elif src.kind == "runeberg":
            pages = list_runeberg(http, src.ref)
        elif src.kind == "commons":
            pages = list_commons(http, src.ref, max_width)
        else:
            sys.exit(f"Unknown kind '{src.kind}' for {src.id}")
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    ensure_gitignore()
    cache_file.write_text(json.dumps([asdict(p) for p in pages], ensure_ascii=False), encoding="utf-8")
    return pages


def selected_pages(src: Source, spec: str | None, max_width: int) -> list[Page]:
    pages = list_pages(src, max_width)
    wanted = set(parse_ranges(spec if spec is not None else src.pages, len(pages)))
    return [p for p in pages if p.n in wanted]


# --------------------------------------------------------------------------
# Images


def image_path(src: Source, page: Page) -> Path:
    return CACHE / src.id / "img" / f"{page.n:04d}.jpg"


def fetch_image(http: httpx.Client, src: Source, page: Page) -> Path:
    path = image_path(src, page)
    if path.exists() and path.stat().st_size > 0:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    last_err: Exception | None = None
    for url in page.urls:
        try:
            if url.startswith("commons:"):
                url = resolve_commons(http, url)
            r = get_with_retry(http, url)
            data = r.content
            if not r.headers.get("content-type", "").startswith("image/"):
                raise RuntimeError(f"not an image: {r.headers.get('content-type')}")
            path.write_bytes(_to_jpeg(data))
            time.sleep(POLITE_DELAY)
            return path
        except Exception as exc:  # try the next candidate URL
            last_err = exc
    raise RuntimeError(f"{src.id} p{page.n}: no image URL worked ({last_err})")


def _to_jpeg(data: bytes) -> bytes:
    """Normalise PNG/JP2 etc. to RGB JPEG for both engines."""
    from PIL import Image

    img = Image.open(io.BytesIO(data))
    if img.format == "JPEG" and img.mode in ("RGB", "L"):
        return data
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=92)
    return buf.getvalue()


# --------------------------------------------------------------------------
# Engines

LANG_NAMES = {
    "sv": "Swedish", "en": "English", "de": "German", "da": "Danish",
    "no": "Norwegian", "nl": "Dutch", "fr": "French", "pl": "Polish",
    "fi": "Finnish", "et": "Estonian", "la": "Latin", "is": "Icelandic",
}


def gemini_prompt(src: Source) -> str:
    langs = ", ".join(LANG_NAMES.get(l.strip(), l.strip()) for l in src.lang.split(","))
    script = {
        "fraktur": "The type is Fraktur (blackletter). Transcribe the letters as their modern equivalents (long s as s, round r as r) but keep the original spelling.",
        "mixed": "The page may mix Fraktur and roman type. Transcribe Fraktur letters as their modern equivalents (long s as s) but keep the original spelling.",
    }.get(src.script, "")
    return (
        f"This is a scanned page from a historical printed book in {langs}: "
        f"\"{src.title}\". {script}\n\n"
        "Transcribe ALL the text on the page exactly as printed:\n"
        "- Keep the original spelling, capitalisation, punctuation and diacritics. Do not modernise or correct anything.\n"
        "- Keep the line breaks as on the page. Keep end-of-line hyphens.\n"
        "- Include running heads, page numbers, footnotes and captions, each on their own line, in reading order.\n"
        "- If the page has columns, transcribe the left column fully before the right one.\n"
        "- Mark a word you cannot read with [?]. Do not guess whole lines.\n"
        "- If the page is blank or only an image, reply with exactly: [blank]\n"
        "Output only the transcription: no commentary, no markdown, no code fences."
    )


def ocr_gemini(img: Path, src: Source, model: str) -> tuple[str, dict]:
    from google import genai
    from google.genai import types

    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        sys.exit("Set GEMINI_API_KEY (https://aistudio.google.com/apikey) to use the Gemini engine.")
    gclient = _gemini_client(key)
    delay = 5.0
    for attempt in range(1, 6):
        if _STOP:
            raise QuotaExhausted("run stopped after quota error")
        try:
            resp = gclient.models.generate_content(
                model=model,
                contents=[
                    types.Part.from_bytes(data=img.read_bytes(), mime_type="image/jpeg"),
                    gemini_prompt(src),
                ],
                config=types.GenerateContentConfig(
                    # Retries after an empty answer use temperature 1: a page
                    # blocked as RECITATION at 0 often goes through then.
                    temperature=0.0 if attempt == 1 else 1.0,
                    thinking_config=types.ThinkingConfig(thinking_level=_level(src).upper()),
                ),
            )
            text = (resp.text or "").strip()
            text = re.sub(r"^```[a-z]*\n|\n```$", "", text)  # in case of fences
            usage = getattr(resp, "usage_metadata", None)
            cands = getattr(resp, "candidates", None) or []
            finish = str(getattr(cands[0], "finish_reason", None)) if cands else "NO_CANDIDATE"
            if not text:
                # Empty is never a valid transcription (blank pages say [blank]).
                # Usually RECITATION or a safety block: retry, then fail the page
                # so it is not written and a later run picks it up again.
                if attempt < 3:
                    print(f"    empty answer ({finish}), retrying", file=sys.stderr)
                    continue
                raise RuntimeError(f"empty answer from Gemini (finish_reason={finish})")
            meta = {
                "engine": "gemini",
                "model": model,
                "prompt_tokens": getattr(usage, "prompt_token_count", None),
                "output_tokens": getattr(usage, "candidates_token_count", None),
                "thinking_tokens": getattr(usage, "thoughts_token_count", None),
                "thinking_level": _level(src),
                "finish_reason": finish,
                "attempt": attempt,
            }
            return text, meta
        except Exception as exc:
            msg = str(exc)
            if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
                # A daily quota will not come back by retrying; every retry
                # only spends more of it. Stop the whole run.
                if "PerDay" in msg or "per day" in msg or attempt >= 3:
                    m = re.search(r"retry in ([\dhms.]+)", msg)
                    raise QuotaExhausted(f"Gemini quota exhausted for {model}"
                                         + (f"; resets in about {m.group(1)}" if m else "")) from None
                m = re.search(r"retry in ([\d.]+)s", msg)
                time.sleep(min(float(m.group(1)) + 1, 120) if m else delay)
            elif any(s in msg for s in ("500", "503", "UNAVAILABLE", "DEADLINE")) and attempt < 4:
                time.sleep(delay)
            else:
                raise
            delay *= 2
    raise RuntimeError(f"Gemini kept failing for {img.name}")


def _level(src: Source) -> str:
    """CLI --thinking wins, then the registry's per-source value, then the default."""
    return THINKING if THINKING_FORCED else (src.thinking or THINKING)


class QuotaExhausted(RuntimeError):
    pass


_GEMINI = None
THINKING = os.environ.get("GEMINI_THINKING", "low")  # minimal | low | medium | high
THINKING_FORCED = False
_STOP = False  # set when a quota error means no further request can succeed


def _gemini_client(key: str):
    global _GEMINI
    if _GEMINI is None:
        from google import genai

        _GEMINI = genai.Client(api_key=key)
    return _GEMINI


def ocr_tesseract(img: Path, src: Source) -> tuple[str, dict]:
    exe = shutil.which("tesseract") or _windows_tesseract()
    if not exe:
        sys.exit("Tesseract not found. Install it (see README) or use --engine gemini.")
    lang = src.tesseract_lang or {"sv": "swe", "en": "eng", "de": "deu"}.get(src.lang.split(",")[0], "eng")
    # tessedit_create_tsv instead of the "tsv" config file: config files are
    # looked up in the tessdata dir, and the user-level one has none.
    cmd = [exe, str(img), "stdout", "-l", lang, "--psm", "4", "-c", "tessedit_create_tsv=1"]
    tessdata = os.environ.get("TESSDATA_PREFIX") or str(Path(os.environ.get("LOCALAPPDATA", "~")).expanduser() / "tessdata")
    if Path(tessdata).is_dir():
        cmd += ["--tessdata-dir", tessdata]  # user-level tessdata_best models
    proc = subprocess.run(
        cmd,
        capture_output=True, text=True, encoding="utf-8",
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip())
    lines: dict[tuple, list[str]] = {}
    confs = []
    for row in proc.stdout.splitlines()[1:]:
        cols = row.split("\t")
        if len(cols) < 12 or not cols[11].strip():
            continue
        key = (int(cols[2]), int(cols[3]), int(cols[4]))  # block, par, line
        lines.setdefault(key, []).append(cols[11])
        try:
            if float(cols[10]) >= 0:
                confs.append(float(cols[10]))
        except ValueError:
            pass
    text = "\n".join(" ".join(ws) for _, ws in sorted(lines.items()))
    meta = {"engine": "tesseract", "lang": lang, "mean_conf": round(sum(confs) / len(confs), 1) if confs else None}
    return text, meta


def _windows_tesseract() -> str | None:
    p = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
    return str(p) if p.exists() else None


# --------------------------------------------------------------------------
# Quality


def quality(text: str) -> dict:
    """Cheap, language-neutral signals. Not a substitute for reading a sample."""
    t = unicodedata.normalize("NFC", text)
    tokens = re.findall(r"\S+", t)
    if not tokens or t.strip() == "[blank]":
        return {"tokens": 0, "wordlike": None, "odd_chars": None, "unreadable": 0}
    word = re.compile(r"^[(\[«»\"“„'‘]*[^\W\d_]+(?:[-'’][^\W\d_]+)*[-.,;:!?)\]»\"”'’]*$")
    lettered = [w for w in tokens if w != "[?]" and any(c.isalpha() for c in w)]
    wordlike = sum(1 for w in lettered if word.match(w)) / len(lettered) if lettered else 1.0
    allowed = set(" \n\t.,;:!?()[]«»\"“”„'‘’-–—/&§*%+=0123456789")
    odd = sum(1 for c in t if not (c.isalpha() or c in allowed)) / max(len(t), 1)
    return {
        "tokens": len(tokens),
        "wordlike": round(wordlike, 3),
        "odd_chars": round(odd, 4),
        "unreadable": t.count("[?]"),
    }


# --------------------------------------------------------------------------
# Output


def out_dir(src: Source, engine: str) -> Path:
    return CORPUS / src.id / "pages" / engine


def write_page(src: Source, engine: str, page: Page, text: str, meta: dict) -> None:
    d = out_dir(src, engine)
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{page.n:04d}.txt").write_text(text + "\n", encoding="utf-8")
    meta = {
        **meta,
        "page": page.n,
        "label": page.label,
        "image_url": page.urls[0],
        "quality": quality(text),
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    (d / f"{page.n:04d}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


def assemble(src: Source, engine: str) -> Path:
    d = out_dir(src, engine)
    parts = []
    for txt in sorted(d.glob("*.txt")):
        meta_file = txt.with_suffix(".json")
        m = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
        label = m.get("label", "")
        tag = ", tesseract fallback" if m.get("fallback") else ""
        parts.append(f"=== page {int(txt.stem)} (label {label}{tag}) ===\n{txt.read_text(encoding='utf-8').rstrip()}\n")
    out = CORPUS / src.id / f"{src.id}.{engine}.txt"
    out.write_text("\n".join(parts), encoding="utf-8")
    write_source_json(src)
    return out


def write_source_json(src: Source) -> None:
    d = CORPUS / src.id
    d.mkdir(parents=True, exist_ok=True)
    (d / "source.json").write_text(json.dumps(asdict(src), ensure_ascii=False, indent=1), encoding="utf-8")
    ensure_gitignore()


def ensure_gitignore() -> None:
    gi = CORPUS / ".gitignore"
    if not gi.exists():
        CORPUS.mkdir(parents=True, exist_ok=True)
        gi.write_text("# Downloaded page images and manifests; re-fetchable.\n.cache/\n", encoding="utf-8")


# --------------------------------------------------------------------------
# Commands


def run_ocr(src: Source, pages: list[Page], engine: str, model: str, workers: int, force: bool, dest_engine: str | None = None) -> list[dict]:
    dest = dest_engine or engine
    todo = [p for p in pages if force or not (out_dir(src, dest) / f"{p.n:04d}.txt").exists()]
    print(f"{src.id}: {len(pages)} pages selected, {len(todo)} to do ({engine}{' ' + model if engine == 'gemini' else ''}).")
    results: list[dict] = []
    if not todo:
        return results

    # Download sequentially (polite to hosts), OCR in parallel.
    with client() as http:
        imgs = {}
        for i, p in enumerate(todo, 1):
            try:
                imgs[p.n] = fetch_image(http, src, p)
            except Exception as exc:
                print(f"\n  p{p.n}: image download failed, skipped ({exc})", file=sys.stderr)
            print(f"  fetched {i}/{len(todo)}", end="\r")
        print()
    todo = [p for p in todo if p.n in imgs]

    def one(p: Page):
        if engine == "gemini":
            try:
                text, meta = ocr_gemini(imgs[p.n], src, model)
            except RuntimeError as exc:
                # Gemini refuses some pages as RECITATION (text it knows from
                # the web) on every retry. Fill the page with Tesseract so the
                # transcription has no hole, and label it in the metadata.
                if "RECITATION" not in str(exc) or isinstance(exc, QuotaExhausted):
                    raise
                text, meta = ocr_tesseract(imgs[p.n], src)
                meta["engine"] = "tesseract"
                meta["fallback"] = "gemini refused the page (RECITATION); Tesseract text"
        else:
            text, meta = ocr_tesseract(imgs[p.n], src)
        write_page(src, dest, p, text, meta)
        return p.n, meta, quality(text)

    with cf.ThreadPoolExecutor(max_workers=max(1, workers if engine == "gemini" else 1)) as pool:
        futs = {pool.submit(one, p): p for p in todo}
        done = 0
        for fut in cf.as_completed(futs):
            p = futs[fut]
            done += 1
            try:
                n, meta, q = fut.result()
                results.append({"page": n, **meta, **q})
                print(f"  [{done}/{len(todo)}] p{n}: {q['tokens']} tokens, wordlike {q['wordlike']}")
            except QuotaExhausted as exc:
                global _STOP
                if not _STOP:
                    _STOP = True
                    print(f"  STOPPED: {exc}. Finished pages are saved; re-run later to continue.", file=sys.stderr)
                    for f in futs:
                        f.cancel()
            except Exception as exc:
                print(f"  [{done}/{len(todo)}] p{p.n}: FAILED {exc}", file=sys.stderr)
    return results


def cmd_list(args) -> None:
    for src in load_registry().values():
        print(f"{src.id:28} {src.kind:16} {src.lang:6} {src.script:8} pages={src.pages or 'all':10} {src.sheet_row:6} {src.title[:60]}")


def cmd_pages(args) -> None:
    src = get_source(args.source)
    pages = selected_pages(src, args.pages, args.max_width)
    total = len(list_pages(src, args.max_width))
    print(f"{src.id}: {total} pages at the host; {len(pages)} selected.")
    for p in pages[: args.show]:
        print(f"  {p.n:4} label={p.label:8} {p.urls[0]}")
    if len(pages) > args.show:
        print(f"  … {len(pages) - args.show} more")


def cmd_fetch(args) -> None:
    src = get_source(args.source)
    pages = selected_pages(src, args.pages, args.max_width)
    with client() as http:
        for i, p in enumerate(pages, 1):
            fetch_image(http, src, p)
            print(f"  {i}/{len(pages)} {image_path(src, p)}", end="\r")
    print(f"\nCached {len(pages)} images under {CACHE / src.id / 'img'}")


def cmd_ocr(args) -> None:
    src = get_source(args.source)
    pages = selected_pages(src, args.pages, args.max_width)
    results = run_ocr(src, pages, args.engine, args.model, args.workers, args.force)
    out = assemble(src, args.engine)
    _summarise(results)
    print(f"Wrote {out}")


def cmd_sample(args) -> None:
    """OCR a few pages spread through the selection, for eyeballing quality."""
    src = get_source(args.source)
    pages = selected_pages(src, args.pages, args.max_width)
    if not pages:
        sys.exit("No pages selected.")
    k = min(args.n, len(pages))
    picks = [pages[round(i * (len(pages) - 1) / max(k - 1, 1))] for i in range(k)] if k > 1 else [pages[len(pages) // 2]]
    for engine in args.engines.split(","):
        engine = engine.strip()
        res = run_ocr(src, picks, engine, args.model, args.workers, True, dest_engine=f"sample-{engine}")
        _summarise(res)
    print(f"Sample pages are in {CORPUS / src.id / 'pages'}/sample-*/ and the images in {CACHE / src.id / 'img'}.")
    print("Open an image next to its .txt and judge by eye; the numbers only flag obvious failures.")


def cmd_quality(args) -> None:
    src = get_source(args.source)
    d = out_dir(src, args.engine)
    rows = []
    for meta_file in sorted(d.glob("*.json")):
        m = json.loads(meta_file.read_text(encoding="utf-8"))
        q = m.get("quality", {})
        rows.append((m["page"], q.get("tokens"), q.get("wordlike"), q.get("odd_chars"), q.get("unreadable")))
    if not rows:
        sys.exit(f"No pages in {d}")
    flagged = [r for r in rows if r[2] is not None and (r[2] < args.min_wordlike or (r[3] or 0) > 0.02)]
    wl = [r[2] for r in rows if r[2] is not None]
    print(f"{src.id} ({args.engine}): {len(rows)} pages, mean wordlike {sum(wl) / len(wl):.3f}, "
          f"blank {sum(1 for r in rows if r[1] == 0)}, flagged {len(flagged)}, unreadable marks {sum(r[4] or 0 for r in rows)}")
    for r in flagged[:40]:
        print(f"  p{r[0]}: tokens {r[1]}, wordlike {r[2]}, odd {r[3]}, [?] {r[4]}")


# USD per million tokens, gemini-3.8-flash standard tier, introductory rate to
# 2026-12-31 (doubles from 2027-01-01). https://ai.google.dev/gemini-api/docs/pricing
PRICE_IN = float(os.environ.get("GEMINI_PRICE_IN", "0.75"))
PRICE_OUT = float(os.environ.get("GEMINI_PRICE_OUT", "3.75"))


def cmd_spend(args) -> None:
    """Estimate Gemini spend from the token counts logged next to every page."""
    tot_in = tot_out = pages = 0
    rows = []
    for meta_file in sorted(CORPUS.glob("*/pages/*/*.json")):
        m = json.loads(meta_file.read_text(encoding="utf-8"))
        if m.get("engine") != "gemini":
            continue
        i = m.get("prompt_tokens") or 0
        o = (m.get("output_tokens") or 0) + (m.get("thinking_tokens") or 0)
        tot_in += i; tot_out += o; pages += 1
        rows.append((meta_file.parts[-4], i, o))
    by: dict[str, list[int]] = {}
    for sid, i, o in rows:
        b = by.setdefault(sid, [0, 0, 0]); b[0] += 1; b[1] += i; b[2] += o
    for sid, (n, i, o) in sorted(by.items()):
        print(f"  {sid:28} {n:5} pages  ${(i * PRICE_IN + o * PRICE_OUT) / 1e6:6.2f}")
    cost = (tot_in * PRICE_IN + tot_out * PRICE_OUT) / 1e6
    print(f"Total: {pages} Gemini pages, {tot_in:,} tokens in, {tot_out:,} out -> about ${cost:.2f} "
          f"(at ${PRICE_IN}/M in, ${PRICE_OUT}/M out; excludes failed requests)")


def cmd_models(args) -> None:
    from google import genai

    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        sys.exit("Set GEMINI_API_KEY first.")
    gclient = genai.Client(api_key=key)  # keep a reference: the pager fetches lazily
    for m in gclient.models.list():
        actions = getattr(m, "supported_actions", None) or []
        if not actions or "generateContent" in actions:
            print(m.name)


def _summarise(results: list[dict]) -> None:
    if not results:
        return
    wl = [r["wordlike"] for r in results if r.get("wordlike") is not None]
    pt = sum(r.get("prompt_tokens") or 0 for r in results)
    ot = sum((r.get("output_tokens") or 0) + (r.get("thinking_tokens") or 0) for r in results)
    line = f"  {len(results)} pages done; mean wordlike {sum(wl) / len(wl):.3f}" if wl else f"  {len(results)} pages done"
    if pt or ot:
        line += f"; Gemini tokens in {pt:,}, out {ot:,} (incl. thinking)"
    print(line)


def main(argv: list[str] | None = None) -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap =argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, engine=True):
        p.add_argument("source", help="source id from sources.toml")
        p.add_argument("--pages", help="page selection, e.g. 1-20,25 (default: the registry's 'pages')")
        p.add_argument("--max-width", type=int, default=DEFAULT_MAX_WIDTH, help="image width to request (0 = full size)")
        if engine:
            p.add_argument("--model", default=DEFAULT_MODEL, help=f"Gemini model (default {DEFAULT_MODEL}; env GEMINI_MODEL)")
            p.add_argument("--workers", type=int, default=4, help="parallel Gemini requests")
            p.add_argument("--thinking", default=None, choices=["minimal", "low", "medium", "high"],
                           help="Gemini thinking level (default low; env GEMINI_THINKING); billed as output")

    sub.add_parser("list", help="list the source registry").set_defaults(fn=cmd_list)

    p = sub.add_parser("pages", help="show the pages and image URLs for a source")
    common(p, engine=False)
    p.add_argument("--show", type=int, default=10)
    p.set_defaults(fn=cmd_pages)

    p = sub.add_parser("fetch", help="download page images into the cache")
    common(p, engine=False)
    p.set_defaults(fn=cmd_fetch)

    p = sub.add_parser("ocr", help="OCR the selected pages and assemble the text")
    common(p)
    p.add_argument("--engine", choices=["gemini", "tesseract"], default="gemini")
    p.add_argument("--force", action="store_true", help="redo pages that already have text")
    p.set_defaults(fn=cmd_ocr)

    p = sub.add_parser("sample", help="OCR a few spread-out pages to judge quality")
    common(p)
    p.add_argument("--n", type=int, default=3)
    p.add_argument("--engines", default="gemini", help="comma list: gemini,tesseract")
    p.set_defaults(fn=cmd_sample)

    p = sub.add_parser("quality", help="report quality signals for OCR'd pages")
    p.add_argument("source")
    p.add_argument("--engine", default="gemini")
    p.add_argument("--min-wordlike", type=float, default=0.85)
    p.set_defaults(fn=cmd_quality)

    sub.add_parser("models", help="list Gemini models available to your key").set_defaults(fn=cmd_models)
    sub.add_parser("spend", help="estimate Gemini spend from logged token counts").set_defaults(fn=cmd_spend)

    args = ap.parse_args(argv)
    global THINKING, THINKING_FORCED
    if getattr(args, "thinking", None):
        THINKING, THINKING_FORCED = args.thinking, True
    args.fn(args)


if __name__ == "__main__":
    main()
