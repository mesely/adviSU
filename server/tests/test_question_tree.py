"""The question tree: structure, recognition, computed answers and what the model may change."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import main as main_module
from evaluation import question_tree_eval
from modules import advising_answers, answer_trace, conversation_memory, lead_writer, mongodb, question_tree
from modules.auth import issue_token
from modules.transcript_parser import round_gpa


def _headers(username: str, role: str = "student") -> dict[str, str]:
    return {"Authorization": f"Bearer {issue_token(username, role)[0]}"}


def _student(**changes) -> advising_answers.Student:
    courses = [
        {"code": "CS 201", "grade": "B", "su_credits": 3}, {"code": "MATH 101", "grade": "D", "su_credits": 3},
        {"code": "MATH 102", "grade": "A", "su_credits": 3},
    ]
    values = {
        "program": "CS", "term": "202301", "completed": [c["code"] for c in courses],
        "gpa": {"gpa": 2.67, "courses": courses, "gpa_eligible_su_credits": 9},
    }
    return advising_answers.Student(**{**values, **changes})


def test_tree_is_four_questions_with_three_branches_of_two_levels():
    nodes = question_tree.tree()["nodes"]
    children = {}
    for node in nodes:
        children.setdefault(node["parent"], []).append(node["id"])
    assert children[None] == ["graduation", "roadmap", "term", "gpa"]
    assert len(nodes) == len({n["id"] for n in nodes}) == 28
    for root in children[None]:
        assert len(children[root]) == 3
        assert all(len(children[branch]) == 1 for branch in children[root])
    assert all(n["question"]["tr"] and n["question"]["en"] for n in nodes)


@pytest.mark.parametrize("name", ["paraphrases", "paraphrases_holdout", "paraphrases_test"])
def test_known_wordings_reach_their_node_and_unrelated_ones_none(name):
    result = question_tree_eval.recognition_run(name)
    assert result["misses"] == []
    assert result["unrelated"] == 20 and result["false_matches"] == 0


def test_every_computed_figure_matches_a_second_calculation():
    report = question_tree_eval.figures_run(per_program=1, seed=2)
    assert report["problems"] == []
    assert report["right"] == report["answers"] == 176


def test_gpa_rounds_halves_up():
    assert round_gpa(2.695 * 100, 100) == 2.70
    assert round_gpa(2.475 * 40, 40) == 2.48
    assert round_gpa(2.694 * 100, 100) == 2.69


def test_a_choice_shows_only_what_is_still_missing():
    student = _student(program="EE", term="202201", completed=["MATH 101", "MATH 102", "MATH 201"])
    table = advising_answers.answer("graduation.required", student, "", {}, "tr").details
    assert "MATH 201" not in table and "MATH 212 / MATH 202" in table


@pytest.mark.parametrize(("question", "error"), [("Ortalamamı yükseltmek istiyorum", "target_unknown"), ("5.00 olsun", "target_unknown")])
def test_an_unclear_target_is_asked_back(question, error):
    with pytest.raises(LookupError, match=error):
        advising_answers.answer("gpa.target", _student(), question, {}, "tr")


def test_failed_courses_earn_no_credit():
    assert not any(mongodb.earns_credit({"grade": g}) for g in ("F", "NA", "U", "W"))
    assert mongodb.earns_credit({"grade": "D"}) and mongodb.earns_credit({"grade": "S"})


LEAD = "Bu dönem **3.50** olmuyor: 15 SU'nun hepsinden A alsan bile GPA'n **2.76** olur."


@pytest.mark.parametrize("rewrite", [
    "Bu dönem **3.50** olur: 15 SU'nun hepsinden A alsan GPA'n **2.76** olur.",  # meaning turned round
    "Bu dönem **3.50** olmuyor: 15 SU'nun hepsinden A alsan bile GPA'n **2.86** olur.",  # another figure
    "Bu dönem **3.50** olmuyor: 15 SU'nun hepsinden A alsam bile GPA'm **2.76** olur.",  # wrong person
    LEAD + " Sana 18 SU almanı öneririm.",  # something added
    "", "Bu dönem olmuyor.",
])
def test_an_unfaithful_opening_sentence_is_not_shown(rewrite):
    lead = lead_writer.write(LEAD, "tr", lambda prompt: rewrite)
    assert (lead.text, lead.by_model, lead.status) == (LEAD, False, "rejected")


def test_a_faithful_opening_sentence_is_shown_and_a_failure_is_not():
    better = "Bu dönem **3.50** ne yazık ki olmuyor; 15 SU'nun hepsinden A alsan bile GPA'n **2.76** olur."
    assert lead_writer.write(LEAD, "tr", lambda prompt: better).text == better

    def broken(prompt):
        raise RuntimeError("down")

    assert lead_writer.write(LEAD, "tr", broken).status == "unavailable"


def test_trace_names_the_function_that_ran():
    answer_trace.begin()
    advising_answers.answer("gpa", _student(), "Bu dönem GPA'mı ne kadar yükseltebilirim?", {}, "tr")
    step = answer_trace.collect()[-1]
    assert step["file"] == "server/modules/advising_answers.py" and step["function"] == "gpa_raise"


def test_tree_is_for_developer_accounts_only():
    client = TestClient(main_module.app)
    assert client.get("/question-tree").status_code in {401, 403}
    assert client.get("/question-tree", headers=_headers("ogrenci@sabanciuniv.edu")).status_code == 403
    nodes = client.get("/question-tree", headers=_headers(main_module.ADMIN_USERNAME, "admin")).json()["nodes"]
    root = Path(__file__).resolve().parents[2]
    assert len(nodes) == 28
    for node in nodes:
        assert (root / node["engine"]["file"]).is_file() and node["engine"]["line"] > 0
        assert node["sources"]


def test_times_are_sent_with_their_zone():
    from datetime import datetime

    assert conversation_memory._utc_iso(datetime(2026, 12, 22, 9, 0)) == "2026-12-22T09:00:00+00:00"
    assert conversation_memory._utc_iso(None) is None

