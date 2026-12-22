"""Reading a pictured transcript. Every line below is made up; the misreadings are the ones measured on real scans."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import main as main_module
from modules import mongodb
from modules.auth import issue_token
from modules.transcript_scan import read_grade, read_scan

SUIS = [
    "Fall 2022-2023 Status : Active / Level : Undergraduate Program : Programs of Management (SBS)",
    "COURSE CODE COURSE TITLE LEVEL GRADE CREDIT ECTS STATUS",
    "Cs 201 Programming Fundamentals uG B 3.00 6.00",
    "MATH l01 Calculus | UG Cc 3.00 6.00 Repeated",
    "Standing: Satisfactory",
    "Term * 2.50 6.00 12.00",
    "Cumulative 2.50 6.00 12.00",
    "Term",
    "Status : Active / Level : Undergraduate",
    "Bipring 2022:2023 Program : Computer Science and Engineering (FENS)",
    "MATH 101 Calculus | UG A 3.00 6.00",
    "CS 204 Advanced Programming UG Ww 0.00 0.00",
    "Term * 4.00 3.00 6.00",
    "Cumulative 3.50 6.00 12.00",
]


def by_code(pages: list[list[str]]) -> dict:
    return {row.code: row for row in read_scan(pages).rows}


def test_suis_picture_keeps_the_latest_grade_and_drops_withdrawals():
    draft = read_scan([SUIS])
    assert [(r.code, r.grade, r.term) for r in draft.rows] == [
        ("CS 201", "B", "Fall 2022-2023"), ("MATH 101", "A", "Spring 2022-2023"),
    ]
    assert all(row.checks == [] for row in draft.rows)
    assert (draft.gpa, draft.reported_gpa, draft.program, draft.first_term) == (3.5, 3.5, "CS", "202201")
    assert (draft.rows[1].page, draft.rows[1].first_line) == (0, 10)


def test_a_grade_that_breaks_the_term_average_is_marked():
    lines = [line.replace("uG B 3.00", "uG A 3.00") for line in SUIS]
    assert by_code([lines])["CS 201"].checks == ["grade"]


def test_quality_points_correct_the_grade_and_mark_it():
    row = by_code([[
        "Fall 2022-2023 / Status: Active / Level: Undergraduate",
        "CS 201 Programming Fundamentals UG A 3.00 11.10 6.00",
        "MATH 101 Calculus I UG B+ 3.00 9.90 6.00",
        "CS 204 Advanced Programming UG 3.00 6.00 Registered",
    ]])
    assert set(row) == {"CS 201", "MATH 101"}
    assert (row["CS 201"].grade, row["CS 201"].checks) == ("A-", ["grade"])
    assert (row["MATH 101"].grade, row["MATH 101"].checks) == ("B+", [])


def test_edevlet_picture_with_turkish_letters_lost():
    draft = read_scan([[
        "* (Computer Sciences And Engineering Pr.) (Entry Type) (OSYM)",
        "2022-2023 Giiz Donemi Dersin Statiisii Ogretim Dili AKTS Not Puan",
        "CS 201 Bilgisayarlara Giris Z Ing. 3 2 3 6 B+ 9.9 G",
        "(Programming Fundamentals)",
        "MATH 101 Diferansiyel ve Integral Hesap | z Ing. 3 | 3 6 A- 111 G",
        "(Calculus I)",
        "DNO:3.50 GNO:3.50 TUK:6 TAKTS:12",
        "2023-2024 Bahar doneminde aldigi CS 204 dersinin yerine",
    ]])
    assert [(r.code, r.grade, r.term, r.checks) for r in draft.rows] == [
        ("CS 201", "B+", "Fall 2022-2023", []), ("MATH 101", "A-", "Fall 2022-2023", []),
    ]
    assert draft.program == "CS"


def test_an_unreadable_row_stays_visible():
    rows = read_scan([[
        "Fall 2022-2023 / Status: Active / Level: Undergraduate",
        "[5 204 Advanced Programming UG B 3.00 9.00 6.00",
        "MATH 101 Calculus I UG ?? 3.0O 6.",
    ]]).rows
    assert (rows[0].code, rows[0].grade, rows[0].checks) == ("CS 204", "B", ["code"])
    assert (rows[1].code, rows[1].grade, rows[1].checks) == ("MATH 101", "", ["grade"])


@pytest.mark.parametrize(("token", "expected"), [
    ("A-", ("A-", True)), ("A—", ("A-", True)), ("Cc", ("C", True)), ("w", ("W", True)), ("Ss", ("S", True)),
    ("Bt", ("B+", False)), ("8", ("B", False)), ("©", ("C", False)), ("UG", ("", False)), ("9", ("", False)),
])
def test_grades_are_read_or_left_open(token, expected):
    assert read_grade(token) == expected


# --- the endpoints --------------------------------------------------------------------------------


def _headers(username: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {issue_token(username, 'student')[0]}"}


def _forbid_writes(monkeypatch):
    async def fail(*_args, **_kwargs):
        raise AssertionError("a draft must not be stored")
    for name in ("apply_transcript_courses", "save_transcript", "set_academic_profile"):
        monkeypatch.setattr(mongodb, name, fail)


def test_the_draft_is_returned_and_not_stored(monkeypatch):
    _forbid_writes(monkeypatch)
    response = TestClient(main_module.app).post(
        "/users/student/transcript/scan", headers=_headers("student"), json={"pages": [SUIS]},
    )
    assert response.status_code == 200
    assert [c["code"] for c in response.json()["courses"]] == ["CS 201", "MATH 101"]


def test_another_students_scan_and_a_page_without_courses_are_refused(monkeypatch):
    _forbid_writes(monkeypatch)
    client = TestClient(main_module.app)
    for path, body in (("scan", {"pages": [SUIS]}), ("scan/confirm", {"courses": [{"code": "CS 201", "grade": "A"}]})):
        assert client.post(f"/users/other/transcript/{path}", headers=_headers("student"), json=body).status_code == 403
    empty = client.post("/users/student/transcript/scan", headers=_headers("student"), json={"pages": [["hello"]]})
    assert empty.status_code == 422
    bad = client.post("/users/student/transcript/scan/confirm", headers=_headers("student"),
                      json={"courses": [{"code": "CS 201", "grade": "Z"}]})
    assert bad.status_code == 422


def test_confirming_saves_what_the_student_kept(monkeypatch):
    seen: dict = {}

    async def apply(_username, courses):
        seen["courses"] = [(c.course_code, c.grade) for c in courses]
        return {"matched": ["CS 201"], "unmatched": [], "courses": []}

    async def save(_username, *, filename, content_type, pdf_bytes, parsed):
        seen["stored_bytes"] = pdf_bytes
        return {"filename": filename, "gpa": parsed.gpa, "course_count": len(parsed.courses)}

    async def gpa(_username):
        return {"gpa": 3.3}

    async def profile(_username):
        return {}

    async def write(_username, values):
        seen.setdefault("profile", []).append(values)

    for name, fake in (("apply_transcript_courses", apply), ("save_transcript", save), ("compute_gpa", gpa),
                       ("get_academic_profile", profile), ("set_academic_profile", write)):
        monkeypatch.setattr(mongodb, name, fake)
    response = TestClient(main_module.app).post(
        "/users/student/transcript/scan/confirm", headers=_headers("student"),
        json={"courses": [{"code": "CS 201", "grade": "B+"}], "program": "CS", "first_term": "202201"},
    )
    assert response.status_code == 200
    body = response.json()
    assert seen == {"courses": [("CS 201", "B+")], "stored_bytes": b"", "profile": [{"major": "CS"}]}
    assert body["summary"]["gpa"] == 3.3
    # The entry term from a picture is always confirmed by the student.
    assert (body["entry_term"]["curriculum_term"], body["entry_term"]["saved"]) == ("202201", False)
