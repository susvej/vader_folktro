"""The filter panel on "Alla ordspråk": what each line of the list carries, and what
``filter.js`` shows for a choice (run with Node on a stand-in for the page)."""

import json
import re
import shutil
import subprocess
from html import unescape
from pathlib import Path

import pytest
from rdflib import Literal

from conftest import KYNDELSMASS
from test_site import build
from vaderlore import site as site_module
from vaderlore.graph import load


@pytest.fixture(scope="module")
def site(tmp_path_factory, small_graph) -> Path:
    out = tmp_path_factory.mktemp("filter") / "site"
    assert build(out, small_graph) == 0
    return out


@pytest.fixture(scope="module")
def page(site) -> str:
    return (site / "alla" / "index.html").read_text(encoding="utf-8")


def lines_of(page: str) -> list[dict]:
    listed = page.partition('<ul id="sayings">\n')[2].partition("</ul>")[0]
    lines = []
    found = re.findall(r'<li([^>]*)><a href="/([^"]+)">(.*?)</a> <span class="meta">[^<]*</span>(.*?)</li>\n',
                       listed, re.S)
    for attrs, href, link, rest in found:
        data = {k: unescape(v) for k, v in re.findall(r' data-([a-z])="([^"]*)"', attrs)}
        lines.append({"href": href, "data": data, "text": unescape(re.sub(r"<[^>]+>", "", link)),
                      "translation": unescape(re.sub(r"<[^>]+>", "", rest))})
    return lines


def options(page: str, key: str) -> dict[str, str]:
    """value -> shown name (without the count) of one filter."""
    if key == "t":
        found = re.findall(r'name="filter-t" value="(\d+)"> ([^<]*) \(\d+\)</label>', page)
    else:
        select = page.partition(f'<select id="filter-{key}">')[2].partition("</select>")[0]
        found = re.findall(r'<option value="([^"]+)">([^<]*?)(?: \(\d+\))?</option>', select)
    return {value: unescape(name) for value, name in found}


def number(page: str, key: str, name: str) -> str:
    return next(value for value, shown in options(page, key).items() if shown == name)


def test_every_saying_is_listed_and_none_hidden_without_the_script(site, page):
    lines = lines_of(page)
    assert {x["href"] for x in lines} == {p.parent.relative_to(site).as_posix() for p in site.glob("saying/*/index.html")}
    assert '<div id="filter" class="filter" hidden>' in page
    assert not re.search(r"<li[^>]* hidden", page)
    assert (site / "filter.js").is_file()
    assert "<form" not in page and "style=" not in page


def test_a_line_carries_what_it_can_be_filtered_on(page):
    line = next(x for x in lines_of(page) if x["href"] == f"saying/{KYNDELSMASS}")
    assert line["data"]["d"] == "0202"
    assert line["data"]["l"] == "sv"
    assert number(page, "n", "Kyndelsmäss") in line["data"]["n"].split()
    assert set(line["data"]["t"].split()) <= set(options(page, "t"))
    assert line["data"]["k"]


def test_a_weekday_is_no_choice_and_no_sayings_give_no_panel(small_graph):
    loaded = load(small_graph, small_graph / "shapes")
    s = site_module.Site(loaded, site_module.Config(loaded.base, "x@example.org"))
    saying = next(x for x in s.sayings if str(x).endswith(f"saying/{KYNDELSMASS}"))
    s.g.set((saying, s.v.dayName, Literal("Fredag", lang="sv")))
    panel, lines = s.filtered_sayings()
    assert "Fredag" not in options(panel, "n").values()
    line = next(x for x in lines_of(lines) if x["href"] == f"saying/{KYNDELSMASS}")
    assert "n" not in line["data"]
    s.sayings = []
    assert s.filtered_sayings() == ("", "")


def test_a_translation_shows_under_its_wording(page):
    lines = lines_of(page)
    assert any(x["data"]["l"] != "sv" and x["translation"] for x in lines)
    assert not any(x["translation"] for x in lines if x["data"]["l"] == "sv")


def test_the_choices_are_swedish(page):
    assert set(options(page, "t").values()) <= set(site_module.TOPIC_LABELS.values())
    assert options(page, "m")["02"] == "februari"
    assert "svenska" in options(page, "l").values()


def test_every_topic_of_the_importer_has_a_swedish_name():
    from vaderlore.import_sayings import TOPICS
    assert set(TOPICS.values()) <= set(site_module.TOPIC_LABELS)


