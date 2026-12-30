"""The start page: Dagens ordspråk, the reveal and the history item (story 7.3)."""

import json
import re
import shutil
import subprocess
from datetime import date

import pytest
from rdflib import URIRef

from vaderlore import site as site_module
from vaderlore.graph import LoadedGraph, verdicts_of, vocab
from vaderlore.schedule import fallback_number, fallback_sayings, items_for, plain_and_undated

from conftest import RED_SKY


@pytest.fixture(scope="module")
def site_of(real_graph: LoadedGraph):
    return site_module.Site(real_graph, site_module.Config(real_graph.base, "a@example.org"))


@pytest.fixture(scope="module")
def home(site_of) -> str:
    return site_of.home_page()


def block(home: str, day: str) -> str:
    return re.search(rf'<article class="daily" data-day="{day}" hidden>(.*?)</article>', home, re.S)[1]


def before_click(part: str) -> str:
    """The words a visitor sees before clicking: the block without the reveal."""
    return re.sub(r"<[^>]+>", " ", re.sub(r"<details.*?</details>", "", part, flags=re.S))


def test_a_stored_day_has_its_saying_guess_and_a_closed_reveal(real_graph, site_of, home):
    saying = items_for(real_graph.data, date(2027, 1, 1), real_graph.base).saying
    part = block(home, "2027-01-01")
    assert site_of.title_html(saying) in part
    assert "1 januari 2027" in part
    assert re.findall(r'<input type="radio" [^>]*autocomplete="off"> ([^<]+)</label>', part) == list(site_module.GUESSES)
    assert "<details class=\"reveal\">\n<summary>Visa svaret</summary>" in part and "<details open" not in part
    assert "<form" not in part


def test_every_stored_day_is_on_the_page_and_hidden(site_of, home):
    days = [on for on, _, _ in site_of.scheduled_days()]
    assert len(days) >= 31
    assert re.findall(r'data-day="([^"]+)" hidden>', home) == days


def test_an_untested_saying_says_so(real_graph, site_of, home):
    saying = items_for(real_graph.data, date(2027, 1, 3), real_graph.base).saying
    assert not verdicts_of(real_graph.data, saying, real_graph.base)
    part = block(home, "2027-01-03")
    assert site_module.UNTESTED in part and "Kan ej avgöras" not in part
    assert f'href="/{site_of.page_path(saying)}">Mer om ordspråket och källan' in part


def test_a_tested_saying_reveals_our_verdict_and_links_to_ordagrant(real_graph, site_of):
    saying = URIRef(f"{real_graph.base}saying/{RED_SKY}")
    v = vocab(real_graph.base)
    ours = [x for x in verdicts_of(real_graph.data, saying, real_graph.base) if site_of.is_ours(x)]
    answer = site_of.answer(saying)
    assert ours and f"Vår bedömning: {site_of.label(real_graph.data.value(ours[0], v.hasVerdictValue))}" in answer
    assert site_of.review_status(ours[0]) in answer and "källa:" not in answer
    assert f'href="/saying/{RED_SKY}#ordagrant"' in answer and site_module.UNTESTED not in answer
    assert 'id="ordagrant"' in site_of.claims(saying)


def test_without_our_verdict_each_external_one_has_its_source_and_trust(real_graph, site_of, monkeypatch):
    """Every assessed saying has our verdict today, so here none counts as ours."""
    monkeypatch.setattr(site_of, "is_ours", lambda verdict: False)
    saying = URIRef(f"{real_graph.base}saying/{RED_SKY}")
    verdicts = verdicts_of(real_graph.data, saying, real_graph.base)
    tiered = [x for x in verdicts if real_graph.data.value(x, vocab(real_graph.base).hasTier)]
    answer = site_of.answer(saying)
    assert tiered and answer.count("Källans trovärdighet") == len(tiered)
    assert answer.count("källa:") >= len(tiered)
    # each external verdict is followed by its source and licence (INV-2)
    for part in answer.split("</strong> – källa: ")[1:]:
        assert "<cite>" in part and "<dt>Licens</dt><dd><a " in part


def test_our_comment_is_shown_with_the_saying(real_graph, site_of):
    v = vocab(real_graph.base)
    saying, comment = sorted((s, str(c)) for s, c in real_graph.data.subject_objects(v.hasSayingComment))[0]
    assert f'<p class="comment">{site_module.e(comment)}</p>' in site_of.daily_saying(saying, "x")


def test_the_history_item_has_its_date_at_its_precision(home):
    assert "8 januari 2005" in block(home, "2027-01-08")
    assert "vintern 1708–1709" in block(home, "2027-01-01")
    assert "Väderhistoria" not in block(home, "2027-01-02")


def test_every_daily_block_credits_its_texts_behind_a_click(home):
    """Source and licence in every reveal and on every history item (NFR-LIC-01, story 8.2)."""
    for part in re.findall(r'<article class="daily"[^>]*>(.*?)</article>', home, re.S):
        saying, _, history = part.partition('<div class="history">')
        reveal = saying.partition('<details class="reveal">')[2]
        assert "<cite>" in reveal and "<dt>Licens för texten</dt>" in reveal
        assert "<cite>" not in before_click(part)
        if history:
            assert "<cite>" in history and "<dt>Licens</dt><dd><a " in history


