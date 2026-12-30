"""Tests for the static year schedule (story 7.2): one per I/O matrix row, and the
acceptance criteria. Gemini is always faked; the real graph is only read."""

import json
import threading
import urllib.error
import urllib.request
from datetime import date
from http.server import ThreadingHTTPServer

import pytest
import rdflib
from pyshacl import validate
from rdflib import RDF, Graph, Literal, URIRef

from vaderlore import schedule
from vaderlore.check import schedule_problems
from vaderlore.graph import GRAPH_DIR, PLACEHOLDER_BASE, vocab
from vaderlore.schedule import (
    Event, Project, Review, Saying, StoreError, build_candidates, easter, events_for, items_for, ordered,
    pools, read_events, read_sayings, store, turtle_for, used_groups,
)

ROWS = Project().rows


@pytest.fixture(scope="module")
def data(real_graph):
    return real_graph, read_sayings(real_graph, GRAPH_DIR, ROWS), read_events(real_graph)


@pytest.fixture(scope="module")
def proposal(data):
    _, sayings, events = data
    return build_candidates(sayings, events, 2027)


@pytest.fixture
def project(data, proposal, tmp_path):
    """The real sayings and candidates; everything written goes to a temporary directory."""
    project = Project(2027, graph_dir=tmp_path / "graph", work=tmp_path / "work", _data=data)
    project.graph_dir.mkdir()
    schedule.write_json(project.work / "candidates.json", proposal)
    return project


def saying(sid, **kwargs) -> Saying:
    values = dict(id=sid, lang="sv", text=f"Ordspråket {sid} om vädret", swedish=f"Ordspråket {sid} om vädret",
                  calendar=None, feasts=(), observable=True, groups=frozenset([f"saying:{sid}"]))
    return Saying(**{**values, **kwargs})


def first(proposal, data, on):
    candidate = proposal[on]["sayings"][0]
    return candidate, data[1][candidate["id"]]


# --- FR-CNT-10: day fit ------------------------------------------------------------------


@pytest.mark.parametrize("on, calendar", [("2027-02-02", (2, 2)), ("2027-07-27", (7, 27))])
def test_the_day_saying_comes_first(proposal, data, on, calendar):
    candidate, chosen = first(proposal, data, on)
    assert (candidate["fit"], chosen.calendar, chosen.lang) == ("day", calendar, "sv")


def test_a_day_without_its_own_saying_takes_a_near_one(proposal, data):
    candidate, chosen = first(proposal, data, "2027-12-16")
    assert candidate["fit"] == "near" and 1 <= candidate["distance"] <= 3
    assert chosen.calendar[0] == 12


def test_without_a_near_day_the_month_then_the_season_then_an_undated_sign():
    sayings = {s.id: s for s in (
        saying("month", precision="month", month=5), saying("season", precision="season", season="spring"),
        saying("sign"), saying("statement", observable=False))}
    may = pools(sayings, 2027)[date(2027, 5, 1)]
    assert [may[step] for step in ("day", "near", "month", "season", "any")] == [
        [], [], [(0, "month")], [(0, "season")], [(0, "sign")]]
    found = build_candidates(sayings, {}, 2027, per_day=1)
    used = {c["id"]: (on, c["fit"]) for on, day in found.items() for c in day["sayings"]}
    assert used == {"month": ("2027-05-01", "month"), "season": ("2027-03-01", "season"), "sign": ("2027-01-01", "any")}


def test_an_exact_day_goes_before_a_nearby_swedish_one_and_then_swedish_first():
    sayings = {s.id: s for s in (
        saying("pl", lang="pl", calendar=(6, 10)), saying("da", lang="da", calendar=(6, 10)),
        saying("sv-near", calendar=(6, 11)))}
    tenth = pools(sayings, 2027)[date(2027, 6, 10)]
    assert (tenth["day"], tenth["near"]) == ([(0, "da"), (0, "pl")], [(1, "sv-near")])
    sayings["sv"] = saying("sv", calendar=(6, 10))
    assert [sid for _, sid in pools(sayings, 2027)[date(2027, 6, 10)]["day"]] == ["sv", "da", "pl"]
    assert build_candidates(sayings, {}, 2027)["2027-06-10"]["sayings"][0]["id"] == "sv"


