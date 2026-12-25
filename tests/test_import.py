"""Tests for the importer of Swedish sayings (story 3.1): the I/O matrix rows on the real
spike 6 input, plus resolution rules, determinism and the generated-file guard.

Story 3.4 appended rows to ``sayings.jsonl`` (ids above ``a18410``) and kept every stored
row. The 3.1 count tests read only the stored rows (``result_31``), so they still test
story 3.1 unchanged; the 3.4 test checks the full file."""

import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, URIRef

from vaderlore.check import check_graph
from vaderlore.daynames import DAY_NAMES, day_name, movable_feast
from vaderlore.graph import GRAPH_DIR, PLACEHOLDER_BASE, load, vocab
from vaderlore.import_sayings import (
    CNE, DEFAULT_INPUT, GENERATED, read_rows, resolve, run, saying_id, saying_turtle, write,
)

V = vocab(PLACEHOLDER_BASE)
SV_DIR = GRAPH_DIR / "sayings" / "sv"
SJUSOVARE_UID = "u03714"
LAST_31_ROW = 18410  # the highest row id of story 3.1's input (a18410)


def rows_31(rows):
    return [r for r in rows if int(r["id"][1:]) <= LAST_31_ROW]


@pytest.fixture(scope="module")
def result():
    return resolve(read_rows(DEFAULT_INPUT))


@pytest.fixture(scope="module")
def result_31():
    """The import of story 3.1's rows only (the stored rows before story 3.4 appended)."""
    return resolve(rows_31(read_rows(DEFAULT_INPUT)))


def by_uid(result, uid):
    return next(s for s in result.sayings if s.unique_id == uid)


def row(**kw):
    base = {"source": "hildebrandsson-1883", "page": 111, "label": "5", "record": "", "place": "",
            "year": None, "text": "Text.", "lang": "sv", "theme": "rain", "feast": "", "month": None,
            "day": None, "season": "", "precision": "none", "observable": True, "figurative": False,
            "strand": "saying", "excluded": "", "id": "a00001", "unique_id": "u00001", "text_norm": "Text."}
    base.update(kw)
    return base


# --- FR-CNT-05 / FR-CNT-07: the Sjusovare saying --------------------------------------------

def test_sjusovare_is_one_saying_with_81_attestations(result_31):
    s = by_uid(result_31, SJUSOVARE_UID)
    assert len(s.attestations) == 81
    assert s.month_day == (7, 27) and s.day_name == "Sjusovaredagen"  # majority: 80 of 81 dated
    assert s.testability == "historical-data"
    for a in s.attestations:
        assert a.source and a.locator and isinstance(a.year, int)


def test_sjusovare_file_in_the_graph(result):
    s = by_uid(result, SJUSOVARE_UID)
    g = Graph().parse(SV_DIR / f"{s.id}.ttl", format="turtle")
    node = URIRef(PLACEHOLDER_BASE + f"saying/{s.id}")
    assert g.value(node, V.dayName) == Literal("Sjusovaredagen", lang="sv")
    assert str(g.value(node, V.calendarDay)) == "--07-27"
    atts = list(g.subjects(V.attests, node))
    assert len(atts) == len(s.attestations) >= 81  # 81 in story 3.1, more after story 3.4
    for att in atts:
        assert g.value(att, V.hasSource) is not None
        assert g.value(att, V.locator) is not None
        assert g.value(att, V.attestedDate) is not None
        assert g.value(att, V.originalText).language == "sv"  # FR-CNT-01


# --- FR-CNT-05: page image -----------------------------------------------------------------

def test_book_attestation_with_a_page_image_has_a_scan(result):
    s = by_uid(result, SJUSOVARE_UID)
    hild = [a for a in s.attestations if a.source == "hildebrandsson-1883"]
    assert hild and all(a.scan and a.scan.startswith("https://iiif.archive.org/") for a in hild)
    assert "s. 47 (bild 153)" in {a.locator for a in hild}


