"""Tests for the importer of Swedish sayings (story 3.1): the I/O matrix rows on the real
spike 6 input, plus resolution rules, determinism and the generated-file guard.

Story 3.4 appended rows to ``sayings.jsonl`` (ids above ``a18410``) and kept every stored
row. The 3.1 count tests read only the stored rows (``result_31``), so they still test
story 3.1 unchanged; the 3.4 test checks the full file."""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
from rdflib import RDF, RDFS, SKOS, Graph, Literal, URIRef

from vaderlore.check import check_graph
from vaderlore.daynames import DAY_NAMES, day_name, movable_feast
from vaderlore.graph import GRAPH_DIR, PLACEHOLDER_BASE, load, vocab
from vaderlore.import_sayings import (
    HAND_WRITTEN,
    CNE, DEFAULT_INPUT, DIGESTS_DIR, GENERATED, GENERATED_32, MOTIF_KINDS, OTHER_REPORT, SOURCES, VariantGroup,
    build_motifs, motifs_turtle, read_input, read_parent_motifs, read_undated_grouping, read_variant_groups, read_rows, read_translations, report_other, resolve, resolve_other, run, saying_id,
    repair_mojibake, saying_turtle, taken, write, correct, read_corrections,
)

V = vocab(PLACEHOLDER_BASE)
SV_DIR = GRAPH_DIR / "sayings" / "sv"
SJUSOVARE_UID = "u03714"
LAST_31_ROW = 18410  # the highest row id of story 3.1's input (a18410)


def rows_31(rows):
    return [r for r in rows if int(r["id"][1:]) <= LAST_31_ROW]


@pytest.fixture(scope="module")
def result():
    return resolve(read_input(DEFAULT_INPUT, DIGESTS_DIR))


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
    """Story 3.4: the full file imports with every 3.1 saying ID unchanged, and more sayings.
    Only sayings the owner has removed (2026-12-26) are gone."""
    removed = {e["unique_id"] for p in DIGESTS_DIR.glob("removed-*.jsonl") for e in read_rows(p)}
    stored = [s for s in result_31.sayings if s.unique_id not in removed]
    old = {s.unique_id: s.id for s in stored}
    new = {s.unique_id: s.id for s in result.sayings}
    assert all(new.get(u) == sid for u, sid in old.items())
    assert len(result.sayings) > 2644
    # attestation IDs of the stored rows are unchanged too
    old_atts = {a.id for s in stored for a in s.attestations}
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
        day_name(1, 16)  # not in the table
    assert all(name and name[0].isupper() for name in DAY_NAMES.values())


def test_every_fixed_date_in_the_swedish_rows_has_a_day_name():
    rows = read_rows(DEFAULT_INPUT)
    def dates(rs):
        return {(r["month"], r["day"]) for r in rs if r.get("lang") == "sv" and r.get("month") and r.get("day")}
    assert len(dates(rows_31(rows))) == 122  # story 3.1
    assert dates(rows) <= set(DAY_NAMES)  # every date, also those story 3.4 added


def test_fixed_date_not_in_the_table_stops_the_import(tmp_path):
    with pytest.raises(KeyError, match="16 januari"):
        resolve([row(precision="day", month=1, day=16, feast="Something")], tmp_path)


def test_movable_feasts():
    assert movable_feast("Påskadagh") == "Påskdagen"
    assert movable_feast("Bönasöndag") == "Bönsöndagen"
    assert movable_feast("Jul (weekday)") == "Juldagen"
    assert movable_feast("Helge-lekame Dagh") == "Kristi lekamens dag"
    assert movable_feast("lördag") == "Lördag"
    assert movable_feast("Fredagen") == "Fredag"
    assert movable_feast("SÖNDAG") == "Söndag"
    assert movable_feast("Kråkenedan") is None
    # other languages (story 3.2)
    assert movable_feast("Ostern") == movable_feast("Easter") == movable_feast("Pâques") == "Påskdagen"
    assert movable_feast("Pfingsten") == movable_feast("Whitsunday") == "Pingstdagen"
    assert movable_feast("Charfreitag") == movable_feast("Good Friday") == "Långfredagen"
    assert movable_feast("Christi Himmelfahrt") == "Kristi himmelsfärdsdag"
    assert movable_feast("Holy Thursday") == "Kristi himmelsfärdsdag"  # older English: Ascension Day
    assert movable_feast("Grüner Donnerstag") == movable_feast("Gründonnerstag") == movable_feast("jeudi saint") == "Skärtorsdagen"
    assert movable_feast("Freitag") == movable_feast("vendredi") == "Fredag"
    assert movable_feast("Palmsonntag / Ostern") is None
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
    rows = [r for r in read_rows(DEFAULT_INPUT)[:3000] if r["lang"] == "sv"]  # pinned to Swedish rows
    path = tmp_path / "in.jsonl"
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    a, b = tmp_path / "a", tmp_path / "b"
    run(path, a, digests=tmp_path / "no-digests")
    run(path, b, digests=tmp_path / "no-digests")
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
    run(path, graph, digests=tmp_path / "no-digests")
    (graph / "agents").mkdir()
    (graph / "agents" / "agents.ttl").write_bytes((GRAPH_DIR / "agents" / "agents.ttl").read_bytes())
    assert check_graph(load(graph, GRAPH_DIR / "shapes")) == []


