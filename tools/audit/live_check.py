"""Is the deployed site the build? (story 8.2)

    uv run python tools/audit/live_check.py SITE_DIR

Fetches every file of the build from the live site and compares the bytes. Build SITE_DIR
from the commit that was deployed.
"""

from __future__ import annotations

import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

LIVE = "https://vader.vejdemo.se/"


def differs(site: Path, path: Path) -> str | None:
    rel = path.relative_to(site).as_posix()
    url = LIVE + quote(rel.removesuffix("index.html"))
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "vaderlore-audit/1.0"})
            with urllib.request.urlopen(request, timeout=60) as response:
                return None if response.read() == path.read_bytes() else f"{rel}: differs"
        except OSError as exc:
            error = exc
    return f"{rel}: {error}"


def main(argv: list[str]) -> int:
    site = Path(argv[0])
    files = sorted(p for p in site.rglob("*") if p.is_file() and p.name != ".vaderlore-site")
    with ThreadPoolExecutor(8) as pool:
        found = [x for x in pool.map(lambda p: differs(site, p), files) if x]
    print(f"{len(files)} files compared, {len(found)} difference(s)")
    for line in found[:30]:
        print(f"  {line}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