def test_attestation_without_a_page_image_has_no_scan(result):
    s = by_uid(result, SJUSOVARE_UID)
    records = [a for a in s.attestations if a.source != "hildebrandsson-1883"]
    assert records and all(a.scan is None for a in records)
    text = saying_turtle(s)
    assert text.count(":hasScan") == len(s.attestations) - len(records)


# --- NFR-LIC-04: rows from sources not cleared, and rows with no year ----------------------

def test_row_from_a_source_not_cleared_is_skipped_and_reported(result):
    assert [r["source"] for r in result.skipped_source] == ["aasen-1881"]
    assert all(a.source != "aasen-1881" for s in result.sayings for a in s.attestations)
    report = (SV_DIR / "import-report.md").read_text(encoding="utf-8")
    assert "a00052 (aasen-1881" in report


def test_folke_rows_with_no_year_are_kept_without_a_year_and_reported(result_31):
    """Plan change log (owner, 2026-12-25): a saying is never left out for lack of a date."""
    assert len(result_31.no_year) == 6
    assert {r["source"] for r in result_31.no_year} == {"isof-folke-weather"}
    kept = {r["id"] for r in result_31.no_year}
    atts = [a for s in result_31.sayings for a in s.attestations if a.row["id"] in kept]
    assert len(atts) == 6 and all(a.year is None for a in atts)
    saying = next(s for s in result_31.sayings if any(a.row["id"] in kept for a in s.attestations))
    text = saying_turtle(saying)
    assert ":attestedDate" not in text and ":locator" in text
    report = (SV_DIR / "import-report.md").read_text(encoding="utf-8")
    assert "record sls01648" in report


def test_counts(result_31):
    assert result_31.rows_taken == 3584
    assert len(result_31.sayings) == 2644  # 2,645 unique, less the 1 Aasen singleton
    assert sum(len(s.attestations) for s in result_31.sayings) == 3583


def test_appended_rows_keep_every_stored_saying_id(result, result_31):
    """Story 3.4: the full file imports with every 3.1 saying ID unchanged, and more sayings."""
    old = {s.unique_id: s.id for s in result_31.sayings}
    new = {s.unique_id: s.id for s in result.sayings}
    assert all(new.get(u) == sid for u, sid in old.items())
    assert len(result.sayings) > 2644
    # attestation IDs of the stored rows are unchanged too
    old_atts = {a.id for s in result_31.sayings for a in s.attestations}
    assert old_atts <= {a.id for s in result.sayings for a in s.attestations}
    # new rows from the Swedish pools of story 3.4 (Folke and Korp) are in the import
    added = {a.source for s in result.sayings for a in s.attestations if int(a.row["id"][1:]) > LAST_31_ROW}
    assert {"isof-folke-weather", "korp-fragelistor-weather"} <= added


# --- Licences (INV-2, plan change log 2026-12-25) -------------------------------------------

def test_licences_by_source(result):
    atts = {a.source: a for s in result.sayings for a in s.attestations}
    assert atts["hildebrandsson-1883"].licence == "https://creativecommons.org/publicdomain/mark/1.0/"
    assert atts["korp-fragelistor-weather"].licence == "https://creativecommons.org/licenses/by/4.0/"
    assert atts["isof-ifgh-forms"].licence is None
    folke = {a.licence for s in result.sayings for a in s.attestations if a.source == "isof-folke-weather"}
    assert folke == {None, "https://creativecommons.org/licenses/by/2.5/se/"}


def test_saying_whose_main_row_has_no_licence_gets_not_evaluated(result):
    for s in result.sayings:
        main = [a for a in s.attestations if a.source == s.source]
        assert s.licence
        if all(a.licence is None for a in main):
            assert s.licence == CNE


# --- Resolution rules ------------------------------------------------------------------------