def test_committed_files_match_the_importer(result, tmp_path):
    """No hand edits: re-running the importer gives exactly the files in graph/: the Swedish
    sayings of stories 3.1 and 3.4 byte for byte, and the story 3.2 files."""
    run(DEFAULT_INPUT, tmp_path / "graph")
    fresh = tmp_path / "graph" / "sayings" / "sv"
    assert sorted(p.name for p in fresh.iterdir()) == sorted(p.name for p in SV_DIR.iterdir())
    for p in fresh.iterdir():
        assert p.read_bytes() == (SV_DIR / p.name).read_bytes(), p.name
    for p in (tmp_path / "graph" / "sources").iterdir():
        assert p.read_bytes() == (GRAPH_DIR / "sources" / p.name).read_bytes(), p.name
    langs = sorted(d.name for d in (tmp_path / "graph" / "sayings").iterdir() if d.is_dir())
    assert langs == sorted(d.name for d in (GRAPH_DIR / "sayings").iterdir() if d.is_dir())
    for lang in langs:
        for p in (tmp_path / "graph" / "sayings" / lang).iterdir():
            assert p.read_bytes() == (GRAPH_DIR / "sayings" / lang / p.name).read_bytes(), p
        assert len(list((GRAPH_DIR / "sayings" / lang).iterdir())) == len(list((tmp_path / "graph" / "sayings" / lang).iterdir()))
    for rel in (f"sayings/{OTHER_REPORT}", "variants/motifs.ttl"):
        assert (tmp_path / "graph" / rel).read_bytes() == (GRAPH_DIR / rel).read_bytes(), rel


# --- Story 3.2: other languages, translations, motifs ---------------------------------------

@pytest.fixture(scope="module")
def other():
    return resolve_other(read_input(DEFAULT_INPUT, DIGESTS_DIR), read_translations(DIGESTS_DIR))


def test_every_taken_saying_of_every_language_is_imported_whatever_its_date(other):
    """Widened (plan change log 2026-12-25): no date scope is left; every non-Swedish
    saying from a cleared source is written, dated or not, each with a Swedish translation."""
    rows = read_input(DEFAULT_INPUT, DIGESTS_DIR)
    expected = {r["unique_id"] for r in rows if r.get("lang") != "sv" and taken(r)
                and SOURCES.get(r["source"]) is not None and SOURCES[r["source"]].cleared(r["lang"])}
    assert {s.unique_id for s in other.sayings} == expected
    assert len(other.sayings) > 9000
    assert {s.lang for s in other.sayings} >= {"en", "de", "fr", "pl", "da", "nl", "it", "is", "fi", "no", "la"}
    assert all(s.swedish and s.lang != "sv" for s in other.sayings)
    assert {s.precision for s in other.sayings} == {"day", "movable", "month", "season", "none"}
    candlemas = [s for s in other.sayings if s.month_day == (2, 2)]
    assert len(candlemas) == 187 and all(s.day_name == "Kyndelsmäss" for s in candlemas)


def test_every_fixed_date_of_every_language_has_a_day_name(other):
    assert all(s.day_name for s in other.sayings if s.month_day is not None)


def test_movable_feasts_in_other_languages_get_a_swedish_day_name(other):
    names = {s.day_name for s in other.sayings if s.precision == "movable" and s.month_day is None}
    assert {"Påskdagen", "Pingstdagen", "Kristi himmelsfärdsdag", "Långfredagen", "Palmsöndagen"} <= names


def test_files_of_story_3_2_carry_the_new_header_and_swedish_files_keep_theirs(other, result):
    de = next(s for s in other.sayings if s.lang == "de")
    sv = result.sayings[0]
    assert saying_turtle(de).splitlines()[0] == GENERATED_32
    assert saying_turtle(sv).splitlines()[0] == GENERATED


def test_mojibake_in_spike_6_text_is_shown_repaired():
    assert repair_mojibake("Macht dem SchÃ¤fer Sorgen") == "Macht dem Schäfer Sorgen"
    assert repair_mojibake("Il en tombe jusqu'Ã la chemise") == "Il en tombe jusqu'à la chemise"
    for clean in ("Räkna med åska — ja", "Grüß Gott, Phœbus", "Ölands"):
        assert repair_mojibake(clean) == clean


def test_german_saying_keeps_its_original_and_gets_a_swedish_translation(other):
    """FR-CNT-03 matrix row: a Wander or Reinsberg saying shows the German original and the
    Swedish translation, as separate literals (FR-CNT-01, NFR-LANG-02)."""
    german = [s for s in other.sayings if s.lang == "de" and s.source in ("wander-1873-v3", "reinsberg-1864")]
    assert german
    s = german[0]
    g = Graph().parse(data=saying_turtle(s), format="turtle")
    node = URIRef(PLACEHOLDER_BASE + f"saying/{s.id}")
    assert g.value(node, V.hasText) == Literal(s.text, lang="de")
    assert g.value(node, V.swedishText) == Literal(s.swedish, lang="sv")
    assert g.value(node, V.translatedBy) == URIRef(PLACEHOLDER_BASE + "agent/claude")
    assert g.value(node, V.translationCheckedBy) is None
    for att in g.subjects(V.attests, node):
        assert g.value(att, V.originalText).language in ("de", "nds")
        assert g.value(att, V.swedishText) is None  # attestations keep only the original


def test_saying_with_no_translation_of_its_main_text_stops_the_import(tmp_path):
    rows = [row(id="a1", unique_id="u1", lang="de", source="reinsberg-1864", text="Lichtmess hell.",
                text_norm="Lichtmess hell.", precision="day", month=2, day=2)]
    with pytest.raises(ValueError, match="u1"):
        resolve_other(rows, {}, tmp_path)
    # a translation of an older main text is stale: the import stops too
    with pytest.raises(ValueError, match="Lichtmess hell"):
        resolve_other(rows, {("u1", "Lichtmess dunkel."): "Kyndelsmäss mörk."}, tmp_path)
    (s,) = resolve_other(rows, {("u1", "Lichtmess hell."): "Kyndelsmäss ljus."}, tmp_path).sayings
    assert s.swedish == "Kyndelsmäss ljus." and s.lang == "de" and s.day_name == "Kyndelsmäss"


