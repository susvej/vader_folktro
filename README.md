# Väderlore & väderhistoria: the knowledge graph

The content of the site is an RDF knowledge graph kept as **Turtle files in this
repository**. The files under `graph/` are the only content store: there is no
database, triple store or SPARQL endpoint in phase 1, and the site (story 2.5) is
generated from these files at build time.

## Layout

| Path | What it holds |
|---|---|
| `graph/ontology/vaderlore.ttl` | Classes and properties: `:Saying`, `:Source`, `:Attestation` and their properties |
| `graph/shapes/shapes.ttl` | SHACL shapes the build check validates against (configuration, not content) |
| `graph/sayings/` | One file per saying, together with its attestations |
| `graph/sources/` | One file per source, together with the agent behind the work |
| `graph/agents/agents.ttl` | Agents who made or checked content, such as translators |
| `src/vaderlore/` | The loader (`graph.py`) and the build check (`check.py`) |
| `tests/` | Tests and small fixture graphs |

## Setup

Requires [uv](https://docs.astral.sh/uv/). It installs Python 3.12 and the
dependencies (rdflib, pySHACL, pytest):

```sh
uv sync
```

## Run the check

```sh
uv run vaderlore-check
```

It prints `OK` with node counts and exits 0, or prints one `FAIL` line per problem,
naming the node, and exits 1. It checks:

- the SHACL shapes in `graph/shapes/`: every saying has one `:hasID`, its text, a
  primary source, at least one topic, a licence and provenance; every attestation has
  its source, locator, year, original wording and, when the original is not Swedish,
  a Swedish translation with who translated it; every source has a title, the copy
  consulted, a licence and the agent behind it;
- that every `:hasID` is unique across the graph;
- that every text literal carries a language tag (`"..."@sv`, `"..."@en`). Typed
  values such as `"1917"^^xsd:gYear` and IRIs are exempt, and so is `graph/shapes/`.

Run the tests with `uv run pytest -q`.

## Adding content

1. **Source.** If the source is new, add `graph/sources/<slug>.ttl` with `:hasTitle`,
   `:hasEdition`, `:hasPublicationYear`, `dct:language`, `prov:wasAttributedTo` (an
   agent, typed `prov:Agent`), `dct:source` (the online copy you checked),
   `:accessedOn` and `dct:license`. Check the licence of the specific edition and scan.
2. **Saying.** Add `graph/sayings/<id>.ttl`. The file name, the `:hasID` value and the
   IRI `saying:<id>` use the same slug, typed `xsd:token`. Give the wording in
   `:hasText` with its language tag, at least one `:hasTopic` (a short English text
   `@en`; use the same text as other sayings and events on the same topic), the
   `:hasPrimarySource`, `prov:wasDerivedFrom` its attestation and `dct:license`.
3. **Attestation.** In the same file, add `attestation:<id>-<source>` with `:attests`,
   `:hasSource` and `prov:wasDerivedFrom` (both to the source), `:locator`,
   `:attestedDate` (`xsd:gYear`), `:originalText` copied **verbatim** with its language
   tag, and `dct:license`. If the original is not Swedish, add `:swedishText "..."@sv`
   and `:translatedBy` (and `:translationCheckedBy` once someone has checked it).
4. **Variants.** Link variants with `:variantOf` in one direction only. It is
   symmetric: the loader returns the link both ways.
5. Copy the existing red-sky files (`graph/sayings/the-sky-is-red-matt-16.ttl` and
   `graph/sayings/himmelen-ar-rod-matt-16.ttl`) as templates.
6. Run `uv run vaderlore-check` and fix what it names.

**Every content change is a git commit.** The repository is the master copy of the
content; a change that is not committed does not exist.

## The IRI base

The files use the placeholder base `https://example.org/vaderlore/` until the site
has a domain (OQ-09). The base is set in one place, `[tool.vaderlore] base-iri` in
`pyproject.toml`; when it is changed, the loader rewrites every IRI under the
placeholder to the new base when the graph is loaded. The Turtle files keep the
placeholder.
