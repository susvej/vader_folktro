"""Candidates for "spread everywhere, yet not true" (story 4.5): ``uv run tools/widespread/candidates.py``.

Lists each ordinary motif whose sayings come in at least three languages and that holds a saying
with one of our verdicts, then prints the members of those where the verdict is Stämmer inte, for
Claude to read one by one. It only reads the graph.
"""

from __future__ import annotations

import sys

from rdflib import RDF, RDFS, URIRef
from rdflib.namespace import PROV, SKOS

from vaderlore.graph import GRAPH_DIR, is_parent_motif, load, verdicts_of, vocab


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    loaded = load(GRAPH_DIR)
    g, base, v = loaded.data, loaded.base, vocab(loaded.base)
    ours_agent = URIRef(base + "agent/vaderlore")
    members: dict = {}
    for saying, motif in g.subject_objects(v.hasMotif):
        if not is_parent_motif(motif):
            members.setdefault(motif, set()).add(saying)

    def langs(saying):
        return {t.language.split("-")[0] for t in g.objects(saying, v.hasText) if t.language}

    def name(node):
        return str(node).rsplit("/", 1)[-1]

    untrue = []
    for motif, sayings in sorted(members.items(), key=lambda i: str(i[0])):
        spread = set().union(*(langs(s) for s in sayings))
        ours = [(s, g.value(vd, v.hasVerdictValue)) for s in sorted(sayings, key=str)
                for vd in verdicts_of(g, s, base) if (vd, PROV.wasAttributedTo, ours_agent) in g]
        if len(spread) >= 3 and ours:
            print(f"{name(motif)}: {len(spread)} languages, {len(sayings)} sayings; "
                  + ", ".join(f"{name(s)}={name(val)}" for s, val in ours))
            if any(name(val) == "stammer-inte" for _, val in ours):
                untrue.append(motif)
    for motif in untrue:
        label = g.value(motif, SKOS.prefLabel, default=g.value(motif, RDFS.label))
        print(f"\n== {name(motif)}: {label}")
        for s in sorted(members[motif], key=str):
            text = next(iter(sorted(g.objects(s, v.hasText), key=str)), "")
            sv = next((str(t) for t in g.objects(s, v.swedishText) if t.language == "sv"), "")
            claim = next((str(t) for t in g.objects(s, v.testableClaim)), "")
            print(f"- {name(s)} [{','.join(sorted(langs(s)))}] {text}"
                  + (f" | sv: {sv}" if sv else "") + (f" | TESTBART: {claim}" if claim else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
