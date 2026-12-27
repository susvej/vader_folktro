"""Tests for story 4.6: only what a person confirms on the review page enters the graph."""

import sys

import pytest

from vaderlore import import_verdicts as iv
from vaderlore.graph import REPO_ROOT

sys.path.insert(0, str(REPO_ROOT / "tools" / "verdict-matching"))
import review  # noqa: E402

PAGE = "https://www.wetter.de/bauernregeln/maerz.html"
SURVEY = (f"| G9 | wetter.de | {PAGE} | de | popular site | Rules. | **T3**: a popular site. "
          "| not confirmed | Link. | Text |\n")
OTHER = "a-saying"


def proposed() -> list[dict]:
    """A finding and our draft, both waiting for a person."""
    return [
        {"kind": "external", "key": "S46-x-G9", "row": "S46", "work": "G9", "saying": "x", "status": "proposed",
         "url": PAGE, "value": "stammer-inte", "conditions": [], "basis": "assertion", "cites_data": False,
         "finding": "Inget samband.", "agreement": "agrees", "article": None},
        {"kind": "ours", "saying": "x", "status": "proposed", "value": "stammer-inte", "conditions": [],
         "literal_claim": "A", "testable_claim": "B", "uncertainty": "C", "comment": "D", "rests_on": ["S46-x-G9"]},
    ]


def build(records, survey_text, tmp_path):
    path = tmp_path / "survey.md"
    path.write_text(survey_text, encoding="utf-8")
    return iv.build(records, iv.read_survey(path), {"x", OTHER}, "2026-12-23")


def answers(**given) -> dict:
    return {"tiers": {}, "findings": {}, "matches": {}} | given


def test_nothing_unconfirmed_is_written(tmp_path):
    records, survey, counts = review.apply(proposed(), [{"row": "S46", "saying": OTHER, "keys": ["S46-x-G9"]}],
                                           SURVEY, answers())
    assert survey == SURVEY and not any(counts.values())
    assert build(records, survey, tmp_path).files == {}


def test_a_confirmed_finding_and_match_are_written(tmp_path):
    d = answers(tiers={"G9": "t3"}, findings={"x": "yes"}, matches={f"S46|{OTHER}": "yes"})
    records, survey, counts = review.apply(proposed(), [{"row": "S46", "saying": OTHER, "keys": ["S46-x-G9"]}],
                                           SURVEY, d)
    assert counts["findings"] == counts["matches"] == 1
    files = build(records, survey, tmp_path).files
    assert "verdict:x-vaderlore" in files["verdicts/x.ttl"]
    matched = files[f"verdicts/{OTHER}.ttl"]  # the source's verdict only: none of ours is drafted for it
    assert "agent:susanne" in matched and "vaderlore" not in matched.split(f"saying:{OTHER}")[-1]
    assert "sources/g9-maerz.ttl" in files


def test_the_importer_stops_on_an_unconfirmed_tier(tmp_path):
    records, survey, _ = review.apply(proposed(), [], SURVEY, answers(tiers={"G9": "t3"}, findings={"x": "yes"}))
    with pytest.raises(iv.ImportError_, match="no person confirmed the tier"):
        build(records, SURVEY, tmp_path)


def test_a_finding_waits_for_its_tier_and_a_rejected_one_is_excluded():
    records, _, counts = review.apply(proposed(), [], SURVEY, answers(findings={"x": "yes"}))
    assert counts["waiting for a tier"] == 1 and {r["status"] for r in records} == {"proposed"}
    records, _, _ = review.apply(proposed(), [], SURVEY, answers(findings={"x": "no"}))
    assert {r["status"] for r in records} == {"excluded"}


def test_the_first_pass_group_a_sayings_are_not_testable(real_graph):
    from vaderlore.graph import vocab
    from rdflib import URIRef
    v = vocab(real_graph.base)
    saying = URIRef(real_graph.base + "saying/marsblom-ar-ej-bra-aprilblom-ar-3beb80")
    assert str(real_graph.data.value(saying, v.hasTestabilityClass)).endswith("/not-testable")


def test_refusing_leaves_the_importer_working(tmp_path):
    for d in (answers(findings={"x": "no"}), answers(tiers={"G9": "no"}, findings={"x": "yes"})):
        records, survey, _ = review.apply(proposed(), [], SURVEY, d)
        assert "**NO**" not in survey
        assert build(records, survey, tmp_path).files == {}


def test_a_changed_answer_undoes_an_earlier_apply(tmp_path):
    proposals = [{"row": "S46", "saying": OTHER, "keys": ["S46-x-G9"]}]
    yes = answers(tiers={"G9": "t3"}, findings={"x": "yes"}, matches={f"S46|{OTHER}": "yes"})
    records, survey, _ = review.apply(proposed(), proposals, SURVEY, yes)
    no = answers(tiers={"G9": "t3"}, findings={"x": "no"}, matches={f"S46|{OTHER}": "no"})
    records, survey, _ = review.apply(records, proposals, survey, no)
    assert [r["saying"] for r in records] == ["x", "x"]
    assert build(records, survey, tmp_path).files == {}