def test_row_from_a_source_not_on_the_sheets_is_skipped_and_reported(tmp_path):
    """NFR-LIC-04 matrix row (fixture): a row from a source on neither the 1.2 nor the 1.3
    sheet is skipped and listed in the report; Wiedemann is cleared for Estonian only."""
    rows = [row(id="a1", unique_id="u1", lang="de", source="nowhere-1900", text="Lichtmess hell."),
            row(id="a2", unique_id="u2", lang="de", source="wiedemann-1876", text="Deutsch."),
            row(id="a3", unique_id="u3", lang="et", source="wiedemann-1876", text="Küünlapäev.", text_norm="Küünlapäev."),
            row(id="a4", unique_id="u4", lang="sv", source="aasen-1881", text="Svensk rad.")]
    res = resolve_other(rows, {("u3", "Küünlapäev."): "Kyndelsmäss."}, tmp_path)
    assert [s.unique_id for s in res.sayings] == ["u3"]
    assert [r["id"] for r in res.skipped_source] == ["a1", "a2"]
    text = report_other(res)
    assert "a1 (nowhere-1900, de" in text and "a2 (wiedemann-1876, de" in text
    # a stray Swedish row from a non-Swedish source stays out of the Swedish import (story 3.1)
    assert [r["id"] for r in resolve(rows, tmp_path).skipped_source] == ["a4"]


def test_each_group_is_one_motif_with_one_link_per_saying(tmp_path):
    """FR-CNT-04 (owner, 2026-12-25): a variant group becomes one :Motif with its Swedish
    label and one :hasMotif per member; a saying may be in two motifs."""
    rows = [row(id=f"a{i}", unique_id=f"u{i}", text=f"T{i}", text_norm=f"T{i}", precision="day", month=2, day=2)
            for i in range(1, 4)]
    sayings = resolve(rows, tmp_path).sayings
    groups = [VariantGroup("f", "kyndelsmass-x", "--02-02", "Kyndelsmäss: x", ("u1", "u2", "u3", "u1")),
              VariantGroup("f", "kyndelsmass-y", "--02-02", "Kyndelsmäss: y", ("u2", "u3"))]
    m = build_motifs(sayings, groups, {"u1", "u2", "u3"})
    assert [(x.id, len(x.members)) for x in m.motifs] == [("kyndelsmass-x", 3), ("kyndelsmass-y", 2)]
    assert m.links == 5 and m.largest == 3
    g = Graph().parse(data=motifs_turtle(m), format="turtle")
    motif = URIRef(PLACEHOLDER_BASE + "motif/kyndelsmass-x")
    assert g.value(motif, URIRef("http://www.w3.org/2000/01/rdf-schema#label")) == Literal("Kyndelsmäss: x", lang="sv")
    assert len(list(g.subject_objects(V.hasMotif))) == 5 and not list(g.subject_objects(V.variantOf))
    with pytest.raises(ValueError, match="u7"):
        build_motifs(sayings, [VariantGroup("f", "z", "--02-02", "z", ("u1", "u7"))], {"u1"})


def test_weekday_sayings_are_on_the_grouping_work_list(tmp_path):
    """Review 2026-12-25: weekday sayings are ``groupable``, which the prep script uses."""
    rows = [row(id="a1", unique_id="u1", text="Fredag A", text_norm="Fredag A", precision="movable", feast="Fredagen"),
            row(id="a3", unique_id="u3", text="Odaterad", text_norm="Odaterad")]
    assert {s.unique_id: (s.dated, s.groupable) for s in resolve(rows, tmp_path).sayings} == {"u1": (False, True), "u3": (False, False)}


def test_every_saying_of_a_shipped_group_motif_is_on_the_grouping_work_list(result, other):
    """The shipped group motifs are reproducible: each member is ``groupable``."""
    groupable = {s.unique_id: s.groupable for s in result.sayings + other.sayings}
    members = {u for g in read_variant_groups(DIGESTS_DIR) for u in g.unique_ids if u in groupable}
    assert members and all(groupable[u] for u in members)


def test_hellmann_introduction_quotes_get_the_facsimile_year_not_1508(other):
    """Review 2026-12-25: rows from the 1508 text get 1508; the later or other texts Hellmann
    quotes in his introduction (spike 6 note "not the 1508 print") get 1896."""
    years = {}
    for s in other.sayings:
        for a in s.attestations:
            if a.source == "hellmann-bauernpraktik-1508":
                years[a.row["id"]] = (a.year, "not the 1508 print" in (a.row.get("note") or ""))
    assert {y for y, intro in years.values() if intro} == {1896}
    assert {y for y, intro in years.values() if not intro} == {1508}
    assert sum(intro for _, intro in years.values()) == 33