def test_a_verdict_via_the_motif_lists_its_source_with_licence(site_of):
    # INV-2 for the verdicts reached through a motif (stories 4.6 and 8.2)
    for saying in site_of.sayings:
        if not verdicts_of(site_of.g, saying, site_of.base) and "källa:" in (shown := site_of.via_motif(saying)):
            sources = shown.split("Källor till bedömningarna:", 1)[1]
            assert "<cite>" in sources and "<dt>Licens</dt><dd><a " in sources
            return
    pytest.fail("no saying shows an external verdict through its motif")


def test_each_daily_item_is_bite_sized_before_a_click(home):
    for part in re.findall(r'<article class="daily"[^>]*>(.*?)</article>', home, re.S):
        for item in part.split('<div class="history">'):
            assert len(before_click(item).split()) <= 120, before_click(item)


def test_the_fallback_is_plain_undated_and_the_same_as_the_lookups(real_graph, site_of, home):
    pool = fallback_sayings(real_graph.data, real_graph.base)
    assert len(pool) == 90 and re.findall(r'data-fallback="(\d+)"', home) == [str(n) for n in range(90)]
    v = vocab(real_graph.base)
    parts = re.findall(r'data-fallback="\d+" hidden>(.*?)</article>', home, re.S)
    for on in (date(2026, 12, 27), date(2027, 5, 3)):
        found = items_for(real_graph.data, on, real_graph.base)
        assert not found.scheduled and found.event is None
        assert found.saying == pool[fallback_number(on, len(pool))]
        assert site_of.title_html(found.saying) in parts[fallback_number(on, len(pool))]
    assert all('<div class="history">' not in p for p in parts)
    for saying in pool:
        assert any(plain_and_undated(str(t)) for t in real_graph.data.objects(saying, v.hasText))


@pytest.mark.parametrize("wording", [
    "Mörka nätter i augusti ge våt höst.", "Sådant väder som det var då, blir det på juldagen.",
    "Regn på Sjusovaredagen ger sju veckors regn.", "om de gå mot öster", "Om det regnar denna dag, blir det vått.",
    "Men regnar det, blir det vått länge.",
    "Vid midvintern blir det kallt.", "Om det regnar i senhösten, blir det vått.", "Kvinnfolksvecka plär vara våt.",
    "Nästan allt arbete ansågs fördelaktigast i nyet.",
    "Det var en känd sak, att det blir regn.", "När det blåser, brukar hon visa sig.",
])
def test_a_dated_or_loose_wording_is_no_fallback(wording):
    assert not plain_and_undated(wording)


def test_without_scripts_the_page_points_to_the_list(home):
    note = re.search(r"<noscript>(.*?)</noscript>", home, re.S)[1]
    assert 'href="/alla"' in note
    assert all(" hidden>" in tag for tag in re.findall(r"<article[^>]*>", home))


def test_the_script_stores_and_sends_nothing():
    script = site_module.SCRIPT_FILE.read_text(encoding="utf-8")
    for name in ("fetch", "XMLHttpRequest", "sendBeacon", "WebSocket", "Storage", "cookie", "indexedDB",
                 "location", "Image"):
        assert name not in script.split('"use strict";')[1], name


# A document with the start page's blocks, and a clock fixed at local noon of one date.
RUNNER = """
const [y, m, d, days, spare, script] = JSON.parse(require("fs").readFileSync(0, "utf8"));
const blocks = days.map(x => ({day: x, hidden: true})).concat(
  Array.from({length: spare}, (_, i) => ({spare: i, hidden: true})),
  days.map(x => ({diary: x.slice(5), hidden: true})), [{diary: "12-27", hidden: true}, {diary: "03-03", hidden: true},
  {diary: "03-28", hidden: true}]);
const Real = Date;
global.Date = class extends Real { constructor(...a) { super(...(a.length ? a : [y, m - 1, d, 12])); } };
global.Date.UTC = Real.UTC;
global.document = {
  querySelector: s => blocks.find(b => s === `[data-day="${b.day}"]` || s === `[data-diary="${b.diary}"]`) || null,
  querySelectorAll: () => blocks.filter(b => b.spare !== undefined),
};
eval(script);
console.log(JSON.stringify(blocks.filter(b => !b.hidden)));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="Node is not installed")
@pytest.mark.parametrize("on", [date(2027, 1, 1), date(2027, 1, 8), date(2026, 12, 27), date(2027, 3, 3),
                                date(2027, 3, 28)])
def test_the_script_shows_the_block_of_the_date_only(on):
    days = [f"2027-01-{n:02d}" for n in range(1, 32)]
    script = site_module.SCRIPT_FILE.read_text(encoding="utf-8")
    run = subprocess.run(["node", "-e", RUNNER], input=json.dumps([on.year, on.month, on.day, days, 90, script]),
                         capture_output=True, text=True, check=True)
    shown = json.loads(run.stdout)
    assert shown.pop() == {"diary": f"{on:%m-%d}", "hidden": False}
    if on.isoformat() in days:
        assert shown == [{"day": on.isoformat(), "hidden": False}]
    else:
        assert shown == [{"spare": fallback_number(on, 90), "hidden": False}]