def test_a_movable_feast_falls_on_its_date(proposal, data):
    assert easter(2027) == date(2027, 3, 28)
    candidate, chosen = first(proposal, data, "2027-03-28")
    assert candidate["fit"] == "day" and "Påskdagen" in chosen.feasts


def test_a_variant_group_is_proposed_once_among_all_candidates(proposal, data):
    groups = [g for day in proposal.values() for c in day["sayings"] for g in data[1][c["id"]].groups]
    assert len(groups) == len(set(groups))
    assert len(proposal) == 365 and all(day["sayings"] for day in proposal.values())


def test_two_sayings_of_one_motif_give_one_in_the_year():
    shared = frozenset(["regn"])
    sayings = {s.id: s for s in (
        saying("a", calendar=(5, 1), groups=shared), saying("b", calendar=(9, 1), groups=shared))}
    found = build_candidates(sayings, {}, 2027)
    assert sum(len(day["sayings"]) for day in found.values()) == 1


def test_a_later_year_skips_the_groups_of_earlier_years(real_graph, data):
    v, base = vocab(real_graph.base), real_graph.base
    kyndelsmass = next(s for s in data[1].values() if s.calendar == (2, 2) and s.lang == "sv")
    graph = Graph()
    slot = URIRef(base + "schedule/2027-02-02")
    graph.add((slot, RDF.type, v.ScheduleSlot))
    graph.add((slot, v.scheduledOn, Literal("2027-02-02", datatype=rdflib.XSD.date)))
    graph.add((slot, v.scheduledSaying, URIRef(base + "saying/" + kyndelsmass.id)))
    loaded = type(real_graph)(data=graph, shapes=Graph(), base=base)
    used = used_groups(loaded, data[1], 2028)
    assert used == kyndelsmass.groups and used_groups(loaded, data[1], 2027) == set()
    found = build_candidates(data[1], data[2], 2028, used, per_day=1)
    assert not any(data[1][c["id"]].groups & used for day in found.values() for c in day["sayings"])


# --- FR-WEB-02: the history item ---------------------------------------------------------


def test_day_event_before_month_before_season():
    events = {e.id: e for e in (
        Event("season", "s", "season", 1601, season="summer"), Event("day", "d", "day", 1900, 7, 1),
        Event("month", "m", "month", 1800, 7))}
    assert [eid for _, eid in events_for(events, date(2027, 7, 1))] == ["day", "month", "season"]
    assert events_for(events, date(2027, 7, 2)) == []


def test_a_season_event_is_proposed_on_the_first_of_its_months(proposal):
    assert proposal["2027-07-01"]["events"] == ["1995-varmeboljan-i-chicago", "1601-finland-efter-huaynaputina", "1816-aret-utan-sommar", "1858-den-stora-stanken",
                                               "2018-torkan-och-skogsbranderna"]
    for on in ("2027-01-01", "2027-02-01", "2027-12-01"):
        # month events of January or February come before the winter seasons
        assert proposal[on]["events"][-2:] == ["1709-stora-frostvintern", "1779-1780-harda-vintern-i-nordamerika"]
    assert sum(bool(day["events"]) for day in proposal.values()) == 50  # each day event, and the firsts of the months and seasons


# --- ranking by Gemini (faked) -----------------------------------------------------------