def test_class_rule(tmp_path):
    rows = [
        row(id="a1", unique_id="u1", precision="month", month=5, observable=False),
        row(id="a2", unique_id="u2", precision="none", observable=True),
        row(id="a3", unique_id="u3", precision="none", observable=False),
        row(id="a4", unique_id="u4", precision="movable", feast="Påsk", observable=False),
    ]
    got = {s.unique_id: s.testability for s in resolve(rows, tmp_path).sayings}
    assert got == {"u1": "historical-data", "u2": "observation", "u3": "not-testable", "u4": "historical-data"}


def test_majority_and_ties(tmp_path):
    rows = [
        row(id="a1", unique_id="u1", text_norm="B", text="B", observable=False, precision="day", month=2, day=2, feast="Kyndelsmässa"),
        row(id="a2", unique_id="u1", text_norm="A", text="A", observable=True, precision="day", month=2, day=2, feast="Kyndelsmäss"),
        row(id="a3", unique_id="u1", text_norm="A", text="A", observable=True, precision="none"),
    ]
    (s,) = resolve(rows, tmp_path).sayings
    assert s.text == "A"  # two rows against one
    assert s.observable is True
    assert s.precision == "day" and s.month_day == (2, 2) and s.day_name == "Kyndelsmäss"  # the table, not the rows
    # a tie in the wording goes to the lowest row id; a tie in the flag to that row's flag
    rows = [row(id="a2", unique_id="u1", text_norm="B", observable=False), row(id="a1", unique_id="u1", text_norm="A", observable=True)]
    (s,) = resolve(rows, tmp_path).sayings
    assert s.text == "A" and s.observable is True


def test_figurative_and_other_languages_are_left_out(tmp_path):
    rows = [row(id="a1", unique_id="u1", figurative=True), row(id="a2", unique_id="u2", lang="no"),
            row(id="a3", unique_id="u3")]
    assert [s.unique_id for s in resolve(rows, tmp_path).sayings] == ["u3"]


def test_ids_are_stable():
    assert saying_id("Som vädret är sjusofvaredagen, blir det i 7 veckor.", "u03714") == \
        saying_id("Som vädret är sjusofvaredagen, blir det i 7 veckor.", "u03714")
    assert saying_id("Ä ö å", "u1").startswith("a-o-a-")


# --- Day names (FR-CNT-07) -------------------------------------------------------------------

def test_day_names():
    assert day_name(7, 27) == "Sjusovaredagen"
    assert day_name(2, 2) == "Kyndelsmäss"
    assert day_name(3, 22) == "Viktor"  # no märkesdag: the almanac's name of the day
    with pytest.raises(KeyError):
        day_name(5, 30)  # not in the table
    assert all(name and name[0].isupper() for name in DAY_NAMES.values())


def test_every_fixed_date_in_the_swedish_rows_has_a_day_name():
    rows = read_rows(DEFAULT_INPUT)
    def dates(rs):
        return {(r["month"], r["day"]) for r in rs if r.get("lang") == "sv" and r.get("month") and r.get("day")}
    assert len(dates(rows_31(rows))) == 122  # story 3.1
    assert dates(rows) <= set(DAY_NAMES)  # every date, also those story 3.4 added


def test_fixed_date_not_in_the_table_stops_the_import(tmp_path):
    with pytest.raises(KeyError, match="30 maj"):
        resolve([row(precision="day", month=5, day=30, feast="Something")], tmp_path)


def test_movable_feasts():
    assert movable_feast("Påskadagh") == "Påskdagen"
    assert movable_feast("Bönasöndag") == "Bönsöndagen"
    assert movable_feast("Jul (weekday)") == "Juldagen"
    assert movable_feast("Helge-lekame Dagh") == "Kristi lekamens dag"
    assert movable_feast("lördag") == "Lördag"
    assert movable_feast("Fredagen") == "Fredag"
    assert movable_feast("SÖNDAG") == "Söndag"
    assert movable_feast("Kråkenedan") is None
    for several in ("långfredagen; pingst", "Pingst/Pärsmäss", "Himmelsfärd, Larsmässa, Thome", "Påsk och pingst"):
        assert movable_feast(several) is None, several


