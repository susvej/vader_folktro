"""Story 3.10: print the flagged sayings, or those before 1800, beside what the site shows.

    uv run python tools/modern-swedish/flagged.py flags <from> <to>
    uv run python tools/modern-swedish/flagged.py old <from> <to>"""
import sys

from rdflib import Graph, Namespace

from pilot import OUT, ROOT, read

V = Namespace("https://example.org/vaderlore/")


def main(mode, start, stop):
    graph = Graph().parse(ROOT / "graph" / "modern" / "sayings.ttl")
    source = {r["id"]: r for r in read(OUT / "full-input.jsonl")}
    gemini = {r["id"]: r["modern"] for r in read(OUT / "full-gemini.jsonl")}
    problems = {}
    for f in read(OUT / "verify-full.jsonl"):
        problems.setdefault(f["id"], []).append(f["where"][0].upper() + ": " + f["problem"])
    if mode == "flags":
        ids = sorted(problems)
    else:
        ids = sorted(i for i, r in source.items() if 0 < int((r.get("year") or "0").split()[0][:4]) < 1800)
    print(len(ids), "sayings")
    for n, i in list(enumerate(ids))[int(start):int(stop)]:
        node = V["saying/" + i]
        print(f"#{n} O: {source[i]['text']}")
        for tag, name in (("M", "modernText"), ("E", "explanationText")):
            if value := graph.value(node, V[name]):
                print(f"  {tag}: {value}")
        for note in graph.objects(node, V.wordNote):
            print(f"  W: {note}")
        if mode == "flags":
            print("  !", " / ".join(problems[i]))


if __name__ == "__main__":
    main(*sys.argv[1:])
