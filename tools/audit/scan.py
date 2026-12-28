"""Launch audit of a built site and the graph behind it (story 8.2).

    uv run python tools/audit/scan.py SITE_DIR

SITE_DIR is the output of ``vaderlore-site``. Prints one section per requirement, with
every finding named, and exits 1 when there is a finding. Items that wait for a person
(the consent record) are printed as WAITING and counted separately.

The rule for "missing source or licence" (owner, 2026-12-27): any place that presents a
saying's or event's text shows its source and licence; a list line that links to a page
showing them passes.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from rdflib import RDF, URIRef
from rdflib.namespace import DCTERMS

from vaderlore.graph import GRAPH_DIR, REPO_ROOT, load
from vaderlore.schedule import fallback_sayings
from vaderlore.site import Config, Site, e, licence_label

DCAT = "http://www.w3.org/ns/dcat#"
LIMIT = 20  # findings printed per section; the count is always the full one
LONG_QUOTE = 60  # words
RESTRICTED = ("rightsstatements.org/vocab/CNE", "rightsstatements.org/vocab/InC", "licenses/by-nc-nd")
CONSENT = (REPO_ROOT / "_bmad-output/initiative-vaderlore-och-historia/tickets/"
           "epic-operations-privacy-compliance/consent-record.md")
NAME = "ker" + "stin"  # not spelled out, so this script is no hit for its own check
# Files where the name belongs to someone else (ballad characters, date pages, sayings).
OTHER_PEOPLE = ("corpus/", "/content-volume/imports/")


def cites_are_licensed(part: str) -> bool:
    blocks = part.split("<cite>")[1:]
    return bool(blocks) and all("<dt>Licens</dt><dd><a " in b for b in blocks)


def section(page: str, heading: str) -> str:
    m = re.search(rf"<section>\n<h2>{heading}</h2>\n(.*?)</section>", page, re.S)
    return m[1] if m else ""


def check_saying(page: str) -> list[str]:
    out = []
    if not cites_are_licensed(section(page, "Källa")):
        out.append("no source with licence for the wording")
    if "<dt>Licens för texten</dt>" not in page:
        out.append("no licence for the wording")
    # every quoted attestation and every external verdict is followed by its source
    for quote in page.split("<blockquote>")[1:]:
        if "<cite>" not in quote:
            out.append("a quoted attestation without its source")
    verdicts = section(page, "Bedömningar")
    # Verdicts reached through a motif list their sources once, under the block (story 4.6).
    if via := re.search(r'<div class="via-motif">\n(.*?)</div>\n', verdicts, re.S):
        verdicts = verdicts.replace(via[0], "")
        lines, _, listed = via[1].partition("Källor till bedömningarna:")
        for line in lines.split("</strong> – källa: ")[1:]:
            links = re.findall(r'href="([^"]+)" rel="noreferrer"', line.partition("</li>")[0])
            if not cites_are_licensed(listed) or any(f'href="{url}"' not in listed for url in links):
                out.append("a verdict via the motif without its source and licence")
    for verdict in verdicts.split("</strong> – källa: ")[1:]:
        if not cites_are_licensed(verdict):
            out.append("an external verdict without its source and licence")
    return out


def check_start(page: str) -> list[str]:
    out = []
    for attrs, article in re.findall(r'<article class="daily" ([^>]*)>(.*?)</article>', page, re.S):
        name = attrs.split()[0]
        saying, _, history = article.partition('<div class="history">')
        reveal = saying.partition('<details class="reveal">')[2]
        if not cites_are_licensed(reveal) or "<dt>Licens för texten</dt>" not in reveal:
            out.append(f"{name}: the saying has no source and licence in its reveal")
        answer = reveal.partition('<p class="meta">Källa till ordspråket:</p>')[0]
        for verdict in answer.split("</strong> – källa: ")[1:]:
            if not cites_are_licensed(verdict):
                out.append(f"{name}: an external verdict in the reveal without its source")
        if history and not cites_are_licensed(history):
            out.append(f"{name}: the history item has no source and licence")
    return out


def check_tags(rel: str, page: str) -> list[str]:
    """Nothing loaded from elsewhere, no image but the logo, no inline script (NFR-PRIV-01, INV-3)."""
    out = []
    if "Content-Security-Policy" not in page:
        out.append("no Content-Security-Policy")
    for tag in re.findall(r"<(?:script|link|img|iframe|video|audio|embed|object|source|form)\b[^>]*>", page):
        if tag.startswith("<link") and 'rel="canonical"' in tag:
            continue
        if tag == '<link rel="stylesheet" href="/site.css">':
            continue
        if tag == '<script src="/today.js" defer>' and rel == "index.html":
            continue
        if tag == '<script src="/filter.js" defer>' and rel == "alla/index.html":
            continue
        # The site's own logo, in the header and on "Om sajten" (story 7.7).
        if re.fullmatch(r'<img (?:class="(?:footer-)?logo" )?src="/logo\.png" alt="[^"]*" width="\d+" height="\d+"(?: loading="lazy")?>', tag):
            continue
        out.append(f"loads or embeds: {tag}")
    return out


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    site_dir = Path(argv[0])
    site = Site(load(GRAPH_DIR, None), Config("https://vader.vejdemo.se/", "x@example.org"))
    g, v = site.g, site.v
    findings: dict[str, list[str]] = {k: [] for k in (
        "NFR-LIC-01 source and licence on every page", "NFR-LIC-01 licence shown as a bare address",
        "FR-WEB-08 Källor lists every source and dataset", "NFR-LIC-03 SMHI credit",
        "NFR-LIC-04 attestations", "NFR-PRIV-01 nothing loaded from elsewhere", "FR-EXP-02 no page names her")}

    pages = sorted(site_dir.rglob("*.html"))
    for path in pages:
        rel = path.relative_to(site_dir).as_posix()
        page = path.read_text(encoding="utf-8")
        problems = []
        if rel.startswith("saying/"):
            problems = check_saying(page)
        elif rel.startswith("event/") and not cites_are_licensed(section(page, "Källor")):
            problems = ["no source with licence"]
        elif rel == "index.html":
            problems = check_start(page)
        findings["NFR-LIC-01 source and licence on every page"] += [f"{rel}: {p}" for p in problems]
        if re.search(r'rel="noreferrer">https?://(?:creativecommons|rightsstatements|opendatacommons)', page):
            findings["NFR-LIC-01 licence shown as a bare address"].append(rel)
        findings["NFR-PRIV-01 nothing loaded from elsewhere"] += [f"{rel}: {p}" for p in check_tags(rel, page)]
        if re.search(rf"\b{NAME}s?\b", page, re.I) and not CONSENT.is_file():
            if not rel.startswith("saying/"):  # a saying may hold the name of someone else
                findings["FR-EXP-02 no page names her"].append(rel)

    about = (site_dir / "kallor" / "index.html").read_text(encoding="utf-8")
    listed = section(about, "Verk och webbsidor")
    for source in site.sources:
        if site.source_html(source, uses=True) not in about and site.source_html(source) not in listed:
            findings["FR-WEB-08 Källor lists every source and dataset"].append(str(source))
    datasets = sorted(set(g.subjects(RDF.type, URIRef(DCAT + "Dataset"))), key=str)
    shown = section(about, "Datasamlingar")
    for data in datasets:
        title = next((t for t in g.objects(data, DCTERMS.title) if t.language == "sv"), None)
        block = shown.split(e(title), 1)[1].split("</li>", 1)[0] if title and e(title) in shown else ""
        licences = list(g.objects(data, DCTERMS.license))
        if not block or not licences or not all(e(licence_label(x)) in block for x in licences):
            findings["FR-WEB-08 Källor lists every source and dataset"].append(str(data))
        credit = " ".join(str(c) for c in g.objects(data, v.creditText))
        if "SMHI" in credit:
            notes = [n for n in g.objects(data, v.processingNote) if n.language == "sv"]
            if e(credit) not in block or not notes or not all(e(n) in block for n in notes):
                findings["NFR-LIC-03 SMHI credit"].append(f"{data}: credit or processing statement not shown")
    supported = sorted(str(r) for r in set(g.objects(None, v.supportedBy)))
    findings["NFR-LIC-03 SMHI credit"] += [f"{r}: a data result is used on a page; check its credit" for r in supported]

    attestations = sorted(set(g.subjects(v.hasSource, None)), key=str)
    long_quotes, no_own_licence = [], 0
    for att in attestations:
        missing = []
        source = g.value(att, v.hasSource)
        licences = [str(x) for x in g.objects(source, DCTERMS.license)]
        if not licences:
            missing.append("source without licence")
        if g.value(source, DCTERMS.source) is None:
            missing.append("source without the copy consulted")
        if g.value(att, v.locator) is None:
            missing.append("no locator")
        if missing:
            findings["NFR-LIC-04 attestations"].append(f"{att}: {', '.join(missing)}")
        no_own_licence += g.value(att, DCTERMS.license) is None
        words = sum(len(str(t).split()) for t in g.objects(att, v.originalText))
        if words > LONG_QUOTE and any(r in x for x in licences for r in RESTRICTED):
            long_quotes.append(f"{att} ({words} words)")

    total = 0
    print(f"Pages scanned: {len(pages)}. Sources: {len(site.sources)}. Datasets: {len(datasets)}. "
          f"Attestations: {len(attestations)} ({no_own_licence} without a licence of their own, shown with their source's).")
    for name, items in findings.items():
        total += len(items)
        print(f"\n{name}: {len(items)} finding(s)")
        for item in items[:LIMIT]:
            print(f"  {item}")
    print(f"\nQuotes over {LONG_QUOTE} words from a source with no open licence: {len(long_quotes)}")
    for item in long_quotes:
        print(f"  {item}")

    scheduled = [s for _, s, _ in site.scheduled_days()]
    marked = [s for s in scheduled + fallback_sayings(g, site.base, site.graph_dir) if s in site.stories_of]
    print(f"\n4.5 mark on a scheduled or fallback saying: {len(marked)} {[str(s) for s in marked]}")

    tracked = subprocess.run(["git", "ls-files", "-z"], cwd=REPO_ROOT, capture_output=True, check=True)
    named = []
    for rel in tracked.stdout.decode("utf-8").split("\0"):
        if not rel or rel.startswith((".claude/", "_bmad/")) or any(x in rel for x in OTHER_PEOPLE):
            continue
        path = REPO_ROOT / rel
        if path.is_file() and re.search(rf"\b{NAME}s?\b", path.read_text(encoding="utf-8", errors="ignore"), re.I):
            named.append(rel)
    if CONSENT.is_file():
        print(f"\nNFR-PRIV-02: consent record present; {len(named)} tracked file(s) name her.")
    else:
        print(f"\nWAITING NFR-PRIV-02: no consent record; {len(named)} tracked file(s) name her:")
        for rel in named:
            print(f"  {rel}")
    print(f"\n{total} finding(s)")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