# A page with the panel and the list, then the actions of a visitor: after each, which
# lines show and what the count says.
RUNNER = """
const [lines, script, actions] = JSON.parse(require("fs").readFileSync(0, "utf8"));
const items = lines.map(x => ({dataset: x.data, firstElementChild: {textContent: x.text}, hidden: false,
  querySelector: () => x.translation ? {textContent: x.translation} : null}));
const boxes = Array.from({length: 20}, (_, i) => ({value: String(i), checked: false}));
const on = target => Object.assign(target, {on: {}, addEventListener(type, f) { this.on[type] = f; }});
const fields = {};
for (const key of ["q", "w", "m", "d", "n", "k", "l", "clear", "count"])
  fields["filter-" + key] = on({value: "", textContent: ""});
const panel = on({hidden: true, querySelectorAll: () => boxes});
const events = {hidden: false};
global.document = {getElementById: id => ({filter: panel, sayings: {children: items}, events, ...fields})[id]};
global.window = on({});
eval(script);
const state = () => ({shown: items.flatMap((x, i) => x.hidden ? [] : [i]),
                      count: fields["filter-count"].textContent, panel: !panel.hidden,
                      checked: boxes.filter(b => b.checked).length, events: !events.hidden});
const out = [state()];
for (const a of actions) {
  if (a.clear) fields["filter-clear"].on.click();
  else {
    for (const t of a.topics || []) boxes[Number(t)].checked = true;
    for (const [key, value] of Object.entries(a.set || {})) fields["filter-" + key].value = value;
    if (a.pageshow) window.on.pageshow(); else panel.on.input();
  }
  out.push(state());
}
console.log(JSON.stringify(out));
"""


def run(lines: list[dict], actions: list[dict]) -> list[dict]:
    script = site_module.FILTER_FILE.read_text(encoding="utf-8")
    done = subprocess.run(["node", "-e", RUNNER], input=json.dumps([lines, script, actions]),
                          capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(done.stdout)


node = pytest.mark.skipif(shutil.which("node") is None, reason="Node is not installed")


def line(text: str, translation: str = "", **data: str) -> dict:
    return {"text": text, "translation": translation, "data": data}


LINES = [
    line("Regn i februari", t="0", d="0214", l="sv", k="1 2", n="3"),
    line("Vind i februari", t="1", d="0202", l="sv", k="1"),
    line("Snö i mars", t="2", d="0302", l="sv", k="2"),
    line("April showers", t="0", l="en", k="3", translation="Aprilregn ger majblommor"),
]


@node
def test_no_choice_shows_all_and_the_panel():  # F1
    [start] = run(LINES, [])
    assert start["shown"] == [0, 1, 2, 3] and start["panel"]
    assert start["count"] == "Visar 4 av 4 ordspråk."


@node
def test_events_show_only_when_no_filter_is_on():
    start, *after = run(LINES, [{"set": {"q": "regn"}}, {"set": {"q": "finns inte"}}, {"clear": True},
                                {"set": {"m": "02"}}])
    assert start["events"]
    assert [x["events"] for x in after] == [False, False, True, False]


@node
def test_any_chosen_topic_and_every_other_filter():  # F2
    _, two, month, day, source = run(LINES, [{"topics": ["0", "1"]}, {"set": {"m": "02"}},
                                             {"set": {"d": "02"}}, {"set": {"d": "", "k": "2", "n": "3"}}])
    assert two["shown"] == [0, 1, 3]
    assert month["shown"] == [0, 1] and month["count"] == "Visar 2 av 4 ordspråk."
    assert day["shown"] == [1]
    assert source["shown"] == [0]


@node
def test_no_match_then_clear():  # F3, F4
    _, none, cleared = run(LINES, [{"topics": ["2"], "set": {"l": "en"}}, {"clear": True}])
    assert none["shown"] == [] and none["count"] == "Inga ordspråk matchar."
    assert cleared["shown"] == [0, 1, 2, 3] and cleared["checked"] == 0


@node
def test_restored_choices_apply_when_the_page_shows_again():  # F5
    _, back = run(LINES, [{"set": {"m": "03"}, "pageshow": True}])
    assert back["shown"] == [2]


@node
def test_free_text_in_wording_and_translation_in_any_case():  # F7
    _, found, swedish = run(LINES, [{"set": {"q": " REGN "}}, {"set": {"q": "SNÖ"}}])
    assert found["shown"] == [0, 3]
    assert swedish["shown"] == [2]


@node
def test_the_script_filters_the_built_page(page):
    lines = lines_of(page)
    topic = lines[0]["data"]["t"].split()[0]
    _, chosen = run(lines, [{"topics": [topic], "set": {"m": "02"}}])
    expected = [i for i, x in enumerate(lines)
                if topic in x["data"]["t"].split() and x["data"].get("d", "").startswith("02")]
    assert chosen["shown"] == expected


@node
def test_search_can_ask_for_a_whole_word_or_the_start_of_one():
    lines = [line("Ringar kring månen", l="sv"), line("Käringar i mars", l="sv"),
             line("Ringarna syns", l="sv"), line("En ring, sedan regn.", l="sv")]
    _, anywhere, word, start, ring = run(lines, [
        {"set": {"q": "ringar"}}, {"set": {"w": "word"}}, {"set": {"w": "start"}},
        {"set": {"q": "ring", "w": "word"}}])
    assert anywhere["shown"] == [0, 1, 2]
    assert word["shown"] == [0]
    assert start["shown"] == [0, 2]
    assert ring["shown"] == [3]
