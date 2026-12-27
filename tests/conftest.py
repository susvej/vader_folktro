"""Shared fixtures: the real graph loaded once, and a small copy of the real graph.

Since story 3.2 the real graph holds over 13,000 sayings: loading it takes many seconds,
checking it with SHACL most of a minute, and building the site from it minutes. Tests
that only read the real graph share one load (``real_graph``; never change it). Tests that
change a graph and check it, and most site tests, use ``small_graph``: every file of the
real graph except the imported sayings, plus a selection of real imported sayings and the
verdict files (graph/verdicts/, story 4.1) of the selected sayings only, the stories
(graph/stories/, story 4.5) whose marked sayings are all selected, and no year schedule
(graph/schedule/, story 7.2)."""

import re
import shutil
from pathlib import Path

import pytest

from vaderlore.graph import GRAPH_DIR, LoadedGraph, load
from vaderlore.outcomes import write as write_outcomes
from vaderlore.testmethods import write as write_testmethods

KYNDELSMASS = "kyndelsmess-to-fruset-korn-och-ruttet-e38f36"
SJUSOVARE = "som-vadret-ar-sjusofvaredagen-blir-det-eb1b41"
SAME_DAY = "gar-sjusovaredan-in-med-regn-gar-62d641"  # a recipe; SJUSOVARE has our own test instead
KYNDELSMASS_WINTER = "kyndelsmassodagen-sages-alltid-vara-ett-vinterma-3695d1"
SAME_TOPIC_EXTRA = 20  # Swedish sayings on Sjusovare's topic, more than RELATED_SAYINGS
# Story 4.1: sayings with prior-work verdicts. Anders carries SMHI's data verdict
# (FR-TST-12); the English red-sky saying carries many external verdicts with conditions.
ANDERS = "om-anders-braskar-jul-slaskar-och-107557"
RED_SKY = "sky-red-in-the-morning-is-0a2114"
# Story 3.6: the wolf in the stable (two kinds of motif) and two sayings of contradicting motifs.
WOLF = "auf-lichtme-sieht-der-schafer-den-af567c"
FLAX_GOOD = "fallt-auf-lichtme-sonnenschein-wird-der-9fa391"
FLAX_POOR = "lichtmis-vroeg-de-zon-aan-den-f0b1e1"
# Story 4.5: the tested sayings of "spread everywhere, yet not true". The ground-hog saying
# is tested for two Candlemas motifs; the spider saying's sources are all low-trust.
GROUNDHOG = "if-the-ground-hog-is-sunning-dcb62f"
SPIDERS = "nar-spindlarna-vafva-flitigt-ute-blir-bc58bb"


def make_small_graph(dest: Path) -> Path:
    """A copy of the real graph with only a selection of the imported sayings, and
    ``variants/motifs.ttl`` cut down to the selected sayings' links and motifs, and to the
    ``:contradictsMotif`` links between those motifs; the parents of kept motifs are kept,
    with the ``:broaderMotif`` links between kept motifs (story 3.8)."""
    sayings_dir = GRAPH_DIR / "sayings"
    imported = {p.stem: p for p in sayings_dir.glob("*/*.ttl")}
    motifs_file = GRAPH_DIR / "variants" / "motifs.ttl"
    text = motifs_file.read_text(encoding="utf-8")
    links = re.findall(r"^saying:(\S+) :hasMotif motif:(\S+) \.$", text, re.M)
    motifs_of: dict[str, set[str]] = {}
    members: dict[str, set[str]] = {}
    for saying, motif in links:
        motifs_of.setdefault(saying, set()).add(motif)
        members.setdefault(motif, set()).add(saying)
    chosen = {KYNDELSMASS, SJUSOVARE, KYNDELSMASS_WINTER, ANDERS, RED_SKY, WOLF, FLAX_GOOD, FLAX_POOR, GROUNDHOG, SPIDERS, SAME_DAY}
    for anchor in (KYNDELSMASS, KYNDELSMASS_WINTER, ANDERS, WOLF, FLAX_GOOD, FLAX_POOR, GROUNDHOG, SPIDERS):
        for motif in motifs_of.get(anchor, ()):
            chosen |= members[motif]
    topic = re.search(r':hasTopic ("[^"]*"@en)', imported[SJUSOVARE].read_text(encoding="utf-8")).group(1)
    same = [stem for stem, path in sorted(imported.items())
            if path.parent.name == "sv" and f":hasTopic {topic}" in path.read_text(encoding="utf-8")]
    chosen |= set(same[:SAME_TOPIC_EXTRA])
    verdicts_dir = GRAPH_DIR / "verdicts"
    stories_dir = GRAPH_DIR / "stories"
    shutil.copytree(GRAPH_DIR, dest, ignore=lambda d, names: [
        n for n in names
        if (Path(d) == sayings_dir and (sayings_dir / n).is_dir()) or (Path(d) == motifs_file.parent and n == motifs_file.name)
        or Path(d) in (verdicts_dir, stories_dir) or (Path(d) == GRAPH_DIR and n == "schedule")  # its sayings are not all chosen
    ])
    for path in sorted(stories_dir.glob("*.ttl")):
        marked = set(re.findall(r"\bsaying:([a-z0-9-]+)", path.read_text(encoding="utf-8").split(":storyMember", 1)[1]))
        if marked <= chosen:
            shutil.copy2(path, dest / "stories" / path.name)
    for path in sorted(verdicts_dir.glob("*.ttl")):
        if path.stem in chosen:
            shutil.copy2(path, dest / "verdicts" / path.name)
    for stem in sorted(chosen):
        src = imported[stem]
        (dest / "sayings" / src.parent.name).mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest / "sayings" / src.parent.name / src.name)
    kept_motifs = {m for s in chosen for m in motifs_of.get(s, ())}
    kept_motifs |= {p for c, p in re.findall(r"^motif:(\S+) :broaderMotif motif:(\S+) \.$", text, re.M) if c in kept_motifs}
    head, _, body = text.partition("\nmotif:")
    blocks = ("motif:" + body).split("\n\n")
    out = [head.rstrip("\n") + "\n"]
    for block in blocks:
        block = block.strip("\n")
        if " :contradictsMotif " in block or " :broaderMotif " in block:
            out.append("\n".join(line for line in block.splitlines()
                                 if set(re.findall(r"motif:(\S+)", line)) <= kept_motifs) + "\n")
        elif block.startswith("motif:"):
            if block.split()[0][len("motif:"):] in kept_motifs:
                out.append(block + "\n")
        else:
            out.append("\n".join(line for line in block.splitlines()
                                 if line.split(" ", 1)[0][len("saying:"):] in chosen) + "\n")
    (dest / "variants").mkdir(exist_ok=True)
    (dest / "variants" / "motifs.ttl").write_text("\n".join(out), encoding="utf-8")
    write_outcomes(dest)  # the records depend on which sayings were chosen (story 4.6)
    write_testmethods(dest)  # as do the recipes and protocols (story 4.2)
    return dest


@pytest.fixture(scope="session")
def small_graph(tmp_path_factory) -> Path:
    return make_small_graph(tmp_path_factory.mktemp("small") / "graph")



@pytest.fixture(scope="session")
def real_graph() -> LoadedGraph:
    """The real graph, loaded once for the whole run. Read it; never change it."""
    return load()
