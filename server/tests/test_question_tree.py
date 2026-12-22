"""The question tree: structure, recognition, computed answers and what the model may change."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import main as main_module
from evaluation import question_tree_eval
from modules import (
    advising_answers, answer_trace, conversation_memory, graduation_roadmap, lead_writer, mongodb, question_tree, schedule_planner,
)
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


@pytest.mark.parametrize(("computed", "rewrite"), [  # all three were shown on the live site once
    ("**3** seçmeli dersin yerine, krediyi değiştirmeyen ve çakışmayan birer ders buldum.",
     "**3** seçmeli dersin yerine, krediyi değiştirmeyen ve çakışmayan birer ders bulursan."),
    ("Kalan zorunlu derslerinden **2** tanesini bu dönem alabilirsin, **3** tanesi için beklemen gerekiyor.",
     "Kalan zorunlu derslerinden **2** tanesini bu dönem alırsan, **3** tanesi için beklemen gerekiyor."),
    ("Bu 5 dersi, saatleri çakışmayan dersler arasından seçtim. **2** tanesi zorunlu.",
     "Bu 5 dersi, saatleri çakışmayan dersler arasından alırsan, **2** tanesi zorunlu."),
])
def test_a_changed_condition_or_verb_is_not_shown(computed, rewrite):
    assert lead_writer.write(computed, "tr", lambda prompt: rewrite).status == "rejected"


def test_the_plan_starts_with_the_courses_recommended_for_this_term():
    record = (
        "AL 102,CIP 101N,CS 201,CS 204,CS 300,CS 303,CS 306,HIST 191,HIST 192,HUM 201,IF 100,MATH 101,MATH 102,MATH 201,"
        "MATH 203,MATH 204,NS 101,NS 102,PROJ 201,SPS 101,SPS 102,TLL 101,TLL 102"
    ).split(",")
    _, timetable = schedule_planner.plan_term("CS", "202301", record)
    plan = graduation_roadmap.build("CS", "202301", record)
    this_term = [lecture.course_id for lecture, _ in timetable.placed]
    first = [code for code, _ in plan.terms[0].courses]
    assert first[:len(this_term)] == this_term
    assert not schedule_planner.build_timetable(first).unplaced


_FIRST_YEAR = (
    "MATH 101,NS 101,SPS 101,IF 100,TLL 101,HIST 191,AL 102,CIP 101N,MATH 102,NS 102,SPS 102,TLL 102,HIST 192"
).split(",")


@pytest.mark.parametrize("record", [[], ["CS 201", "HIST 191", "MATH 101"], _FIRST_YEAR[:5], _FIRST_YEAR[:11]])
def test_a_first_year_student_gets_one_terms_load_without_a_long_search(record, monkeypatch):
    # Every section of every first-year course used to be combined: the live site went down.
    builds = []
    build = schedule_planner.build_timetable
    monkeypatch.setattr(schedule_planner, "build_timetable", lambda *a, **k: builds.append(1) or build(*a, **k))
    _, timetable = schedule_planner.plan_term("CS", "202301", record)
    assert 15 <= timetable.placed_su_credits <= schedule_planner.MAX_TERM_SU
    assert len(builds) < 100
    sections = timetable.all_sections
    assert not any(a.conflicts_with(b) for i, a in enumerate(sections) for b in sections[i + 1:])


def test_four_courses_means_four_for_a_first_year_student_too():
    _, timetable = schedule_planner.plan_term("CS", "202301", [], target_courses=4, minimum_su_credits=0)
    assert len(timetable.placed) == 4


def test_free_electives_come_from_near_the_students_field():
    from modules import course_planner  # an economics student was once offered BIO 335 and basic Turkish
    near = [course_planner.elective_distance("ECON", "202301", c) for c in ("ECON 310", "PSY 201", "BIO 335", "TUR 101")]
    assert near == [0, 1, 2, 3]
    plan = graduation_roadmap.build("ECON", "202301", _FIRST_YEAR)
    assert plan.closes and not {"BIO 335", "TUR 101"} & {c for t in plan.terms for c, _ in t.courses}


def test_the_trace_looks_up_an_engine_once(monkeypatch):
    answer_trace.location.cache_clear()
    answer_trace.begin()
    graduation_roadmap._build.cache_clear()
    graduation_roadmap.build("ECON", "202301", _FIRST_YEAR)
    info = answer_trace.location.cache_info()
    assert info.misses < 20  # it once read the source file 12,000 times for one plan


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



_TOPIC = {"graduation": "graduation_planning", "roadmap": "graduation_roadmap", "term": "weekly_schedule", "gpa": "gpa_planning"}


def test_a_suggested_question_reaches_its_own_node_from_anywhere_it_is_offered():
    for item in question_tree.tree()["nodes"]:
        root = item["id"].split(".")[0]
        topics = [_TOPIC[root]] if item.get("needs_topic") else [None, *_TOPIC.values(), "category_courses"]
        if root == "graduation":  # still offered after the elective list, which has its own topic
            topics.append("category_courses")
        for topic in topics:
            for text in item["question"].values():
                assert question_tree.match(text, {"active_topic": topic}).id == item["id"], (text, topic)


@pytest.mark.parametrize(("question", "topic", "node"), [
    ("bu donem hangi dersleri almaliyim", "graduation_planning", "term"),
    ("How many semesters do I need to graduate?", "gpa_planning", "graduation.terms"),
    ("How many credits do I still need to graduate?", "weekly_schedule", "graduation"),
])
def test_a_new_main_question_is_not_taken_for_a_follow_up(question, topic, node):
    assert question_tree.match(question, {"active_topic": topic}).id == node


def test_students_may_read_the_questions_but_not_the_code_behind_them():
    client = TestClient(main_module.app)
    assert client.get("/question-tree/questions").status_code == 401
    response = client.get("/question-tree/questions", headers=_headers("some.student"))
    assert response.status_code == 200
    assert len(response.json()["nodes"]) == 28
    assert all(set(node) == {"id", "parent", "question"} for node in response.json()["nodes"])
