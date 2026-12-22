"""What: REST API of the team's sprint board (`/scrum` in the web app).
Used by: frontend/src/screens/ScrumPage.tsx.
Notes: administrators only. The rules live in modules/project_board.py.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Body, HTTPException, Request
from pydantic import ValidationError

from modules import project_board
from modules.project_board import BoardError, Sprint, Task
from routes.deps import authorize_admin

router = APIRouter(prefix="/scrum", tags=["scrum"])


def _rejected(exc: ValidationError | BoardError) -> HTTPException:
    if isinstance(exc, BoardError):
        return HTTPException(status_code=422, detail=exc.code)
    # "Value error, sprint_dates" -> "sprint_dates"; other messages name a field, never its value.
    first = exc.errors(include_input=False, include_url=False)[0]
    message = str(first["msg"])
    code = message.removeprefix("Value error, ") if first["type"] == "value_error" else "invalid_field"
    return HTTPException(status_code=422, detail=code)


def _found(value: Any) -> Any:
    if not value:
        raise HTTPException(status_code=404, detail="not_found")
    return value


@router.get("/board")
async def read_board(request: Request):
    authorize_admin(request)
    return await project_board.load()


@router.post("/tasks", status_code=201)
async def create_task(request: Request, payload: dict[str, Any] = Body(...)):
    user = authorize_admin(request)
    try:
        return await project_board.create_task(Task(**payload), user.username)
    except (ValidationError, BoardError) as exc:
        raise _rejected(exc) from exc


@router.patch("/tasks/{task_id}")
async def update_task(request: Request, task_id: str, payload: dict[str, Any] = Body(...)):
    user = authorize_admin(request)
    try:
        return _found(await project_board.update_task(task_id, payload, user.username))
    except (ValidationError, BoardError) as exc:
        raise _rejected(exc) from exc


@router.delete("/tasks/{task_id}", status_code=204)
async def delete_task(request: Request, task_id: str):
    authorize_admin(request)
    _found(await project_board.delete_task(task_id))


@router.post("/sprints", status_code=201)
async def create_sprint(request: Request, payload: dict[str, Any] = Body(...)):
    authorize_admin(request)
    try:
        return await project_board.create_sprint(Sprint(**payload))
    except (ValidationError, BoardError) as exc:
        raise _rejected(exc) from exc


@router.patch("/sprints/{sprint_id}")
async def update_sprint(request: Request, sprint_id: str, payload: dict[str, Any] = Body(...)):
    authorize_admin(request)
    try:
        return _found(await project_board.update_sprint(sprint_id, payload))
    except (ValidationError, BoardError) as exc:
        raise _rejected(exc) from exc


@router.delete("/sprints/{sprint_id}", status_code=204)
async def delete_sprint(request: Request, sprint_id: str):
    authorize_admin(request)
    _found(await project_board.delete_sprint(sprint_id))
