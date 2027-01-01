"""Pack the built site into text files to upload as NotebookLM sources.

Reads site/ (build it first) and writes drafts/notebooklm/*.txt. Every entry
carries its page address, so answers can point to the page. Images, menus,
footers and the long lists of related sayings are left out.
"""

import html
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = ROOT / "drafts" / "notebooklm"
BASE = "https://vader.vejdemo.se"
MAX_WORDS = 200_000  # NotebookLM allows 500,000 a source
MAX_FILES = 50  # sources per notebook on the free plan

# Sections of a saying page that only repeat other pages or project internals.
# The bibliography under a verdict repeats in full on many pages.
SKIP_AFTER = "Källor till bedömningarna"
SKIP_SECTIONS = {"Samma ämne", "Hur det kan testas", SKIP_AFTER}
SKIP_FIELDS = {"Licens för texten", "Licens", "Granskning", "Läst", "Observerbart"}
BLOCK = {"p", "li", "h1", "h2", "h3", "dt", "tr", "div", "blockquote"}


class MainText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.on, self.skip = [], False, 0

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.on = True
        if tag in ("script", "style", "svg", "button", "form", "figure"):
            self.skip += 1
        if tag in BLOCK:
            self.parts.append("\n")
        if tag == "h2":
            self.parts.append("## ")
        if tag == "dd":
            self.parts.append("\n: ")
        if tag in ("td", "th"):
            self.parts.append(" | ")

    def handle_endtag(self, tag):
        if tag == "main":
            self.on = False
        if tag in ("script", "style", "svg", "button", "form", "figure"):
            self.skip -= 1

    def handle_data(self, data):
        if self.on and not self.skip:
            self.parts.append(re.sub(r"\s+", " ", data))


def page_text(path):
    parser = MainText()
    parser.feed(path.read_text(encoding="utf-8"))
    lines, section, field = [], None, None
    for line in "".join(parser.parts).split("\n"):
        line = line.strip()
        if not line:
            continue
        if line.startswith("## "):
            section, field = line[3:], None
        if line.startswith(SKIP_AFTER):
            section = SKIP_AFTER
        if section in SKIP_SECTIONS:
            continue
        if line.startswith(": "):
            if field not in SKIP_FIELDS and lines:
                lines[-1] += line
            field = None
            continue
        if field in SKIP_FIELDS:
            field = None
        if line.startswith(("Skrivet av", "Kind")):
            continue
        field = line
        if line not in SKIP_FIELDS:
            lines.append(line)
    return lines


def entry(path, cut_variants):
    lines = page_text(path)
    if cut_variants and "## Varianter" in lines:
        start = lines.index("## Varianter")
        motifs = [l for l in lines[start:] if l.startswith("Motiv:")]
        lines = lines[:start] + motifs
    url = f"{BASE}/{path.parent.relative_to(SITE).as_posix()}"
    url = BASE + "/" if url.endswith("/.") else url
    return f"=== Sida: {url}\n" + "\n".join(lines) + "\n\n"


def write(prefix, entries):
    chunks, size = [[]], 0
    for text in entries:
        words = len(text.split())
        if size + words > MAX_WORDS and chunks[-1]:
            chunks.append([])
            size = 0
        chunks[-1].append(text)
        size += words
    for number, chunk in enumerate(chunks, 1):
        name = f"{prefix}-{number:02}.txt"
        (OUT / name).write_text("".join(chunk), encoding="utf-8")
        print(f"{name}: {len(chunk)} sidor, {sum(len(t.split()) for t in chunk)} ord")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.txt"):
        old.unlink()
    about = sorted(SITE.glob("om-sajten/index.html")) + sorted(SITE.glob("test/**/index.html"))
    events = sorted(SITE.glob("event/**/index.html"))
    sayings = sorted(SITE.glob("saying/*/index.html"))
    write("om-sajten", [entry(p, False) for p in about])
    write("handelser", [entry(p, False) for p in events])
    write("ordsprak", [entry(p, True) for p in sayings])
    count = len(list(OUT.glob("*.txt")))
    assert count <= MAX_FILES, f"{count} files, NotebookLM takes {MAX_FILES}"
    print(f"{count} filer, {len(sayings)} ordspråk, {len(events)} händelsesidor")


if __name__ == "__main__":
    main()
