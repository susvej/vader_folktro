"""Build check for the knowledge graph: ``uv run vaderlore-check``.

Runs the SHACL shapes in ``graph/shapes/`` plus two scripted rules that SHACL
cannot state without listing every property:

* every ``:hasID`` is unique across the graph (FR-KG-02);
* every literal in the content carries a language tag (NFR-LANG-02), unless its
  datatype is on an explicit allowlist of non-text types (dates, times, years,
  numbers, booleans, xsd:anyURI) or is xsd:token, the approved type of ``:hasID``.
  ``graph/shapes/`` is exempt: it is validator configuration, not content.

It also fails on any file under ``graph/`` that is not Turtle (``.ttl``), since such
a file would never be loaded or checked (``.md`` notes are allowed).

Prints one line per failing node and exits 1; prints "OK" with node counts and
exits 0 when the graph passes.
"""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from pyshacl import validate
from rdflib import RDF, XSD, Graph, Literal, Namespace
from rdflib.term import Node

from vaderlore.graph import GRAPH_DIR, LoadedGraph, load, vocab

SH = Namespace("http://www.w3.org/ns/shacl#")

# Datatypes whose literals are not text in a language and so need no language tag.
NON_TEXT_DATATYPES = frozenset(
    XSD[name]
    for name in (
        "date", "dateTime", "dateTimeStamp", "time", "duration",
        "dayTimeDuration", "yearMonthDuration",
        "gYear", "gYearMonth", "gMonth", "gMonthDay", "gDay",
        "decimal", "integer", "nonNegativeInteger", "positiveInteger",
        "nonPositiveInteger", "negativeInteger", "long", "int", "short", "byte",
        "unsignedLong", "unsignedInt", "unsignedShort", "unsignedByte",
        "float", "double", "boolean", "anyURI",
        "token",  # the approved type of :hasID (modelling review, 2026-12-24)
    )
)


@dataclass(frozen=True, order=True)
class Problem:
    node: str
    rule: str
    message: str

    def __str__(self) -> str:
        return f"FAIL {self.node} [{self.rule}] {self.message}"


def _name(graph: Graph, node: Node) -> str:
    try:
        return node.n3(graph.namespace_manager)
    except Exception:  # pragma: no cover - blank nodes etc.
        return str(node)


def shacl_problems(data: Graph, shapes: Graph) -> list[Problem]:
    conforms, results, _ = validate(
        data, shacl_graph=shapes, inference="none", allow_warnings=False, advanced=False
    )
    if conforms:
        return []
    problems = []
    for result in results.subjects(RDF.type, SH.ValidationResult):
        focus = results.value(result, SH.focusNode)
        path = results.value(result, SH.resultPath)
        message = results.value(result, SH.resultMessage)
        text = str(message) if message is not None else "SHACL constraint violated"
        if path is not None:
            text = f"{_name(data, path)}: {text}"
        problems.append(Problem(_name(data, focus), "shacl", text))
    return problems


def duplicate_id_problems(data: Graph, base: str | None = None) -> list[Problem]:
    by_id: dict[str, set[Node]] = defaultdict(set)
    for node, value in data.subject_objects(vocab(base).hasID):
        by_id[str(value)].add(node)
    problems = []
    for value, nodes in sorted(by_id.items()):
        if len(nodes) > 1:
            names = sorted(_name(data, n) for n in nodes)
            for name in names:
                others = ", ".join(n for n in names if n != name)
                problems.append(
                    Problem(name, "unique-id", f':hasID "{value}" is also used by {others}')
                )
    return problems


def language_tag_problems(data: Graph) -> list[Problem]:
    problems = set()
    for s, p, o in data:
        if isinstance(o, Literal) and o.language is None and o.datatype not in NON_TEXT_DATATYPES:
            problems.add(
                Problem(
                    _name(data, s),
                    "language-tag",
                    f'{_name(data, p)} "{o}" has no language tag',
                )
            )
    return sorted(problems)


def file_problems(loaded: LoadedGraph) -> list[Problem]:
    return [
        Problem(str(path), "turtle-only", "only .ttl files are loaded; this file is never checked")
        for path in loaded.unsupported
    ]


def check_graph(loaded: LoadedGraph) -> list[Problem]:
    """All problems in a loaded graph, sorted by node."""
    if len(loaded.shapes) == 0:
        return [Problem("(shapes)", "shapes", "no SHACL shapes found")]
    problems = (
        file_problems(loaded)
        + shacl_problems(loaded.data, loaded.shapes)
        + duplicate_id_problems(loaded.data, loaded.base)
        + language_tag_problems(loaded.data)
    )
    return sorted(set(problems))


def check(graph_dir: Path | str = GRAPH_DIR, shapes_dir: Path | str | None = None) -> list[Problem]:
    return check_graph(load(graph_dir, shapes_dir))


def counts(loaded: LoadedGraph) -> dict[str, int]:
    v = vocab(loaded.base)
    return {
        "sayings": len(set(loaded.data.subjects(RDF.type, v.Saying))),
        "attestations": len(set(loaded.data.subjects(RDF.type, v.Attestation))),
        "sources": len(set(loaded.data.subjects(RDF.type, v.Source))),
        "verdicts": len(set(loaded.data.subjects(RDF.type, v.Verdict))),
        "triples": len(loaded.data),
    }


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="vaderlore-check", description=__doc__.splitlines()[0])
    parser.add_argument("graph_dir", nargs="?", default=str(GRAPH_DIR), help="graph directory (default: graph/)")
    parser.add_argument("--shapes", default=None, help="shapes directory (default: GRAPH_DIR/shapes)")
    args = parser.parse_args(argv)

    try:
        loaded = load(args.graph_dir, args.shapes)
    except Exception as exc:  # unreadable Turtle is a failed check, not a crash
        print(f"FAIL could not load the graph: {exc}")
        return 1
    if len(loaded.shapes) == 0:
        print("FAIL no SHACL shapes found")
        return 1

    problems = check_graph(loaded)
    if problems:
        for problem in problems:
            print(problem)
        print(f"{len(problems)} problem(s) on {len({p.node for p in problems})} node(s)")
        return 1

    c = counts(loaded)
    print(
        f"OK: {c['sayings']} sayings, {c['attestations']} attestations, "
        f"{c['sources']} sources, {c['verdicts']} verdicts, {c['triples']} triples ({len(loaded.files)} files)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
