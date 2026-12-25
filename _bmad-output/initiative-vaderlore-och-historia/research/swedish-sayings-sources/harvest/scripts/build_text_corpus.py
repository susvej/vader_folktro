"""Write host-text sources into corpus/<id>/ in reocr.py's layout (engine name "text").

usage: python build_text_corpus.py <download dir> <corpus dir>
"""
import json, re, sys, html
from pathlib import Path
import xml.etree.ElementTree as ET

dl, corpus = Path(sys.argv[1]), Path(sys.argv[2])

SOURCES = [
    dict(id="wigstrom-1880", title="Wigström, Folkdiktning, visor, sägner, sagor, gåtor, ordspråk … samlad och upptecknad i Skåne (1880)",
         kind="runeberg", ref="wefolkdikt", lang="sv", script="antiqua", src=("runeberg", "z1"),
         notes="Project Runeberg proofread text (txtzip, per-page files). Weather block on pages 0135–0136.",
         sheet_row="swedish-sayings-sources rank 3 [15]"),
    dict(id="ordspraksboken-1865", title="Den svenska ordspråksboken, innehållande 3160 ordspråk (1865)",
         kind="runeberg", ref="dsordspr", lang="sv", script="antiqua", src=("runeberg", "z2"),
         notes="Project Runeberg proofread text (txtzip, per-page files). About 12 weather lore, about 30 weather-related entries.",
         sheet_row="swedish-sayings-sources rank 4 [16]"),
    dict(id="strom-1926", title="Ström, Svenskarna i sina ordspråk jämte sju tusen svenska ordspråk (1926)",
         kind="litteraturbanken", ref="StrömF/SvenskarnaSinaOrdspråk", lang="sv", script="antiqua", src=("pdf", "lb1192030.txt"),
         notes="Litteraturbanken PDF text layer (lb1192030), OCR not proofread. Page N here = PDF page N = image position N; printed page = N - 7. Weather chapters printed pp. 302–306, 315–319, 336.",
         sheet_row="swedish-sayings-sources rank 5 [21]"),
    dict(id="rhodin-1807", title="Rhodin, Samling af swenska ordspråk (1807)",
         kind="gutenberg", ref="56567", lang="sv", script="antiqua", src=("whole", "rhodin.txt"),
         notes="Project Gutenberg #56567, proofread e-text (2018). Gutenberg licence header and footer kept. No page markers.",
         sheet_row="swedish-sayings-sources rank 6 [17]"),
    dict(id="wigstrom-1881", title="Wigström, Folkdiktning, andra samlingen (1881)",
         kind="ia", ref="folkdiktningvis00wigsgoog", lang="sv", script="antiqua", src=("djvu", "wig1881.xml"),
         notes="Internet Archive raw OCR (djvu XML, Google scan), not proofread. Page N = IA image position N.",
         sheet_row="swedish-sayings-sources rank 7 [18]"),
    dict(id="henriksson-1889", title="Henriksson, Plägseder och skrock bland Dalslands allmoge fordomdags (1889)",
         kind="litteraturbanken", ref="HenrikssonJ/PlägsederOchSkrock", lang="sv", script="antiqua", src=("pdf", "lb1623277.txt"),
         notes="Litteraturbanken PDF text layer (lb1623277), OCR not proofread. Page N = PDF page / image position N.",
         sheet_row="swedish-sayings-sources rank 8 [25]"),
    dict(id="hylten-cavallius-1921", title="Hyltén-Cavallius, Wärend och wirdarne, del 1 (1921 ed.; first ed. 1863–68)",
         kind="ia", ref="wrendochwirdar01hylt", lang="sv", script="antiqua", src=("djvu", "hylten.xml"),
         notes="Internet Archive raw OCR (djvu XML), not proofread. Page N = IA image position N. Weather beliefs are told as prose.",
         sheet_row="swedish-sayings-sources rank 9 [19]"),
    dict(id="tellander-1891", title="Tellander, Allmogelif i Vestergötland. Folklifsskildringar, sagor och sägner (1891)",
         kind="litteraturbanken", ref="TellanderKO/Allmogelif", lang="sv", script="antiqua", src=("pdf", "lb1620805.txt"),
         notes="Litteraturbanken PDF text layer (lb1620805), OCR not proofread. Weather-dense images 45–88. Not yet counted.",
         sheet_row="swedish-sayings-sources, not yet measured [26]"),
]


def pages_of(kind, arg):
    p = dl / arg
    if kind == "runeberg":
        out = []
        for f in sorted((p / "Pages").glob("*.txt")):
            t = f.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
            t = html.unescape(re.sub(r"<[^>]+>", "", t))
            out.append((int(f.stem), t.strip()))
        return out
    if kind == "pdf":
        parts = p.read_text(encoding="utf-8", errors="replace").split("\f")
        return [(i + 1, t.strip()) for i, t in enumerate(parts) if i < len(parts) - 1 or t.strip()]
    if kind == "djvu":
        out = []
        for i, obj in enumerate(ET.parse(p).getroot().iter("OBJECT"), 1):
            lines = []
            for line in obj.iter("LINE"):
                lines.append(" ".join((w.text or "") for w in line.iter("WORD")))
            out.append((i, "\n".join(lines).strip()))
        return out
    if kind == "whole":
        return [(1, p.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").strip())]
    raise ValueError(kind)


for s in SOURCES:
    kind, arg = s.pop("src")
    d = corpus / s["id"]
    (d / "pages" / "text").mkdir(parents=True, exist_ok=True)
    pages = pages_of(kind, arg)
    joined = []
    for n, t in pages:
        (d / "pages" / "text" / f"{n:04d}.txt").write_text(t + "\n", encoding="utf-8")
        joined.append(f"=== page {n} ===\n{t}\n")
    (d / f"{s['id']}.text.txt").write_text("\n".join(joined), encoding="utf-8")
    meta = dict(s, pages="", tesseract_lang="", thinking="", engine="text",
                engine_note="Text taken from the host's own text layer, not re-OCR'd. Added 2026-12-24 from the swedish-sayings-sources sweep.")
    (d / "source.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    words = sum(len(t.split()) for _, t in pages)
    print(f"{s['id']}: {len(pages)} pages, {words} words")