def test_variant_groups_need_a_motif_id_and_a_label(tmp_path):
    (tmp_path / "variants-x.jsonl").write_text(
        '{"motif": "kyndelsmass-a", "anchor": "--02-02", "label": "Kyndelsmäss: a", "unique_ids": ["u1", "u2"]}\n'
        '{"motif": "kyndelsmass-a", "anchor": "--02-02", "label": "Kyndelsmäss: b", "unique_ids": ["u3", "u4"]}\n',
        encoding="utf-8")
    with pytest.raises(ValueError, match="also used"):
        read_variant_groups(tmp_path)
    (tmp_path / "variants-x.jsonl").write_text('{"motif": "kyndelsmass-a", "unique_ids": ["u1"]}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="no Swedish label"):
        read_variant_groups(tmp_path)


def _motif_members():
    g = Graph().parse(GRAPH_DIR / "variants" / "motifs.ttl", format="turtle")
    lang_of = {p.stem: p.parent.name for p in (GRAPH_DIR / "sayings").glob("*/*.ttl")} | HAND_WRITTEN
    members: dict[str, set[str]] = {}
    for s, _, m in g.triples((None, V.hasMotif, None)):
        members.setdefault(str(m), set()).add(str(s).rsplit("/", 1)[-1])
    return g, lang_of, members


def test_candlemas_motif_links_swedish_english_german_and_french():
    """FR-CNT-04 matrix row: a motif holds Swedish, English, German and French Candlemas
    sayings; every motif has a Swedish label; no pairwise :variantOf is generated."""
    g, lang_of, members = _motif_members()
    assert not list(g.subject_objects(V.variantOf))
    for m in members:
        assert any(l.language == "sv" for l in g.objects(URIRef(m), URIRef("http://www.w3.org/2000/01/rdf-schema#label")))
    candlemas = {p.stem for p in (GRAPH_DIR / "sayings").glob("*/*.ttl")
                 if ':calendarDay "--02-02"' in p.read_text(encoding="utf-8")}
    assert any({"sv", "en", "de", "fr"} <= {lang_of[s] for s in ids} and ids & candlemas
               for ids in members.values())


def test_every_swedish_candlemas_saying_was_compared_with_the_others(result):
    """Owner, 2026-12-25: grouping includes the Swedish sayings. Most Swedish Candlemas
    sayings share a motif with sayings in other languages."""
    _, lang_of, members = _motif_members()
    swedish = [s.id for s in result.sayings if s.month_day == (2, 2)]
    mixed = {s for ids in members.values() if {lang_of[x] for x in ids} - {"sv"} for s in ids}
    assert sum(1 for s in swedish if s in mixed) >= len(swedish) // 2


# --- Story 3.6: motif kinds, contradictions and the corrected Candlemas motifs ---------------

def _digest(tmp_path, *entries):
    lines = [json.dumps({"anchor": "--02-02", "label": f"Kyndelsmäss: {e['motif']}", "unique_ids": ["u1", "u2"], **e})
             for e in entries]
    (tmp_path / "variants-x.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize("second, message", [
    ({"kind": "bild"}, "unknown kind 'bild'"),
    ({"kind": None}, "unknown kind None"),
    ({"kind": "prediction", "contradicts": ["nowhere"]}, "contradicts 'nowhere'"),
    ({"kind": "prediction", "contradicts": ["b"]}, "contradicts 'b', which is itself"),
    ({"kind": "prediction", "contradicts": ["c"]}, "contradicts 'c'"),  # an image
    ({"kind": "image", "contradicts": ["a"]}, "contradicts 'a'"),
    ({"kind": "prediction", "contradicts": ["d"]}, "contradicts 'd'"),  # no kind
    ({"contradicts": ["a"]}, "contradicts 'a'"),
    ({"kind": "prediction", "contradicts": "a"}, "must be a list"),
])
def test_a_bad_kind_or_contradiction_stops_the_import_naming_file_line_and_motif(tmp_path, second, message):
    """FR-CNT-04 matrix row, bad digest."""
    digests = _digest(tmp_path, {"motif": "a", "kind": "prediction"}, {"motif": "b", **second},
                      {"motif": "c", "kind": "image"}, {"motif": "d"})
    with pytest.raises(ValueError) as error:
        read_variant_groups(digests)
    assert str(error.value).startswith("variants-x.jsonl:2: motif 'b'") and message in str(error.value)


def test_a_bad_digest_gives_a_non_zero_exit_and_writes_nothing(tmp_path):
    digests = tmp_path / "digests"
    digests.mkdir()
    _digest(digests, {"motif": "a", "kind": "bild"})
    (tmp_path / "in.jsonl").write_text(json.dumps(row(precision="day", month=2, day=2)) + "\n", encoding="utf-8")
    done = subprocess.run([sys.executable, "-m", "vaderlore.import_sayings", "--input", str(tmp_path / "in.jsonl"),
                           "--graph", str(tmp_path / "graph"), "--corpus", str(tmp_path), "--digests", str(digests)],
                          capture_output=True, text=True, encoding="utf-8")
    assert done.returncode != 0 and "variants-x.jsonl:1: motif 'a'" in done.stderr
    assert not (tmp_path / "graph").exists()


def test_kind_is_written_and_a_contradiction_is_written_once(tmp_path):
    """The kind is optional; a contradiction stated from both sides is one link, and one to
    a motif that is not written (fewer than two sayings) is left out."""
    rows = [row(id=f"a{i}", unique_id=f"u{i}", text=f"T{i}", text_norm=f"T{i}", precision="day", month=2, day=2)
            for i in (1, 2)]
    digests = _digest(tmp_path, {"motif": "b", "kind": "prediction", "contradicts": ["a", "small"]},
                      {"motif": "a", "kind": "prediction", "contradicts": ["b"]},
                      {"motif": "small", "kind": "prediction", "unique_ids": ["u1"]}, {"motif": "plain"})
    m = build_motifs(resolve(rows, tmp_path).sayings, read_variant_groups(digests), {"u1", "u2"})
    g = Graph().parse(data=motifs_turtle(m), format="turtle")
    motif = PLACEHOLDER_BASE + "motif/"
    assert set(g.subject_objects(V.contradictsMotif)) == {(URIRef(motif + "a"), URIRef(motif + "b"))}
    kind = URIRef(PLACEHOLDER_BASE + "motif-kind/prediction")
    assert set(g.subject_objects(V.hasMotifKind)) == {(URIRef(motif + "a"), kind), (URIRef(motif + "b"), kind)}