def fake_gemini(body):
    """Reverses every day's candidates and finds the first one unfit."""
    days = []
    for block in body["contents"][0]["parts"][0]["text"].split("\n\n"):
        lines = block.splitlines()
        numbers = list(range(len(lines) - 1, 0, -1))
        days.append({"date": lines[0].split()[1], "order": numbers, "unfit": [1]})
    answer = json.dumps({"days": days})
    return {"candidates": [{"content": {"parts": [{"text": answer}]}}],
            "usageMetadata": {"promptTokenCount": 100, "candidatesTokenCount": 10, "thoughtsTokenCount": 5}}


def test_ranking_is_saved_and_reused(project):
    calls = []

    def ask(body):
        calls.append(body)
        return fake_gemini(body)

    tokens = schedule.rank(project, 2, ask=ask)
    assert (tokens["days"], tokens["input"], tokens["output"], tokens["unranked"]) == (28, 400, 60, [])
    assert schedule.rank(project, 2, ask=ask) == tokens and len(calls) == 4
    review = Review(project)
    candidates = review.candidates["2027-02-02"]["sayings"]
    options = review.options("2027-02-02")
    assert options[-1]["id"] == candidates[0]["id"]  # unfit goes last
    assert options[0]["fit"] == "day" and review.sayings[options[0]["id"]].lang == "sv"  # the rules stand


def test_gemini_is_told_the_own_day_of_a_borrowed_saying():
    sayings = {s.id: s for s in (saying("rasken", calendar=(2, 15)), saying("sign"))}
    candidates = [{"id": "rasken", "fit": "near", "distance": 3}, {"id": "sign", "fit": "any", "distance": 0}]
    lines = schedule.day_prompt("2027-02-18", candidates, sayings).splitlines()
    assert lines[1].endswith("(hör till 15 februari, Sigfrid)") and "hör till" not in lines[2]


def test_gemini_orders_only_among_equals():
    sayings = {s.id: s for s in (saying("a"), saying("b"), saying("de", lang="de"))}
    candidates = [{"id": i, "fit": "any", "distance": 0} for i in ("a", "b", "de")]
    ranked = ordered(candidates, sayings, {"order": ["de", "b", "a"], "unfit": []})
    assert [c["id"] for c in ranked] == ["b", "a", "de"]


# --- approving and storing ---------------------------------------------------------------


def approve_all(project) -> Review:
    review = Review(project)
    for month in range(1, 13):
        review.approve_month(month)
    return review


def test_undecided_days_store_nothing_and_are_listed(project, monkeypatch, capsys):
    Review(project).approve_month(1)
    with pytest.raises(StoreError, match=r"334 undecided day\(s\).*2027-02-01.*2027-12-31"):
        store(project)
    monkeypatch.setattr(schedule, "Project", lambda year: project)
    assert schedule.main(["store"]) == 1
    assert "2027-02-01" in capsys.readouterr().out
    assert not (project.graph_dir / "schedule").exists()


def test_the_approved_year_is_stored_with_one_approved_slot_per_date(project, real_graph):
    review = approve_all(project)
    assert len(review.decisions) == 365
    path = store(project)
    assert path == project.graph_dir / "schedule" / "2027.ttl"
    base, v = PLACEHOLDER_BASE, vocab(PLACEHOLDER_BASE)
    stored = Graph().parse(path)
    slots = set(stored.subjects(RDF.type, v.ScheduleSlot))
    assert len(slots) == 365
    assert {str(o) for o in stored.objects(None, v.scheduledOn)} == set(review.candidates)
    assert set(stored.objects(None, v.approvedBy)) == {URIRef(base + "agent/susanne")}

    # INV-1: every scheduled saying and event is a declared node, and the slots pass the shapes.
    rebased = Graph().parse(data=turtle_for(project).replace(base, real_graph.base), format="turtle")
    for predicate in (vocab(real_graph.base).scheduledSaying, vocab(real_graph.base).scheduledEvent,
                      vocab(real_graph.base).approvedBy):
        for node in set(rebased.objects(None, predicate)):
            types = list(real_graph.data.objects(node, RDF.type))
            assert types, node
            for kind in types:
                rebased.add((node, RDF.type, kind))
    slots = list(rebased.subjects(RDF.type, vocab(real_graph.base).ScheduleSlot))
    conforms, _, report = validate(rebased, shacl_graph=real_graph.shapes, inference="none", focus_nodes=slots)
    assert conforms, report
    combined = rebased + Graph()
    for s, p, o in real_graph.data.triples((None, vocab(real_graph.base).hasMotif, None)):
        combined.add((s, p, o))
    assert schedule_problems(combined, real_graph.base) == []