def test_movable_saying_gets_its_feast_as_day_name_and_no_date(tmp_path):
    rows = [row(id="a1", unique_id="u1", precision="movable", feast="Påskadagh"),
            row(id="a2", unique_id="u1", precision="movable", feast="Påsk"),
            row(id="a3", unique_id="u1", precision="movable", feast="Pingst"),
            row(id="a4", unique_id="u2", precision="movable", feast="lördag")]
    a, b = resolve(rows, tmp_path).sayings
    assert (a.day_name, a.day_name_from, a.month_day) == ("Påskdagen", "movable", None)
    text = saying_turtle(a)
    assert ':dayName "Påskdagen"@sv' in text and ":calendarDay" not in text
    assert (b.day_name, b.day_name_from) == ("Lördag", "movable")


def test_movable_saying_on_a_weekday_is_undated(tmp_path):
    rows = [row(id="a1", unique_id="u1", precision="movable", feast="lördag", observable=True),
            row(id="a2", unique_id="u2", precision="movable", feast="Fredagen", observable=False),
            row(id="a3", unique_id="u3", precision="movable", feast="Påsk", observable=True)]
    got = {s.unique_id: s.testability for s in resolve(rows, tmp_path).sayings}
    assert got == {"u1": "observation", "u2": "not-testable", "u3": "historical-data"}


def test_movable_saying_with_a_fixed_date_by_majority_is_a_fixed_day(tmp_path):
    rows = [row(id="a1", unique_id="u1", precision="movable", feast="Jule-Dag", month=12, day=25),
            row(id="a2", unique_id="u1", precision="movable", feast="Jul (weekday)", month=12, day=25),
            row(id="a3", unique_id="u2", precision="movable", feast="S. Mårtens Dagh", month=11, day=11),
            row(id="a4", unique_id="u3", precision="movable", feast="Kråkenedan", month=5)]
    a, b, c = resolve(rows, tmp_path).sayings
    assert (a.month_day, a.day_name, a.day_name_from) == ((12, 25), "Juldagen", "table")
    assert (b.month_day, b.day_name) == ((11, 11), DAY_NAMES[(11, 11)])
    assert ':calendarDay "--11-11"' in saying_turtle(b)
    assert (c.month_day, c.day_name, c.feast) == (None, None, "Kråkenedan")


def test_unrecognised_or_several_feasts_get_no_day_name(tmp_path):
    rows = [row(id="a1", unique_id="u1", precision="movable", feast="långfredagen; pingst"),
            row(id="a2", unique_id="u2", precision="movable", feast="Pingst/Pärsmäss"),
            row(id="a3", unique_id="u3", precision="movable", feast="Kråkenedan")]
    for s in resolve(rows, tmp_path).sayings:
        assert s.day_name is None and s.feast and ":dayName" not in saying_turtle(s)


def test_movable_unrecognised_feast_is_listed_in_the_report(result):
    report = (SV_DIR / "import-report.md").read_text(encoding="utf-8")
    assert "## Movable-feast sayings with no day name (feast unrecognised, several feasts, or none)" in report
    assert ": Kråkenedan" in report


def test_empty_day_name_is_refused(result):
    s = by_uid(result, SJUSOVARE_UID)
    from dataclasses import replace
    with pytest.raises(ValueError):
        saying_turtle(replace(s, day_name=""))


def test_missing_folke_licence_file_stops_a_folke_import(tmp_path):
    with pytest.raises(FileNotFoundError):
        resolve([row(source="isof-folke-weather", page=None, label="", record="x", year=1930)], tmp_path)
    resolve([row()], tmp_path)  # no Folke rows: the file is not needed


def test_id_follows_the_lowest_row_not_the_majority(tmp_path):
    one = resolve([row(id="a1", unique_id="u1", text_norm="Först", text="Först")], tmp_path).sayings[0]
    more = resolve([row(id="a1", unique_id="u1", text_norm="Först", text="Först"),
                    row(id="a2", unique_id="u1", text_norm="Sen", text="Sen"),
                    row(id="a3", unique_id="u1", text_norm="Sen", text="Sen")], tmp_path).sayings[0]
    assert more.text == "Sen" and more.id == one.id


