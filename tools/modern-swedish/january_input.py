"""Story 3.10: what the graph knows about the sayings of the January 2027 schedule."""
from rdflib import URIRef

from vaderlore.graph import load, vocab

from pilot import OUT, ROOT, sayings, write

loaded = load(ROOT / "graph")
g, v = loaded.data, vocab(loaded.base)
all_ = sayings()
rows = []
for slot, on in sorted(g.subject_objects(v.scheduledOn), key=lambda x: str(x[1])):
    node = g.value(slot, v.scheduledSaying)
    if node is None or not str(on).startswith("2027-01"):
        continue
    s = all_[str(node).rsplit("/", 1)[-1]]
    rows.append({k: x for k, x in s.items() if k not in ("kinds", "test", "native")} | {
        "on": str(on),
        "wording": " / ".join(sorted(str(t) for t in g.objects(node, v.hasText))),
        "comment": " ".join(str(c) for c in g.objects(node, v.hasSayingComment))})
write(OUT / "january-input.jsonl", rows)
for n, r in enumerate(rows):
    print(n, r["on"][8:], r["lang"], "|", r["text"])
    if r["lang"] != "sv":
        print("    orig:", r["wording"])
    print("   ", " ; ".join(f"{k}={r[k]}" for k in ("day", "date", "year", "source", "motif", "comment") if r.get(k)))
