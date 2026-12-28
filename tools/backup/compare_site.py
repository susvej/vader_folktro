"""Compare every file of a built site with what a web server serves.

Usage: compare_site.py SITE_DIR BASE_URL

Hidden files are skipped: GitHub Pages does not publish them.
"""

import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def fetch(url, attempts=4):
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code < 500 and error.code != 429:
                raise
            if attempt == attempts:
                raise
        except OSError:
            if attempt == attempts:
                raise
        time.sleep(2**attempt)


def difference(root, path, base_url):
    """None if the served file equals the built one, else one line saying how not."""
    name = path.relative_to(root).as_posix()
    try:
        served = fetch(base_url.rstrip("/") + "/" + urllib.parse.quote(name))
    except OSError as error:
        return f"{name}: {error}"
    if served != path.read_bytes():
        return f"{name}: differs"
    return None


def site_files(root):
    return sorted(
        p
        for p in root.rglob("*")
        if p.is_file() and not any(part.startswith(".") for part in p.relative_to(root).parts)
    )


def main(argv):
    root, base_url = Path(argv[1]), argv[2]
    files = site_files(root)
    if not files:
        print(f"::error::no files in {root}")
        return 1
    with ThreadPoolExecutor(max_workers=16) as pool:
        found = [d for d in pool.map(lambda p: difference(root, p, base_url), files) if d]
    for line in found[:20]:
        print(line)
    if found:
        print(f"::error::{len(found)} of {len(files)} files do not match {base_url}")
        return 1
    print(f"all {len(files)} files match {base_url}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
