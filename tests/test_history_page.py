"""The page "Väderhistoria" (story 6.3): the timeline of events, and what ``events.js``
shows for a choice (run with Node on a stand-in for the page)."""

import json
import re
import shutil
import subprocess
from html import unescape
from pathlib import Path

import pytest

from test_site import build
from vaderlore import site as site_module


@pytest.fixture(scope="module")
def site(tmp_path_factory, small_graph) -> Path:
    out = tmp_path_factory.mktemp("history") / "site"
    assert build(out, small_graph) == 0
    return out


@pytest.fixture(scope="module")
def page(site) -> str:
    return (site / "historia" / "index.html").read_text(encoding="utf-8")


def entries_of(page: str) -> list[dict]:
    listed = page.partition('<ol id="events" class="timeline">\n')[2].partition("</ol>")[0]
    entries = []
    for attrs, when, href, title in re.findall(
            r'<li([^>]*)><span class="when">(.*?)</span><a href="/([^"]+)">(.*?)</a></li>\n', listed, re.S):
        data = {k: unescape(v) for k, v in re.findall(r' data-([a-z])="([^"]*)"', attrs)}
        entries.append({"href": href, "when": unescape(when), "data": data,
                        "title": unescape(re.sub(r"<[^>]+>", "", title))})
    return entries


def slugs(entries: list[dict], shown: list[int]) -> set[str]:
    return {entries[i]["href"].removeprefix("event/") for i in shown}


def test_every_event_is_on_the_timeline_once_and_oldest_first(site, page):
    entries = entries_of(page)
    pages = {p.parent.relative_to(site).as_posix() for p in site.glob("event/*/index.html")}
    assert sorted(x["href"] for x in entries) == sorted(pages)
    first_years = [int(x["data"]["y"].split()[0]) for x in entries]
    assert first_years == sorted(first_years)
    assert entries[0]["when"] == "september 480 f.Kr."
    assert '<div id="events-filter" class="filter" hidden>' in page
    assert not re.search(r"<li[^>]* hidden", page)
    assert (site / "events.js").is_file()
    assert "events-d" not in page  # no filter by day


def test_further_reading_follows_the_timeline(page):
    after = page.partition("</ol>")[2]
    assert "<h2>Fördjupningsmaterial</h2>" in after
    for title in ("Klimatet och människan under 12 000 år", "Istider och värmeböljor som format vår historia",
                  "The Weather Factor", "When Weather Changed History"):
        assert f"<em>{title}</em></a>" in after


def test_the_list_of_sayings_has_no_events(site):
    alla = (site / "alla" / "index.html").read_text(encoding="utf-8")
    assert "<h1>Alla ordspråk</h1>" in alla
    assert 'href="/event/' not in alla


def test_the_years_offered_are_those_an_event_covers(page):
    select = page.partition('<select id="events-y">')[2].partition("</select>")[0]
    years = [int(y) for y in re.findall(r'<option value="(-?\d+)">', select)]
    covered = [[int(y) for y in x["data"]["y"].split()] for x in entries_of(page)]
    # a range of more than 20 years offers its first and last year only (story 6.4)
    assert years == sorted({y for ys in covered for y in (ys if len(ys) <= 20 else (ys[0], ys[-1]))})


@pytest.mark.parametrize("value, years, months", [
    ("1658-02-09", [1658], [2]),
    ("1700-05", [1700], [5]),
    ("1601-22", [1601], [6, 7, 8]),
    ("1709-24", [1708, 1709], [12, 1, 2]),
    ("1695/1697", [1695, 1696, 1697], []),
    ("1722", [1722], []),
    ("175X", list(range(1750, 1760)), []),
    ("-0479-09", [-479], [9]),
])
def test_what_an_event_date_covers(value, years, months):
    assert site_module.event_span(value) == (years, months)


def test_a_long_range_offers_only_its_first_and_last_year(page):
    years = page.partition('<select id="events-y">')[2].partition("</select>")[0]
    assert '<option value="800">' in years and '<option value="1000">' in years  # the Maya droughts
    assert '<option value="900">' not in years


