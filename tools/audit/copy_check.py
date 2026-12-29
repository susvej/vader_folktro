"""Copy check (NFR-LIC-02, INV-3, story 8.2): does our own prose repeat a source's wording?

    uv run --with pdfminer.six --with truststore python tools/audit/copy_check.py CACHE_DIR

Fetches every web source behind a verdict, an event or a climate link (and SMHI's *Kuriosa
om väder*), and reports every run of 8 or more words that our own prose shares with any of
them. Quoted attestations are not our prose and are left out. Sources that cannot be fetched
or read are listed as NOT CHECKED. CACHE_DIR keeps the downloads; it must be outside the
repository. A translation or a close rewording is not found by this check.
"""

from __future__ import annotations

import hashlib
import html
import io
import logging
import re
import sys
import urllib.request
from pathlib import Path

from rdflib import RDFS, Literal
from rdflib.namespace import DCTERMS

from vaderlore.graph import GRAPH_DIR, load
from vaderlore.site import PRECEDENT_SOURCE, Config, Site

RUN = 8  # words
OUR_PROSE = ("hasTruthComment", "uncertainty", "hasCondition", "anecdote", "hasSayingComment",
             "literalClaim", "testableClaim", "tierReason", "hasDescription", "explanationText")


def words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def fetch(url: str, cache: Path) -> str:
    """The text of a page or PDF. Raises when it cannot be read."""
    path = cache / hashlib.sha256(url.encode()).hexdigest()
    if path.is_file():
        data = path.read_bytes()
    else:
        request = urllib.request.Request(url, headers={"User-Agent": "vaderlore-audit/1.0"})
        with urllib.request.urlopen(request, timeout=60) as response:
            data = response.read(40_000_000)
        path.write_bytes(data)
    if data.startswith(b"%PDF"):
        from pdfminer.high_level import extract_text
        return extract_text(io.BytesIO(data))
    text = data.decode("utf-8", errors="replace")
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
    return html.unescape(re.sub(r"<[^>]+>", " ", text))


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import truststore
    truststore.inject_into_ssl()  # verify against the operating system's certificates
    logging.getLogger("pdfminer").setLevel(logging.ERROR)
    cache = Path(argv[0]).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    site = Site(load(GRAPH_DIR, None), Config("https://vader.vejdemo.se/", "x@example.org"))
    g, v = site.g, site.v

    ours: dict[tuple[str, str], list[str]] = {}
    def add(node, predicate) -> None:
        for lit in g.objects(node, predicate):
            if isinstance(lit, Literal):
                ours.setdefault((str(node), str(lit)), words(str(lit)))
    for name in OUR_PROSE:
        for node in g.subjects(v[name], None):
            add(node, v[name])
    for event in site.events:
        add(event, v.hasText)
    for period in g.objects(None, v.climatePeriod):
        add(period, RDFS.comment)

    used = set()
    for predicate in (v.verdictSource, v.citedSource):
        used |= set(g.objects(None, predicate))
    for event in site.events:
        used |= set(g.objects(event, DCTERMS.source))
    used |= {s for s in site.sources if str(s).endswith(PRECEDENT_SOURCE) or "smhi" in str(s)}

    runs: dict[tuple, set[str]] = {}
    checked, unchecked = [], []
    for source in sorted(used, key=str):
        urls = sorted(str(u) for u in g.objects(source, DCTERMS.source))
        if not urls:
            unchecked.append((str(source), "no web copy in the graph"))
        for url in urls:
            try:
                found = words(fetch(url, cache))
                if len(found) < 100:
                    raise ValueError(f"only {len(found)} words of text")
            except Exception as exc:
                unchecked.append((url, f"{type(exc).__name__}: {exc}"))
                continue
            checked.append(url)
            for i in range(len(found) - RUN + 1):
                runs.setdefault(tuple(found[i:i + RUN]), set()).add(url)

    hits = []
    for (node, text), w in sorted(ours.items()):
        shared = [i for i in range(len(w) - RUN + 1) if tuple(w[i:i + RUN]) in runs]
        spans: list[list[int]] = []
        for i in shared:
            if spans and i <= spans[-1][1]:
                spans[-1][1] = i + RUN
            else:
                spans.append([i, i + RUN])
        for start, end in spans:
            urls = sorted(set().union(*(runs[tuple(w[i:i + RUN])] for i in shared if start <= i < end)))
            hits.append((node, " ".join(w[start:end]), urls))

    print(f"Our texts: {len(ours)}. Source copies read: {len(checked)}. Not checked: {len(unchecked)}.")
    print(f"\nHITS: {len(hits)}")
    for node, phrase, urls in hits:
        print(f"- {node}\n    \"{phrase}\"\n    in {' , '.join(urls[:3])}")
    print(f"\nNOT CHECKED: {len(unchecked)}")
    for url, reason in unchecked:
        print(f"- {url} ({reason})")
    return 1 if hits or unchecked else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
