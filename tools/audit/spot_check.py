"""The five pages a person spot-checks (story 8.2). A fixed seed gives the same pages again.

    uv run python tools/audit/spot_check.py
"""

from __future__ import annotations

import random

from rdflib.namespace import DCTERMS

from vaderlore.graph import GRAPH_DIR, load, verdicts_of
from vaderlore.site import Config, Site

LIVE = "https://vader.vejdemo.se/"


def main() -> None:
    site = Site(load(GRAPH_DIR, None), Config(LIVE, "x@example.org"))
    g, v = site.g, site.v
    pick = random.Random(2027).choice
    tested = [s for s in site.sayings if verdicts_of(g, s, site.base)]
    restricted = {s for s in site.sources
                  if any("InC" in str(x) or "CNE" in str(x) for x in g.objects(s, DCTERMS.license))}
    quoted = sorted({saying for att, source in g.subject_objects(v.hasSource) if source in restricted
                     for saying in g.objects(att, v.attests)}, key=str)
    print(f"1. {LIVE}")
    print(f"2. {LIVE}om-sajten")
    for number, pool in enumerate((site.events, tested, quoted), 3):
        node = pick(pool)
        print(f"{number}. {LIVE}{site.page_path(node)}  {site.title_plain(node)}")


if __name__ == "__main__":
    main()