def test_motif_kinds_in_the_importer_are_the_concepts_of_the_scheme():
    g = Graph().parse(GRAPH_DIR / "schemes" / "motifs.ttl", format="turtle")
    concepts = g.subjects(SKOS.inScheme, URIRef(PLACEHOLDER_BASE + "scheme/motif-kinds"))
    assert {str(c).rsplit("/", 1)[-1] for c in concepts} == set(MOTIF_KINDS)


@pytest.fixture(scope="module")
def candlemas(result, other):
    """The shipped motifs: the graph, and each saying's motifs by ``unique_id``."""
    g = Graph().parse(GRAPH_DIR / "variants" / "motifs.ttl", format="turtle")
    local = lambda node: str(node).rsplit("/", 1)[-1]  # noqa: E731
    motifs_of = {}
    uid = {s.id: s.unique_id for s in result.sayings + other.sayings}
    for s, m in g.subject_objects(V.hasMotif):
        motifs_of.setdefault(uid.get(local(s), local(s)), set())  # the hand-written Matthew sayings have no unique_id
        motifs_of[uid.get(local(s), local(s))].add(local(m).removeprefix("kyndelsmass-"))
    return g, motifs_of


def test_every_candlemas_motif_has_exactly_one_kind(candlemas):
    g, _ = candlemas
    motifs = {m for m in g.subjects(RDF.type, V.Motif) if "/motif/kyndelsmass-" in str(m)}
    assert len(motifs) == 28
    assert all(len(list(g.objects(m, V.hasMotifKind))) == 1 for m in motifs)
    assert all(str(g.value(m, RDFS.label)).startswith("Kyndelsmäss:") for m in motifs)


@pytest.mark.parametrize("uid, inside, outside", [
    ("u08246", {"klart-ger-daligt-ar", "hellre-varg-eller-bar-an-sol"}, set()),  # several motifs
    ("u11663", {"kallaste-tiden", "kallt-ar-bra"}, {"to-badar-ont"}),  # misplaced
    ("u09756", {"kallt-ar-bra"}, {"to-badar-ont"}),
    ("u10538", {"to-badar-ont", "kallt-ar-bra", "kallt-ar-bra-varmt-ar-daligt"}, set()),  # both halves
    ("u00249", {"laga-handskarna", "kallaste-tiden"}, set()),
    ("u11659", {"laga-handskarna", "kallaste-tiden"}, set()),
    ("u00248", {"takdropp-ger-gott-lin", "takdropp", "to-ger-gott-ar"}, set()),
    ("u11679", {"takdropp-ger-gott-lin", "takdropp", "to-ger-gott-ar"}, set()),
])
def test_candlemas_sayings_are_in_their_corrected_motifs(candlemas, uid, inside, outside):
    """FR-CNT-04 matrix rows: several motifs, misplaced, both halves; gloves and flax."""
    _, motifs_of = candlemas
    assert inside <= motifs_of[uid] and not outside & motifs_of[uid]


def test_the_shipped_contradictions_are_the_two_the_owner_named(candlemas):
    g, _ = candlemas
    pairs = {frozenset(str(x).rsplit("/kyndelsmass-", 1)[-1] for x in pair) for pair in g.subject_objects(V.contradictsMotif)
             if all("/motif/kyndelsmass-" in str(x) for x in pair)}
    assert pairs == {frozenset({"sol-ger-gott-lin", "sol-ger-daligt-lin"}),
                     frozenset({"storm-ger-tidig-var", "ovader-ger-mer-vinter"})}


def test_the_farmhand_saying_is_retranslated_and_still_unchecked(other):
    """FR-CNT-03 matrix row, on the file in the graph."""
    s = by_uid(other, "u11681")
    g = Graph().parse(GRAPH_DIR / "sayings" / s.lang / f"{s.id}.ttl", format="turtle")
    node = URIRef(PLACEHOLDER_BASE + f"saying/{s.id}")
    assert list(g.objects(node, V.swedishText)) == [
        Literal("Är Kyndelsmäss ljus, får bonden ta tjänst som dräng.", lang="sv")]
    assert g.value(node, V.translatedBy) is not None and g.value(node, V.translationCheckedBy) is None


# --- Sayings the owner has removed (2026-12-26) ---------------------------------------------

def test_a_removed_saying_is_not_imported_and_the_input_file_is_unchanged(tmp_path):
    source = tmp_path / "sayings.jsonl"
    source.write_text("".join(json.dumps(row(id=f"a{i}", unique_id=f"u{i}", text=f"T{i}", text_norm=f"T{i}")) + "\n"
                              for i in (1, 2)), encoding="utf-8")
    before = source.read_bytes()
    removed = tmp_path / "removed-x.jsonl"
    removed.write_text('{"unique_id": "u1", "reason": "not weather"}\n', encoding="utf-8")
    assert [s.unique_id for s in resolve(read_input(source, tmp_path), tmp_path).sayings] == ["u2"]
    assert source.read_bytes() == before
    for bad in ('{"unique_id": "u9", "reason": "x"}', '{"unique_id": "u1", "reason": " "}'):
        removed.write_text(bad + "\n", encoding="utf-8")
        with pytest.raises(ValueError, match="removed-x.jsonl:1"):
            read_input(source, tmp_path)


