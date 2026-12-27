"""Load the knowledge graph from the Turtle files under graph/ (FR-KG-01, INV-6).

The Turtle files are the only content store. Everything under ``graph/`` except
``graph/shapes/`` is content and is loaded into one data graph; ``graph/shapes/``
holds the SHACL shapes, which are validator configuration and are loaded apart.

The files are written with the placeholder base ``https://example.org/vaderlore/``
(OQ-09). The base actually used is set in one place, ``[tool.vaderlore] base-iri``
in ``pyproject.toml``; when it differs from the placeholder, the loader rewrites
every IRI under the placeholder to the configured base.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from rdflib import RDF, Graph, Namespace, URIRef
from rdflib.term import Node

REPO_ROOT = Path(__file__).resolve().parents[2]
GRAPH_DIR = REPO_ROOT / "graph"
SHAPES_SUBDIR = "shapes"

PLACEHOLDER_BASE = "https://example.org/vaderlore/"


def configured_base(pyproject: Path = REPO_ROOT / "pyproject.toml") -> str:
    """Return the IRI base from ``[tool.vaderlore] base-iri``, or the placeholder."""
    if not pyproject.is_file():
        return PLACEHOLDER_BASE
    with pyproject.open("rb") as f:
        config = tomllib.load(f)
    return config.get("tool", {}).get("vaderlore", {}).get("base-iri", PLACEHOLDER_BASE)


def vocab(base: str | None = None) -> Namespace:
    """The ontology namespace (the ``:`` prefix), under ``base`` or the configured base."""
    return Namespace(base if base is not None else configured_base())


@dataclass
class LoadedGraph:
    data: Graph
    shapes: Graph
    base: str = PLACEHOLDER_BASE
    files: list[Path] = field(default_factory=list)
    # Files under graph/ that are not Turtle (.ttl) and so are never loaded or checked.
    unsupported: list[Path] = field(default_factory=list)


def _rebase(graph: Graph, base: str) -> Graph:
    if base == PLACEHOLDER_BASE:
        return graph

    def swap(term: Node) -> Node:
        if isinstance(term, URIRef) and str(term).startswith(PLACEHOLDER_BASE):
            return URIRef(base + str(term)[len(PLACEHOLDER_BASE):])
        return term

    out = Graph()
    for prefix, ns in graph.namespaces():
        out.bind(prefix, swap(URIRef(ns)), replace=True)
    for s, p, o in graph:
        out.add((swap(s), swap(p), swap(o)))
    return out


def load(
    graph_dir: Path | str = GRAPH_DIR,
    shapes_dir: Path | str | None = None,
    base: str | None = None,
) -> LoadedGraph:
    """Load every ``*.ttl`` under ``graph_dir`` into one data graph.

    ``shapes_dir`` defaults to ``graph_dir/shapes``; files under it go into the
    shapes graph instead of the data graph. ``base`` defaults to the configured base.
    """
    graph_dir = Path(graph_dir).resolve()
    shapes_dir = (Path(shapes_dir) if shapes_dir is not None else graph_dir / SHAPES_SUBDIR).resolve()
    base = base if base is not None else configured_base()
    if not graph_dir.is_dir():
        raise FileNotFoundError(f"graph directory not found: {graph_dir}")

    data, shapes = Graph(), Graph()
    files: list[Path] = []
    unsupported = sorted(
        p for p in graph_dir.rglob("*")
        if p.is_file() and p.suffix.lower() not in (".ttl", ".md")
    )
    for path in sorted(graph_dir.rglob("*.ttl")):
        if shapes_dir in path.resolve().parents:
            continue
        data.parse(path, format="turtle")
        files.append(path)
    if shapes_dir.is_dir():
        for path in sorted(shapes_dir.rglob("*.ttl")):
            shapes.parse(path, format="turtle")
            files.append(path)

    return LoadedGraph(data=_rebase(data, base), shapes=_rebase(shapes, base), base=base, files=files, unsupported=unsupported)


def variants_of(graph: Graph, saying: URIRef, base: str | None = None) -> set[URIRef]:
    """Variants of ``saying``, honouring the symmetry of ``:variantOf`` (FR-KG-03).

    One asserted direction is enough: A ``:variantOf`` B makes A a variant of B and
    B a variant of A. Computed here, with no reasoner. ``base`` defaults to the
    configured base, matching what ``load()`` returns.
    """
    variant_of = vocab(base).variantOf
    found = set(graph.objects(saying, variant_of)) | set(graph.subjects(variant_of, saying))
    found.discard(saying)
    return {v for v in found if isinstance(v, URIRef)}


def contradicting_motifs(graph: Graph, motif: URIRef, base: str | None = None) -> set[URIRef]:
    """The motifs that contradict ``motif``, honouring the symmetry of ``:contradictsMotif``
    (FR-CNT-04): one asserted direction is enough, as in ``variants_of``."""
    contradicts = vocab(base).contradictsMotif
    found = set(graph.objects(motif, contradicts)) | set(graph.subjects(contradicts, motif))
    found.discard(motif)
    return {m for m in found if isinstance(m, URIRef)}


PARENT_PREFIX = "fam-"  # the importer gives this prefix to parent motifs and to no other motif


def is_parent_motif(motif: URIRef) -> bool:
    """Whether ``motif`` is a parent motif (story 3.8), with or without child motifs."""
    return str(motif).rsplit("/", 1)[-1].startswith(PARENT_PREFIX)


def parent_motifs(graph: Graph, motif: URIRef, base: str | None = None) -> set[URIRef]:
    """The parent motifs of ``motif`` (``:broaderMotif``, story 3.8)."""
    return {m for m in graph.objects(motif, vocab(base).broaderMotif) if isinstance(m, URIRef)}


def child_motifs(graph: Graph, parent: URIRef, base: str | None = None) -> set[URIRef]:
    """The motifs whose parent is ``parent`` (``:broaderMotif``, story 3.8); empty when
    ``parent`` is not a parent motif."""
    return {m for m in graph.subjects(vocab(base).broaderMotif, parent) if isinstance(m, URIRef)}


def verdicts_of(graph: Graph, saying: URIRef, base: str | None = None) -> set[URIRef]:
    """The verdicts on ``saying`` (``:hasTruthVerdict``): ours, external ones and others,
    each its own node with value, basis, attribution and date (FR-KG-05, FR-TST-11).
    ``base`` defaults to the configured base, matching what ``load()`` returns.
    """
    return {v for v in graph.objects(saying, vocab(base).hasTruthVerdict) if isinstance(v, URIRef)}


def sharing_topic(graph: Graph, node: URIRef, base: str | None = None) -> set[URIRef]:
    """The sayings and events that share at least one ``:hasTopic`` with ``node``
    (FR-KG-04, FR-HIS-04).

    Topics are matched by the same text and language tag ("frost"@en), which is how
    sayings and events are joined. ``node`` itself is left out. ``base`` defaults to the
    configured base, matching what ``load()`` returns.
    """
    v = vocab(base)
    kinds = {v.Saying, v.WeatherRelatedEvent}
    found: set[URIRef] = set()
    for topic in graph.objects(node, v.hasTopic):
        for other in graph.subjects(v.hasTopic, topic):
            if isinstance(other, URIRef) and other != node and kinds & set(graph.objects(other, RDF.type)):
                found.add(other)
    return found


# Sayings that share only an image or a piece of advice may predict something else (story 3.6).
NOT_PREDICTION_KINDS = ("image", "advice")


def assessed_by_motif(graph: Graph, base: str | None = None) -> dict[URIRef, set[URIRef]]:
    """For each motif that carries a verdict, its sayings with a verdict of their own. A
    verdict carries over a prediction motif only: not over image or advice motifs, nor over
    parent motifs, whose families share an idea, not a claim (stories 3.6 and 3.8)."""
    v = vocab(base)
    ns = str(v)
    skipped = {URIRef(f"{ns}motif-kind/{kind}") for kind in NOT_PREDICTION_KINDS}
    found: dict[URIRef, set[URIRef]] = {}
    for saying in set(graph.subjects(v.hasTruthVerdict, None)):
        if not verdicts_of(graph, saying, base):
            continue
        for motif in graph.objects(saying, v.hasMotif):
            if graph.value(motif, v.hasMotifKind) in skipped or is_parent_motif(motif):
                continue
            found.setdefault(motif, set()).add(saying)
    return found


def assessed_mates(graph: Graph, saying: URIRef, by_motif: dict[URIRef, set[URIRef]],
                   base: str | None = None) -> set[URIRef]:
    """The other sayings with a verdict of their own that are variants of ``saying``: of the
    same prediction motif (``by_motif`` from :func:`assessed_by_motif`) or ``:variantOf`` it.
    Nothing is written to the graph; the reach is worked out each time (story 4.6)."""
    found: set[URIRef] = set()
    for motif in graph.objects(saying, vocab(base).hasMotif):
        found |= by_motif.get(motif, set())
    found |= {s for s in variants_of(graph, saying, base) if verdicts_of(graph, s, base)}
    found.discard(saying)
    return found