def test_an_unapproved_slot_fails_the_shape(real_graph):
    v, base = vocab(real_graph.base), real_graph.base
    slot, chosen = URIRef(base + "schedule/2027-01-01"), URIRef(base + "saying/x")
    graph = Graph()
    graph.add((slot, RDF.type, v.ScheduleSlot))
    graph.add((slot, v.scheduledOn, Literal("2027-01-01", datatype=rdflib.XSD.date)))
    graph.add((slot, v.scheduledSaying, chosen))
    graph.add((chosen, RDF.type, v.Saying))
    graph.add((slot, v.slotFit, Literal("any", datatype=rdflib.XSD.token)))
    conforms, results, _ = validate(graph, shacl_graph=real_graph.shapes, inference="none", focus_nodes=[slot])
    assert not conforms
    assert any(o == v.approvedBy for o in results.objects(None, URIRef("http://www.w3.org/ns/shacl#resultPath")))


def test_a_month_can_be_stored_alone_and_the_next_one_keeps_it(project):
    review = Review(project)
    review.approve_month(1)
    assert store(project, 1).read_text(encoding="utf-8").count("a :ScheduleSlot") == 31
    with pytest.raises(StoreError, match=r"28 undecided day\(s\)"):
        store(project, 2)
    review = Review(project)
    review.approve_month(2)
    assert store(project, 2).read_text(encoding="utf-8").count("a :ScheduleSlot") == 59


def test_check_names_both_slots_of_a_repeated_group_and_the_missing_dates():
    v, base = vocab(PLACEHOLDER_BASE), PLACEHOLDER_BASE
    graph = Graph()
    motif = URIRef(base + "motif/regn")
    for on, sid in (("2027-01-01", "a"), ("2027-01-02", "b")):
        slot, chosen = URIRef(f"{base}schedule/{on}"), URIRef(f"{base}saying/{sid}")
        graph.add((slot, RDF.type, v.ScheduleSlot))
        graph.add((slot, v.scheduledOn, Literal(on, datatype=rdflib.XSD.date)))
        graph.add((slot, v.scheduledSaying, chosen))
        graph.add((chosen, v.hasMotif, motif))
    problems = {p.rule: p.message for p in schedule_problems(graph, base)}
    assert "2027-01-01" in problems["schedule-group"] and "2027-01-02" in problems["schedule-group"]
    assert problems["schedule-days"].startswith("29 date(s)")


def test_replacing_with_a_used_group_warns_names_the_day_and_is_refused_at_store(project):
    review = approve_all(project)
    other = review.decisions["2027-02-02"]["saying"]
    assert review.decide("2027-03-01", other, None) == ["2027-02-02"]
    assert review.month(3)["days"][0]["clashes"] == ["2027-02-02"]
    hit = next(h for h in review.search(review.sayings[other].text, "2027-03-02") if h["id"] == other)
    assert "2027-02-02" in hit["clashes"]
    with pytest.raises(StoreError, match="2027-02-02 and 2027-03-01"):
        store(project)


def test_a_saying_is_found_by_the_code_the_page_shows(project):
    review = Review(project)
    wanted = review.options("2027-02-18")[0]["id"]
    code = schedule.short_id(wanted)
    assert len(code) == 6 and review.describe(wanted, "2027-02-18")["code"] == code
    for query in (code, f"#{code}", wanted):
        assert wanted in [h["id"] for h in review.search(query, "2027-01-05")]
    assert schedule.short_id("the-sky-is-red-matt-16") == "the-sky-is-red-matt-16"