def test_no_removed_saying_is_in_the_graph():
    removed = {e["unique_id"] for p in DIGESTS_DIR.glob("removed-*.jsonl") for e in read_rows(p)}
    assert len(removed) >= 631
    heads = {p.name: re.search(r"unique_id (\w+)", p.read_text(encoding="utf-8")) for p in (GRAPH_DIR / "sayings").glob("*/*.ttl")}
    assert len(heads) > 12000 and all(heads.values())
    assert not [name for name, m in heads.items() if m[1] in removed]


# --- Story 3.5: the sayings in no variant group, grouped by Gemini ----------------------------

DATED = [VariantGroup("f", "jul-x", "--12-25", "Jul: x", ("u1", "u2")),
         VariantGroup("f", "jul-y", "--12-25", "Jul: y", ("u1", "u2"), "image")]
GROUPED = [{"motif_kind": "jul-x", "kind": "prediction"},
           {"motif": "odat-kvall", "label": "Röd kväll ger sol", "kind": "prediction", "unique_ids": ["u3", "u4", "the-sky-is-red-matt-16"]},
           {"motif": "odat-morgon", "label": "Röd kväll ger regn", "kind": "prediction", "unique_ids": ["u4", "u5"]},
           {"join": "jul-x", "unique_ids": ["u5"]}, {"alone": "u6"}, {"alone": "himmelen-ar-rod-matt-16"},
           {"contradicts": ["odat-morgon", "odat-kvall"]}]


def _grouped(tmp_path, lines):
    (tmp_path / "undated-motifs-x.jsonl").write_text("".join(json.dumps(e) + "\n" for e in lines), encoding="utf-8")
    rows = [row(id=f"a{i}", unique_id=f"u{i}", text=f"T{i}", text_norm=f"T{i}") for i in range(1, 7)]
    return build_motifs(resolve(rows, tmp_path).sayings, DATED, {f"u{i}" for i in range(1, 7)}, read_undated_grouping(tmp_path, DATED))


def test_grouped_sayings_get_new_motifs_or_join_dated_ones(tmp_path):
    """FR-CNT-04 matrix rows: several motifs, opposites, join a dated motif, lone saying."""
    m = _grouped(tmp_path, GROUPED)
    sizes = {x.id: (len(x.members), x.kind, x.origin) for x in m.motifs}
    assert sizes == {"jul-x": (3, "prediction", "group"), "jul-y": (2, "image", "group"),
                     "odat-kvall": (3, "prediction", "gemini"), "odat-morgon": (2, "prediction", "gemini")}
    assert m.contradictions == [("odat-kvall", "odat-morgon")] and m.joined == 1
    assert m.per_language == {"en": (1, 0), "sv": (5, 2)}  # u6 and the Swedish Matthew saying are alone
    g = Graph().parse(data=motifs_turtle(m), format="turtle")
    by = set(g.subjects(URIRef("http://www.w3.org/ns/prov#wasAttributedTo"), URIRef(PLACEHOLDER_BASE + "agent/gemini")))
    assert by == {URIRef(PLACEHOLDER_BASE + "motif/odat-kvall"), URIRef(PLACEHOLDER_BASE + "motif/odat-morgon")}


@pytest.mark.parametrize("change, message", [
    (lambda e: e + [{"alone": "u3"}], "both alone and in a motif: u3"),
    (lambda e: e + [{"alone": "u1"}], "both alone and in a motif: u1"),  # in a dated motif
    (lambda e: e[1:], "no kind: jul-x"),
    (lambda e: [{**e[0], "kind": "bild"}] + e[1:], "undated-motifs-x.jsonl:1: motif 'jul-x' has no known kind"),
    (lambda e: e + [{"motif": "odat-z", "label": "z", "unique_ids": ["u3", "u4"]}], "motif 'odat-z' has no known kind"),
    (lambda e: e + [{"motif_kind": "jul-y", "kind": "advice"}], "motif 'jul-y' already has a kind"),
    (lambda e: e + [{"motif": "odat-z", "label": "z", "kind": "image", "unique_ids": ["u3", "u3"]}], ":8: motif 'odat-z' has fewer than two"),
    (lambda e: e[:4] + e[5:], "not in the grouping: u6"),
    (lambda e: e + [{"alone": "u99"}], "not in the input: u99"),
    (lambda e: e + [{"join": "odat-kvall", "unique_ids": ["u6"]}], ":8: join target 'odat-kvall'"),
    (lambda e: e + [{"motif": "odat-z", "label": " ", "kind": "image", "unique_ids": ["u3", "u4"]}], ":8: motif 'odat-z' has no Swedish label"),
    (lambda e: e + [{"motif": "jul-x", "label": "z", "kind": "image", "unique_ids": ["u3", "u4"]}], ":8: motif id 'jul-x' is already used"),
    (lambda e: e + [{"contradicts": ["odat-kvall", "jul-y"]}], ":8: contradiction"),
    (lambda e: e + [{"note": "x"}], ":8: unknown kind of line"),
])
def test_a_grouping_that_breaks_a_rule_stops_the_import(tmp_path, change, message):
    """FR-CNT-04 matrix rows with a non-zero exit."""
    with pytest.raises(ValueError) as error:
        _grouped(tmp_path, change(GROUPED))
    assert message in str(error.value)


