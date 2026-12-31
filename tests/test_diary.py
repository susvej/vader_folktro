"""Årstafrun's weather notes on the start page (story 7.9): one test per I/O matrix row
and acceptance criterion."""

import csv
import io
import re
import zipfile

import pytest

from vaderlore import diary
from vaderlore import site as site_module
from vaderlore.graph import REPO_ROOT, LoadedGraph

ZIP = REPO_ROOT / "data" / "raw" / "klimathistorisk-databas-1500-1870.zip"
DIARY = "Nordiska Museets arkiv, Årstadagböckerna 1793-1839, transkriberade"


@pytest.fixture(scope="module")
def notes():
    return diary.notes_by_date(ZIP)


@pytest.fixture(scope="module")
def home(real_graph: LoadedGraph) -> str:
    return site_module.Site(real_graph, site_module.Config(real_graph.base, "a@example.org")).home_page()


def database(tmp_path, rows):
    out = io.StringIO()
    writer = csv.writer(out, delimiter=";")
    writer.writerow(["År", "Månad", "Dag", "Annan", "Område", "Väder", "Källa", "Ytterligare"])
    writer.writerows([y, m, d, "", "Årsta", weather, source, ""] for y, m, d, weather, source in rows)
    path = tmp_path / "db.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(f"csv-filer/{diary.MEMBER_SUFFIX}", out.getvalue().encode(diary.ENCODING))
    return path


def test_every_date_has_two_or_three_notes_from_different_years_oldest_first(notes):
    assert len(notes) == 366
    for chosen in notes.values():
        years = [n.year for n in chosen]
        assert 2 <= len(years) <= 3 and years == sorted(set(years))
    assert len(notes["12-28"]) == 3 and len(notes["02-29"]) >= 2


def test_the_choice_is_the_same_twice_and_in_any_row_order(notes):
    assert diary.notes_by_date(ZIP) == notes
    found = diary.read_notes(ZIP)["12-28"]
    assert diary.choose("12-28", list(reversed(found))) == notes["12-28"]


def test_empty_retold_weatherless_and_other_sources_are_left_out(tmp_path):
    path = database(tmp_path, [
        (1800, 1, 2, "Inga vädernotiser.", DIARY),
        (1801, 1, 2, "   ", DIARY),
        (1802, 1, 2, "Årstafrun for till staden i kylan.", DIARY),
        (1803, 1, 2, "Brygd och bak hela dagen.", DIARY),
        (1804, 1, 2, "Stark frost.", "Någon annan källa"),
        (1805, "", 2, "Stark frost.", DIARY),
        (1806, 1, 2, "  Stark frost. ", DIARY),
        (1807, 1, 2, "inga noteringar om vädret", DIARY),
        (1808, 1, 2, "inga anteckningar om vädret", DIARY),
        (1809, 1, 2, "Inga vädrnotiser", DIARY),
        (1810, 1, 2, "Inga vädrenotiser", DIARY),
        (1811, 1, 2, "Väderleken som förr skrivet står.", DIARY),
        (1812, 1, 2, "Kallt som föreskrivit är.", DIARY),
    ])
    assert diary.read_notes(path) == {"01-02": [diary.Note(1806, "Stark frost.")]}


def test_few_usable_years_show_what_there_is(tmp_path):
    path = database(tmp_path, [(1800, 1, 2, "Kallt.", DIARY), (1800, 1, 2, "Mulet.", DIARY)])
    assert len(diary.notes_by_date(path)["01-02"]) == 1


def test_a_note_with_a_question_mark_is_chosen_only_when_needed():
    notes = [diary.Note(1800, "Kallt, ? grader."), diary.Note(1801, "Mycket kallt.")]
    assert diary.choose("01-02", [notes[0], diary.Note(1802, "Frost.")])[0] == notes[0]
    assert diary.choose("01-02", [notes[0], notes[1], diary.Note(1800, "Stark frost.")])[0].text == "Stark frost."


def test_no_chosen_note_says_that_there_is_none(notes):
    for chosen in notes.values():
        for note in chosen:
            assert not re.search(r"inga \w*(noter|anteckn|notis)|skriv\w+ står", note.text, re.I), note.text


def test_the_build_warns_about_a_date_with_fewer_than_two_notes(real_graph, monkeypatch, capsys):
    monkeypatch.setattr(diary, "notes_by_date", lambda path: {"01-02": [diary.Note(1800, "Kallt.")]})
    site_module.Site(real_graph, site_module.Config(real_graph.base, "a@example.org")).diary_blocks()
    assert "only 1 diary note(s) for 01-02" in capsys.readouterr().err


def test_a_missing_period_is_filled_from_another_year(tmp_path):
    notes = [diary.Note(year, f"Frost {year}.") for year in (1793, 1794, 1795)]
    assert diary.choose("01-02", notes) == notes


def test_the_start_page_has_a_hidden_credited_block_for_every_date(notes, home):
    blocks = dict(re.findall(r'<div class="diary" data-diary="(\d\d-\d\d)" hidden>(.*?)</div>', home, re.S))
    assert list(blocks) == diary.calendar_dates()
    part = blocks["12-28"]
    # "Dagens väder" stays visible, a direct child of the block; the diary under it is folded
    assert ('<h2 class="page-heading">Dagens väder</h2>\n<details class="fold">\n'
            "<summary><h3>Ur Årstafruns dagbok</h3></summary>\n") in part and "28 december" in part
    assert part.endswith("</details>\n") and part.count("<details") == 1 and " open" not in part.split("<summary>")[0]
    for note in notes["12-28"]:
        assert f"<strong>{note.year}:</strong> <q>{site_module.e(note.text)}</q>" in part
    assert 'href="https://researchdata.se/en/catalogue/dataset/snd1216-1"' in part
    assert 'href="https://creativecommons.org/licenses/by/4.0/"' in part and "CC BY 4.0" in part
