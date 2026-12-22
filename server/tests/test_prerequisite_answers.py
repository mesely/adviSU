"""Prerequisite questions in the chat are answered from the official SUIS catalog records."""
from __future__ import annotations

import unicodedata

import pytest

from modules import catalog_prerequisites, official_lookup


@pytest.mark.parametrize("question", [
    "CS 412 dersinin önkoşulu nedir?",
    "cs412 ön koşulları neler",
    "CS 412 önşartı var mı",
    "cs 412 onkosulu ne",
    "CS 412 almak için ne gerekiyor?",
    "CS 412 için hangi dersler önkoşul?",
    unicodedata.normalize("NFD", "CS 412 önkoşulu nedir?"),
])
def test_turkish_wordings_get_the_complete_official_rule(question):
    answer = official_lookup.prerequisite_lookup(question, language="tr")
    assert answer is not None
    assert "(MATH 201 veya MATH 212) ve MATH 203" in answer.body
    assert answer.sources == ["course_prerequisite:CS 412"]


@pytest.mark.parametrize("question", [
    "What are the prerequisites of CS 412?",
    "Does CS 412 have a prerequisite?",
    "Is there a prerequisite for CS 412?",
    "What do I need before taking CS 412?",
])
def test_english_wordings_get_the_complete_official_rule(question):
    answer = official_lookup.prerequisite_lookup(question, language="en")
    assert answer is not None
    assert "(MATH 201 or MATH 212) and MATH 203" in answer.body


@pytest.mark.parametrize("question", [
    "CS 201 hangi derslerin önkoşulu?",
    "CS 201 hangi dersler için önkoşul?",
    "Which courses require CS 201 as a prerequisite?",
    "CS 201 is a prerequisite for which courses?",
])
def test_the_opposite_question_is_not_answered_with_the_course_own_rule(question):
    assert official_lookup.prerequisite_lookup(question) is None


def test_two_courses_show_both_rules():
    answer = official_lookup.prerequisite_lookup("CS 455'in önkoşulu CS 412 mi?")
    assert "CS 415 veya CS 412" in answer.body
    assert answer.sources == ["course_prerequisite:CS 455", "course_prerequisite:CS 412"]


def test_credit_minimum_no_prerequisite_and_unknown_are_three_different_answers():
    credits = official_lookup.prerequisite_lookup("SPS 303 önkoşulu nedir?")
    assert "58 tamamlanmış SU kredisi" in credits.body
    none = official_lookup.prerequisite_lookup("IF 100 önkoşulu var mı?")
    assert "önkoşulu yok" in none.body and none.confidence_status == "verified"
    unknown = official_lookup.prerequisite_lookup("ECON 204 önkoşulu ne?")
    assert "doğrulayamadım" in unknown.body and unknown.confidence_status == "cannot_verify"


def test_every_verified_record_is_stated_with_all_its_courses():
    checked = 0
    for record in catalog_prerequisites.load_prerequisites().values():
        if record.get("status") != "verified":
            continue
        line, _, source = official_lookup._prerequisite_line(record["course_id"], "en")
        assert source == f"course_prerequisite:{record['course_id']}"
        for course in catalog_prerequisites.tree_courses(record["prerequisite_tree"]):
            assert course in line, record["course_id"]
        checked += 1
    assert checked > 600
