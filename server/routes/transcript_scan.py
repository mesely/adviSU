"""What: courses from a pictured transcript (a scan, a photo saved as PDF).
Used by: frontend/src/components/transcript/ScanReview.tsx.
Notes: the browser reads the picture; only its lines arrive here. The first call returns a draft and stores
nothing, the second stores what the student confirmed. The lines themselves are never stored or logged.
"""

from __future__ import annotations

import asyncio
from typing import Annotated, Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field, field_validator

from modules import curriculum_registry, mongodb, transcript_import, transcript_scan
from modules.transcript_parser import ALL_GRADES, GRADE_POINTS, ParsedTranscript, TranscriptCourse
from routes.deps import authorize_user

router = APIRouter(prefix="/users/{username}/transcript/scan", tags=["transcript"])

Line = Annotated[str, Field(max_length=400)]


class ScanLines(BaseModel):
    pages: list[Annotated[list[Line], Field(max_length=250)]] = Field(min_length=1, max_length=20)


class ConfirmedCourse(BaseModel):
    code: str = Field(pattern=r"^[A-Z]{2,6} \d{3,5}[A-Z]{0,2}$")
    grade: str

    @field_validator("grade")
    @classmethod
    def _known_grade(cls, value: str) -> str:
        if value not in ALL_GRADES:
            raise ValueError("unknown grade")
        return value


class ConfirmedScan(BaseModel):
    filename: str = Field(default="transcript.pdf", max_length=200)
    courses: list[ConfirmedCourse] = Field(min_length=1, max_length=150)
    program: str | None = Field(default=None, max_length=12)
    first_term: str | None = Field(default=None, pattern=r"^\d{6}$")


@router.post("")
async def read_lines(username: str, payload: ScanLines, request: Request) -> dict[str, Any]:
    authorize_user(request, username)
    draft = await asyncio.to_thread(transcript_scan.read_scan, payload.pages)
    if not draft.rows:
        raise HTTPException(status_code=422, detail="No courses were recognised in this transcript")
    return {
        "courses": [
            {
                "code": row.code, "title": row.title, "grade": row.grade, "term": row.term, "su_credits": row.credit,
                "checks": row.checks, "page": row.page, "first_line": row.first_line, "last_line": row.last_line,
            }
            for row in draft.rows
        ],
        "gpa": draft.gpa,
        "reported_gpa": draft.reported_gpa,
        "program": draft.program,
        "first_term": draft.first_term,
    }


@router.post("/confirm")
async def save_confirmed(username: str, payload: ConfirmedScan, request: Request) -> dict[str, Any]:
    authorize_user(request, username)
    courses = list({
        item.code: TranscriptCourse(
            course_code=item.code, title="", grade=item.grade, su_credits=0.0, ects=0.0, term="",
            counts_in_gpa=item.grade in GRADE_POINTS,
        )
        for item in payload.courses
    }.values())
    applied = await mongodb.apply_transcript_courses(username, courses)
    # The average follows from the saved courses and the catalogue's credits, not from the picture.
    gpa = (await mongodb.compute_gpa(username))["gpa"]
    summary = await mongodb.save_transcript(
        username, filename=payload.filename, content_type="application/pdf", pdf_bytes=b"",
        parsed=ParsedTranscript(courses=courses, gpa=gpa, warnings=["Read from a picture and confirmed by the student."]),
    )
    major_update, entry_term = await transcript_import.update_profile(
        username,
        major=_known_program(payload.program),
        first_term=payload.first_term,
        certain=False,
        read_profile=mongodb.get_academic_profile,
        write_profile=mongodb.set_academic_profile,
    )
    return {
        "summary": summary,
        "entry_term": entry_term,
        "matched_course_codes": applied["matched"],
        "unmatched_course_codes": applied["unmatched"],
        "courses": applied["courses"],
        "profile_major_update": major_update,
    }


def _known_program(code: str | None) -> str | None:
    known = {(row.get("program") or "").upper() for row in curriculum_registry.majors()}
    return code.upper() if code and code.upper() in known else None