def test_a_removed_saying_leaves_its_day_undecided_and_is_not_ranked(project):
    review = Review(project)
    review.decide("2027-02-03", review.options("2027-02-03")[0]["id"], None)
    decisions = schedule.read_json(review.path)
    decisions["2027-02-03"]["saying"] = "removed-since"
    schedule.write_json(review.path, decisions)
    candidates = schedule.read_json(project.work / "candidates.json")
    candidates["2027-02-03"]["sayings"].append({"id": "removed-since", "fit": "any", "distance": 0})
    schedule.write_json(project.work / "candidates.json", candidates)
    reopened = Review(project)
    assert "2027-02-03" not in reopened.decisions and not reopened.month(2)["days"][2]["approved"]
    assert schedule.rank(project, 2, ask=fake_gemini)["unranked"] == []


def test_decisions_remain_after_the_page_is_reopened(project):
    review = Review(project)
    chosen = review.options("2027-04-05")[1]["id"]
    review.decide("2027-04-05", chosen, None)
    reopened = Review(project)
    assert reopened.current("2027-04-05") == (chosen, None)
    assert reopened.month(4)["days"][4]["approved"]
    reopened.undo("2027-04-05")
    assert "2027-04-05" not in Review(project).decisions


def test_the_page_serves_and_saves_on_this_machine_only(project):
    server = ThreadingHTTPServer(("127.0.0.1", 0), schedule.handler_for(Review(project)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}"

    def get(path, body=None, headers={}):
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(url + path, data=data, headers={"Content-Type": "application/json", **headers})
        with urllib.request.urlopen(request) as response:
            return response.read().decode("utf-8")

    try:
        assert "Årsschemat" in get("/")
        day = json.loads(get("/data?month=2"))["days"][1]
        assert day["date"] == "2027-02-02" and len(day["options"]) == 5
        get("/decide", {"date": day["date"], "saying": day["options"][1]["id"], "event": None})
        assert json.loads(get("/data?month=2"))["days"][1]["approved"]
        for headers in ({"Host": "example.com"}, {"Content-Type": "text/plain"}):
            with pytest.raises(urllib.error.HTTPError, match="403"):
                get("/approve-month", {"month": 3}, headers)
        assert len(Review(project).decisions) == 1
    finally:
        server.shutdown()
        server.server_close()


# --- the lookup --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def with_slots(real_graph):
    """The real graph's sayings and two stored slots."""
    v, base = vocab(real_graph.base), real_graph.base
    graph = Graph()
    for triple in real_graph.data:
        graph.add(triple)
    sayings = sorted(graph.subjects(RDF.type, v.Saying))[:2]
    for on, chosen in zip(("2027-05-01", "2027-05-02"), sayings):
        slot = URIRef(f"{base}schedule/{on}")
        graph.add((slot, v.scheduledOn, Literal(on, datatype=rdflib.XSD.date)))
        graph.add((slot, v.scheduledSaying, chosen))
    return graph, sayings


def test_the_lookup_gives_that_dates_items_only(real_graph, with_slots):
    graph, sayings = with_slots
    found = items_for(graph, date(2027, 5, 2), real_graph.base)
    assert (found.saying, found.event, found.scheduled) == (sayings[1], None, True)


def test_an_unscheduled_day_has_a_fallback_fixed_by_the_date(real_graph, with_slots):
    graph, _ = with_slots
    v = vocab(real_graph.base)
    found = items_for(graph, date(2028, 3, 3), real_graph.base)
    assert found == items_for(graph, date(2028, 3, 3), real_graph.base) and not found.scheduled
    assert str(graph.value(found.saying, v.observable)) == "true"
    assert graph.value(found.saying, v.calendarDay) is None
    assert graph.value(found.saying, v.hasText).language == "sv"
    assert found.saying != items_for(graph, date(2028, 3, 4), real_graph.base).saying