def test_line_numbered_source_gets_no_scan(tmp_path):
    page = tmp_path / "rhodin-1807" / "pages" / "gemini"
    page.mkdir(parents=True)
    (page / "0362.json").write_text('{"image_url": "https://example.org/x.jpg"}', encoding="utf-8")
    (s,) = resolve([row(source="rhodin-1807", page=362, label="")], tmp_path).sayings
    assert s.attestations[0].scan is None


# --- Determinism and the guard -------------------------------------------------------------

def test_two_runs_give_identical_files(tmp_path):
    rows = read_rows(DEFAULT_INPUT)[:3000]
    path = tmp_path / "in.jsonl"
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    a, b = tmp_path / "a", tmp_path / "b"
    run(path, a)
    run(path, b)
    files_a = {p.relative_to(a): p.read_bytes() for p in a.rglob("*") if p.is_file()}
    files_b = {p.relative_to(b): p.read_bytes() for p in b.rglob("*") if p.is_file()}
    assert files_a == files_b and files_a


def test_rerun_removes_only_files_it_wrote(tmp_path):
    graph = tmp_path / "graph"
    stale = graph / "sayings" / "sv" / "stale.ttl"
    stale.parent.mkdir(parents=True)
    stale.write_text(GENERATED + "\n", encoding="utf-8")
    hand = graph / "sayings" / "sv" / "hand.ttl"
    hand.write_text("# written by hand\n", encoding="utf-8")
    write(resolve([row()], tmp_path), graph)
    assert not stale.exists() and hand.exists()


def test_refuses_to_replace_a_hand_written_saying(tmp_path):
    graph = tmp_path / "graph"
    result = resolve([row()], tmp_path)
    (graph / "sayings" / "sv").mkdir(parents=True)
    (graph / "sayings" / "sv" / f"{result.sayings[0].id}.ttl").write_text("# by hand\n", encoding="utf-8")
    with pytest.raises(FileExistsError):
        write(result, graph)


def test_refuses_to_replace_a_hand_written_source(tmp_path):
    graph = tmp_path / "graph"
    (graph / "sources").mkdir(parents=True)
    (graph / "sources" / "hildebrandsson-1883.ttl").write_text("# by hand\n", encoding="utf-8")
    with pytest.raises(FileExistsError):
        write(resolve([row()], tmp_path), graph)


def test_generated_graph_passes_the_check(tmp_path):
    """A small import on its own, with the real shapes, passes the build check."""
    rows = read_rows(DEFAULT_INPUT)
    sjusovare = [r for r in rows if r["unique_id"] == SJUSOVARE_UID]
    path = tmp_path / "in.jsonl"
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in sjusovare), encoding="utf-8")
    graph = tmp_path / "graph"
    run(path, graph)
    (graph / "agents").mkdir()
    (graph / "agents" / "agents.ttl").write_bytes((GRAPH_DIR / "agents" / "agents.ttl").read_bytes())
    assert check_graph(load(graph, GRAPH_DIR / "shapes")) == []


def test_committed_files_match_the_importer(result, tmp_path):
    """No hand edits: re-running the importer gives exactly the files in graph/."""
    run(DEFAULT_INPUT, tmp_path / "graph")
    fresh = tmp_path / "graph" / "sayings" / "sv"
    assert sorted(p.name for p in fresh.iterdir()) == sorted(p.name for p in SV_DIR.iterdir())
    for p in fresh.iterdir():
        assert p.read_bytes() == (SV_DIR / p.name).read_bytes(), p.name
    for p in (tmp_path / "graph" / "sources").iterdir():
        assert p.read_bytes() == (GRAPH_DIR / "sources" / p.name).read_bytes(), p.name
