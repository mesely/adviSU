"""What: the question tree: its questions for the chat, and the code behind every node for `/dev/questions`.
Used by: frontend/src/lib/question-tree.ts (suggestions) and frontend/src/screens/QuestionTreePage.tsx.
Notes: the code view is for developer accounts only. File, function and line are read from the running code, so they cannot
drift from it; the questions and ideal answers come from data/question_tree/tree.json.
"""

from __future__ import annotations

import importlib

from fastapi import APIRouter, Request

from modules import advising_answers, answer_trace, question_tree
from modules.config import LEAD_WRITER_CHOICES
from routes.deps import authorize_developer, principal

router = APIRouter(prefix="/question-tree", tags=["question-tree"])

SOURCE_PATHS = {
    "degree_requirements": "data/degree_requirements/",
    "schedule": "data/schedule/",
    "prerequisites": "data/prerequisites/202601.jsonl",
    "course_catalog": "data/course_catalog/current.jsonl",
    "student_courses": "MongoDB: user_courses",
}


def _engine(item: dict) -> dict:
    handler = advising_answers.HANDLERS.get(item["id"])
    if handler is None:
        module, name = item["code"].split(":")
        handler = getattr(importlib.import_module(module), name)
    return answer_trace.location(handler)


def payload() -> dict:
    nodes = []
    for item in question_tree.tree()["nodes"]:
        nodes.append({
            "id": item["id"], "parent": item["parent"], "question": item["question"],
            "engine": _engine(item), "sources": [SOURCE_PATHS[s] for s in item["sources"]],
            # Only these answers may hand their opening sentence to a model, and only when that is switched on.
            "model_role": "lead" if LEAD_WRITER_CHOICES and item["id"] in advising_answers.HANDLERS else "none",
            "ideal_answer": item["ideal_answer"],
        })
    return {"nodes": nodes}


@router.get("")
async def read_tree(request: Request):
    authorize_developer(request)
    return payload()


@router.get("/questions")
async def read_questions(request: Request):
    """The questions alone, for the suggestions under an answer. Any signed-in student."""
    principal(request)
    return {"nodes": [{key: item[key] for key in ("id", "parent", "question")} for item in question_tree.tree()["nodes"]]}
