"""Network inspection of the start page (NFR-PRIV-01, INV-5, story 8.2).

    uv run --with playwright python tools/audit/network_check.py SITE_DIR [--live]

Opens the start page in the installed Microsoft Edge (headless), on a scheduled day and on
a fallback day, makes a guess and opens the reveal. Reports every request, and whether a
cookie or anything in browser storage was left. With SITE_DIR the build is served from this
machine; with --live the deployed site is inspected as well.
"""

from __future__ import annotations

import functools
import sys
import threading
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

LIVE = "https://vader.vejdemo.se/"
DAYS = (datetime(2027, 1, 1, 12), datetime(2027, 6, 15, 12))


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args) -> None:
        pass


def inspect(browser, base: str, when: datetime) -> list[str]:
    context = browser.new_context()
    page = context.new_page()
    page.clock.set_fixed_time(when)
    requests = []
    context.on("request", lambda r: requests.append((r.method, r.url)))
    page.goto(base, wait_until="networkidle")
    block = page.locator("article.daily:visible")
    problems = [] if block.count() == 1 else [f"{block.count()} daily blocks visible"]
    block.locator("input[type=radio]").first.check()
    block.locator("details.reveal > summary").click()
    page.wait_for_timeout(1000)
    for method, url in requests:
        print(f"  {when:%Y-%m-%d}  {method} {url}")
        if urlsplit(url).netloc != urlsplit(base).netloc:
            problems.append(f"request to another origin: {url}")
        if method != "GET" or urlsplit(url).query:
            problems.append(f"sends data: {method} {url}")
    if cookies := context.cookies():
        problems.append(f"cookies: {cookies}")
    stored = page.evaluate("async () => localStorage.length + sessionStorage.length"
                           " + (await indexedDB.databases()).length")
    if stored:
        problems.append(f"{stored} item(s) in browser storage")
    context.close()
    return problems


def main(argv: list[str]) -> int:
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=argv[0]))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    bases = [f"http://127.0.0.1:{server.server_port}/"] + ([LIVE] if "--live" in argv else [])
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        for base in bases:
            print(base)
            for when in DAYS:
                problems += [f"{base} {when:%Y-%m-%d}: {x}" for x in inspect(browser, base, when)]
        browser.close()
    server.shutdown()
    print(f"\n{len(problems)} finding(s)")
    for problem in problems:
        print(f"  {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