def test_a_missing_grouping_stops_the_import(tmp_path):
    """Without the grouping digest the import would silently drop every new motif."""
    path = tmp_path / "in.jsonl"
    path.write_text(json.dumps(row(unique_id="u1")) + "\n", encoding="utf-8")
    digests = tmp_path / "digests"
    digests.mkdir()
    (digests / "variants-x.jsonl").write_text(json.dumps({"motif": "jul-x", "day": "--12-25", "label": "Jul: x", "unique_ids": ["u1"]}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no undated-motifs"):
        run(path, tmp_path / "graph", corpus=tmp_path, digests=digests)
    assert not (tmp_path / "graph").exists()


def test_a_saying_removed_later_does_not_stop_the_import(tmp_path):
    """The owner can remove a grouped saying; a motif left with one saying is not written."""
    (tmp_path / "undated-motifs-x.jsonl").write_text("".join(json.dumps(e) + "\n" for e in GROUPED), encoding="utf-8")
    rows = [row(id=f"a{i}", unique_id=f"u{i}", text=f"T{i}", text_norm=f"T{i}") for i in (1, 2, 3, 4, 6)]
    m = build_motifs(resolve(rows, tmp_path).sayings, DATED, {f"u{i}" for i in range(1, 7)}, read_undated_grouping(tmp_path, DATED))
    assert "odat-morgon" not in {x.id for x in m.motifs} and m.contradictions == []


def test_red_sky_sayings_find_each_other_across_languages():
    """FR-CNT-04 matrix rows on the shipped data: evening red is one motif in Swedish, English
    and German, the opposite outcome is another, and a double rhyme is in more than one."""
    g, lang_of, members = _motif_members()
    label = {str(m): str(o) for m, o in g.subject_objects(RDFS.label)}
    evening = next(m for m in members if label[m] == "Aftonrodnad ger vackert väder")
    assert {"sv", "en", "de"} <= {lang_of[s] for s in members[evening]}
    against = {label[str(o)] for s, o in g.subject_objects(V.contradictsMotif) if str(s) == evening}
    against |= {label[str(s)] for s, o in g.subject_objects(V.contradictsMotif) if str(o) == evening}
    assert {"Aftonrodnad bådar regn eller oväder", "Röd solnedgång förebådar storm eller vind"} <= against
    assert any(len([m for m in members if s in members[m]]) > 1 for s in members[evening])


# --- Story 3.8: parent motifs ----------------------------------------------------------------

PARENT = {"parent": "fam-rod-himmel", "label": "Röd himmel: något", "kind": "image", "by": "gemini",
          "motifs": ["odat-kvall", "odat-morgon"], "unique_ids": ["u6"]}


def _parented(tmp_path, lines):
    (tmp_path / "parent-motifs-x.jsonl").write_text("".join(json.dumps(e) + "\n" for e in lines), encoding="utf-8")
    (tmp_path / "undated-motifs-x.jsonl").write_text("".join(json.dumps(e) + "\n" for e in GROUPED), encoding="utf-8")
    rows = [row(id=f"a{i}", unique_id=f"u{i}", text=f"T{i}", text_norm=f"T{i}") for i in range(1, 7)]
    return build_motifs(resolve(rows, tmp_path).sayings, DATED, {f"u{i}" for i in range(1, 7)},
                        read_undated_grouping(tmp_path, DATED), read_parent_motifs(tmp_path))


def test_a_parent_gathers_child_motifs_and_lone_sayings(tmp_path):
    """FR-CNT-04 matrix row, rain in sunshine: children point up, lone sayings link to the parent."""
    m = _parented(tmp_path, [PARENT])
    (tmp_path / "plain").mkdir()
    before = _grouped(tmp_path / "plain", GROUPED)  # the same digests without a parent
    parent = next(x for x in m.motifs if x.id == "fam-rod-himmel")
    assert (parent.origin, parent.kind, parent.by, len(parent.members)) == ("parent", "image", "gemini", 1)
    assert m.broader == [("odat-kvall", "fam-rod-himmel"), ("odat-morgon", "fam-rod-himmel")]
    assert {x.id: x.members for x in m.motifs if x.origin != "parent"} == {x.id: x.members for x in before.motifs}
    assert m.parents == 1 and m.under_parents == (2, 5)
    assert m.per_language == {"en": (1, 0), "sv": (6, 1)}  # u6 joins the family; the Swedish Matthew saying stays alone
    g = Graph().parse(data=motifs_turtle(m), format="turtle")
    fam = URIRef(PLACEHOLDER_BASE + "motif/fam-rod-himmel")
    assert set(g.subjects(URIRef(PLACEHOLDER_BASE + "broaderMotif"), fam)) == {
        URIRef(PLACEHOLDER_BASE + "motif/odat-kvall"), URIRef(PLACEHOLDER_BASE + "motif/odat-morgon")}
    assert (fam, URIRef("http://www.w3.org/ns/prov#wasAttributedTo"), URIRef(PLACEHOLDER_BASE + "agent/gemini")) in g


def test_without_parents_the_motif_file_has_no_family_text(tmp_path):
    text = motifs_turtle(_grouped(tmp_path, GROUPED))
    assert "broaderMotif" not in text and "Story 3.8" not in text


@pytest.mark.parametrize("lines, message", [
    ([{**PARENT, "motifs": ["odat-kvall", "odat-nej"]}], "x.jsonl:1: parent motif 'fam-rod-himmel': child 'odat-nej' is not a motif in the graph"),
    ([{**PARENT, "unique_ids": ["u99"]}], "x.jsonl:1: parent motif 'fam-rod-himmel' names unique_id(s) not in the input"),
    ([{**PARENT, "label": " "}], "x.jsonl:1: parent motif 'fam-rod-himmel' has no Swedish label"),
    ([{**PARENT, "kind": "tro"}], "x.jsonl:1: parent motif 'fam-rod-himmel' has no known kind"),
    ([{**PARENT, "by": "x"}], "'by' must be one of"),
    ([{**PARENT, "parent": "jul-x"}], "x.jsonl:1: bad parent motif id 'jul-x'"),
    ([PARENT, PARENT], "x.jsonl:2: parent motif id 'fam-rod-himmel' also used at"),
    ([PARENT, {**PARENT, "parent": "fam-y", "motifs": ["fam-rod-himmel", "jul-y"], "unique_ids": []}],
     "x.jsonl:2: parent motif 'fam-y': child 'fam-rod-himmel' is a parent itself"),
    ([{**PARENT, "motifs": ["odat-kvall"], "unique_ids": []}], "x.jsonl:1: parent motif 'fam-rod-himmel' has fewer than two members"),
    ([{**PARENT, "unique_ids": ["u3"]}], "x.jsonl:1: parent motif 'fam-rod-himmel': saying(s) already in one of its child motifs"),
])
def test_a_parent_that_breaks_a_rule_stops_the_import(tmp_path, lines, message):
    """FR-CNT-04 matrix rows with a non-zero exit."""
    with pytest.raises(ValueError) as error:
        _parented(tmp_path, lines)
    assert message in str(error.value)


def test_the_sailor_saying_is_in_the_shipped_rain_in_sunshine_family():
    """FR-CNT-04 matrix row, rain in sunshine, on the shipped motif file: the seven sun-shower
    motifs point to the parent, and the sailor saying (u04261) links to it directly."""
    text = (GRAPH_DIR / "variants" / "motifs.ttl").read_text(encoding="utf-8")
    fam = "fam-regn-i-solsken-nagot-ovanligt-hander"
    children = set(re.findall(rf"^motif:(\S+) :broaderMotif motif:{fam} \.$", text, re.M))
    assert {c for c in children if c.startswith("odat-regn-i-solsken-")} == {
        "odat-regn-i-solsken-djavulen-slar-sin-hustru", "odat-regn-i-solsken-djavulen-slar-sin-mormor",
        "odat-regn-i-solsken-en-skraddare-kommer-till-himlen", "odat-regn-i-solsken-haxan-karnar-smor",
        "odat-regn-i-solsken-haxorna-bakar-pannkakor", "odat-regn-i-solsken-herden-glader-sig",
        "odat-regn-i-solsken-marknad-i-helvetet"}
    sailor = next(p.stem for p in (GRAPH_DIR / "sayings" / "sv").glob("*.ttl")
                  if "unique_id u04261" in p.read_text(encoding="utf-8"))
    assert f"saying:{sailor} :hasMotif motif:{fam} ." in text
    assert not re.search(rf"^motif:{fam} :broaderMotif ", text, re.M)  # one level


def test_only_parents_have_ids_starting_with_fam(tmp_path):
    """The site tells parents by their fam- id, so no other motif may use it (story 3.8)."""
    (tmp_path / "variants-x.jsonl").write_text(json.dumps({"motif": "fam-x", "label": "x", "unique_ids": ["u1"]}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="bad motif id 'fam-x'"):
        read_variant_groups(tmp_path)
    with pytest.raises(ValueError, match="bad motif id 'fam-z'"):
        (tmp_path / "g").mkdir()
        _grouped(tmp_path / "g",
                 GROUPED + [{"motif": "fam-z", "label": "z", "kind": "image", "unique_ids": ["u3", "u4"]}])


def test_a_parent_whose_saying_is_not_imported_is_too_small(tmp_path):
    """FR-CNT-04 matrix row, too small: counted on the members that reach the graph."""
    (tmp_path / "parent-motifs-x.jsonl").write_text(json.dumps({**PARENT, "motifs": ["odat-kvall"], "unique_ids": ["u7"]}) + "\n", encoding="utf-8")
    (tmp_path / "undated-motifs-x.jsonl").write_text("".join(json.dumps(e) + "\n" for e in GROUPED), encoding="utf-8")
    rows = [row(id=f"a{i}", unique_id=f"u{i}", text=f"T{i}", text_norm=f"T{i}") for i in range(1, 7)]
    with pytest.raises(ValueError, match="fewer than two members in the graph"):
        build_motifs(resolve(rows, tmp_path).sayings, DATED, {f"u{i}" for i in range(1, 8)},
                     read_undated_grouping(tmp_path, DATED), read_parent_motifs(tmp_path))


# --- Repaired transcripts (digests/corrections-*.jsonl) --------------------------------------

def test_a_correction_changes_the_wording_and_keeps_the_id_and_the_original(tmp_path):
    source = tmp_path / "sayings.jsonl"
    source.write_text(json.dumps(row(text="Reg_n.", text_norm="Reg_n.")) + "\n", encoding="utf-8")
    plain = resolve(read_input(source, tmp_path), tmp_path).sayings[0]
    fix = tmp_path / "corrections-x.jsonl"
    fix.write_text('{"unique_id": "u00001", "was": "Reg_n.", "text": "Regn."}\n', encoding="utf-8")
    saying = resolve(read_input(source, tmp_path), tmp_path).sayings[0]
    correct([saying], read_corrections(tmp_path, {"u00001"}))
    assert saying.id == plain.id and saying.text == "Regn."
    turtle = saying_turtle(saying)
    assert ':textCorrectedBy agent:claude' in turtle and ':originalText "Reg_n."@sv' in turtle
    with pytest.raises(ValueError, match="does not match"):
        correct([saying], read_corrections(tmp_path, {"u00001"}))