def test_the_timeline_order_is_by_the_first_date_covered():
    oldest_first = ["-0479-09", "0009-09", "1708", "1708-11-30", "1709-24", "1708-12-31", "1709-01-01", "1709-03", "1709-22",
                    "1709-12-24"]
    assert sorted(reversed(oldest_first), key=site_module.event_start) == oldest_first


RUNNER = """
const [entries, script, actions] = JSON.parse(require("fs").readFileSync(0, "utf8"));
const items = entries.map(x => ({dataset: x.data, hidden: false,
  querySelector: () => ({textContent: x.title})}));
const on = target => Object.assign(target, {on: {}, addEventListener(type, f) { this.on[type] = f; }});
const fields = {};
for (const key of ["q", "m", "y", "clear", "count"]) fields["events-" + key] = on({value: "", textContent: ""});
const panel = on({hidden: true});
global.document = {getElementById: id => ({"events-filter": panel, events: {children: items}, ...fields})[id]};
global.window = on({});
eval(script);
const state = () => ({shown: items.flatMap((x, i) => x.hidden ? [] : [i]),
                      count: fields["events-count"].textContent, panel: !panel.hidden});
const out = [state()];
for (const a of actions) {
  if (a.clear) fields["events-clear"].on.click();
  else {
    for (const [key, value] of Object.entries(a)) fields["events-" + key].value = value;
    panel.on.input();
  }
  out.push(state());
}
console.log(JSON.stringify(out));
"""


def run(entries: list[dict], actions: list[dict]) -> list[dict]:
    script = site_module.EVENTS_FILE.read_text(encoding="utf-8")
    done = subprocess.run(["node", "-e", RUNNER], input=json.dumps([entries, script, actions]),
                          capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(done.stdout)


node = pytest.mark.skipif(shutil.which("node") is None, reason="Node is not installed")


@node
def test_no_choice_shows_every_event(page):  # E1
    entries = entries_of(page)
    [start] = run(entries, [])
    assert start["shown"] == list(range(len(entries))) and start["panel"]
    assert start["count"] == f"Visar {len(entries)} av {len(entries)} händelser."


@node
def test_a_month_shows_day_and_season_events_only(page):  # E2, E3, E4
    entries = entries_of(page)
    months = ["11", "06", "07", "08", "12", "01", "02"]
    states = run(entries, [{"m": m} for m in months])[1:]
    shown = {m: slugs(entries, s["shown"]) for m, s in zip(months, states)}
    assert {s[:4] for s in shown["11"]} == {"1529", "1620", "1632", "1872", "1970"}
    for summer in ("06", "07", "08"):
        assert any(s.startswith("1601") for s in shown[summer])
    for winter in ("12", "01", "02"):
        assert any(s.startswith("1708") or s.startswith("1709") for s in shown[winter])
    undated = {x["href"].removeprefix("event/") for x in entries if "m" not in x["data"]}
    assert undated and all(not (undated & s) for s in shown.values())
    assert "visas inte när en månad är vald" in page


@node
def test_a_year_matches_every_year_an_event_covers(page):  # E5
    entries = entries_of(page)
    _, middle, first, second = run(entries, [{"y": "1696"}, {"y": "1708"}, {"y": "1709"}])
    assert {s[:4] for s in slugs(entries, middle["shown"])} == {"1695"}
    assert first["shown"] == second["shown"] and len(first["shown"]) == 1


@node
def test_free_text_then_no_match_then_clear(page):  # E6, E7
    entries = entries_of(page)
    _, found, story, none, cleared = run(entries, [
        {"q": " BÄLT "}, {"q": "dahlbergh"}, {"q": "", "m": "11", "y": "1658"}, {"clear": True}])
    assert any(s.startswith("1658") for s in slugs(entries, found["shown"]))
    assert {s[:4] for s in slugs(entries, story["shown"])} == {"1658"}  # only in the story text
    assert none["shown"] == [] and none["count"] == "Inga händelser matchar."
    assert cleared["shown"] == list(range(len(entries)))
