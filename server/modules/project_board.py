"""What: the team's sprint board (sprints and tasks) stored in MongoDB.
Used by: routes/scrum.py, scripts/board_sync.py and main.py (first-run seed).
Notes: data/project/board.json is the copy that travels through Git. An empty database is filled
from it once; after that the database is the live board until someone exports it.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError

from modules import mongodb
from modules.config import DEGREE_DATA_DIR

Owner = Literal["selman", "korhan", "claude"]
Status = Literal["todo", "in_progress", "review", "blocked", "done"]
TaskType = Literal["decision", "run", "iteration", "buffer"]

SEED_PATH = Path(DEGREE_DATA_DIR) / "project" / "board.json"


class BoardError(ValueError):
    """A change that would leave the board inconsistent; `code` is stable for clients."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Task(_Model):
    title: str = Field(min_length=1, max_length=300)
    description: str = Field(default="", max_length=5000)
    done_when: str = Field(default="", max_length=1000)
    epic: str = Field(default="", max_length=60)
    type: TaskType = "iteration"
    status: Status = "todo"
    owners: list[Owner] = Field(default_factory=list, max_length=3)
    points: int = Field(default=0, ge=0, le=21)
    sprint: str | None = Field(default=None, max_length=40)
    depends_on: list[str] = Field(default_factory=list, max_length=20)

    @model_validator(mode="after")
    def _decisions_belong_to_people(self) -> "Task":
        self.owners = list(dict.fromkeys(self.owners))
        if self.type == "decision" and "claude" in self.owners:
            raise ValueError("decision_owner")
        return self


class Sprint(_Model):
    name: str = Field(min_length=1, max_length=80)
    goal: str = Field(default="", max_length=500)
    release: str = Field(default="", max_length=60)
    start: date | None = None
    end: date | None = None

    @model_validator(mode="after")
    def _dates_in_order(self) -> "Sprint":
        if self.start and self.end and self.end < self.start:
            raise ValueError("sprint_dates")
        return self


def _tasks():
    return mongodb.db["boardTasks"]


def _sprints():
    return mongodb.db["boardSprints"]


def _public(document: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in document.items() if key != "_id"}


def _id_order(task_id: str) -> tuple:
    return tuple(int(part) if part.isdigit() else part for part in re.split(r"(\d+)", task_id))


async def ensure_indexes() -> None:
    await _tasks().create_index([("id", ASCENDING)], unique=True)
    await _tasks().create_index([("sprint", ASCENDING)])
    await _sprints().create_index([("id", ASCENDING)], unique=True)


async def load() -> dict[str, Any]:
    sprints = [_public(row) async for row in _sprints().find({})]
    tasks = [_public(row) async for row in _tasks().find({})]
    # Undated sprints are plans for later: they go last.
    sprints.sort(key=lambda row: (row.get("start") or "9999", row["id"]))
    tasks.sort(key=lambda row: _id_order(row["id"]))
    return {"sprints": sprints, "tasks": tasks}


async def replace_all(board: dict[str, Any]) -> None:
    """Validate a whole board, then make it the live one."""
    sprints = [
        {"id": row["id"], **Sprint(**{k: v for k, v in row.items() if k != "id"}).model_dump(mode="json")}
        for row in board["sprints"]
    ]
    tasks = [
        {"id": row["id"], **Task(**{k: v for k, v in row.items() if k not in _TASK_META}).model_dump(mode="json")}
        for row in board["tasks"]
    ]
    known_sprints, known_tasks = {row["id"] for row in sprints}, {row["id"] for row in tasks}
    if len(known_sprints) != len(sprints) or len(known_tasks) != len(tasks):
        raise BoardError("duplicate_id")
    for task in tasks:
        if task["sprint"] and task["sprint"] not in known_sprints:
            raise BoardError("unknown_sprint")
        if not set(task["depends_on"]) <= known_tasks - {task["id"]}:
            raise BoardError("unknown_dependency")
    await ensure_indexes()
    await _tasks().delete_many({})
    await _sprints().delete_many({})
    if sprints:
        await _sprints().insert_many(sprints)
    if tasks:
        await _tasks().insert_many(tasks)


_TASK_META = {"id", "updated_at", "updated_by"}


async def seed_if_empty() -> None:
    await ensure_indexes()
    if await _tasks().find_one({}) or await _sprints().find_one({}) or not SEED_PATH.exists():
        return
    await replace_all(json.loads(SEED_PATH.read_text(encoding="utf-8")))


async def _check_references(task: Task, task_id: str | None = None) -> None:
    if task.sprint and not await _sprints().find_one({"id": task.sprint}):
        raise BoardError("unknown_sprint")
    if task_id in task.depends_on:
        raise BoardError("unknown_dependency")
    for dependency in task.depends_on:
        if not await _tasks().find_one({"id": dependency}):
            raise BoardError("unknown_dependency")


def _stamp(username: str) -> dict[str, str]:
    return {"updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "updated_by": username}


async def _insert_with_next_id(collection, prefix: str, document: dict[str, Any]) -> dict[str, Any]:
    """`T-1`, `T-2`, ... The unique index settles two people adding at the same moment."""
    for _ in range(5):
        used = [row["id"] async for row in collection.find({}, {"id": 1})]
        numbers = [int(match[1]) for value in used if (match := re.fullmatch(rf"{prefix}(\d+)", value))]
        candidate = {"id": f"{prefix}{max(numbers, default=0) + 1}", **document}
        try:
            await collection.insert_one(dict(candidate))
            return candidate
        except DuplicateKeyError:
            continue
    raise BoardError("busy")


async def create_task(task: Task, username: str) -> dict[str, Any]:
    await _check_references(task)
    return await _insert_with_next_id(_tasks(), "T-", {**task.model_dump(mode="json"), **_stamp(username)})


async def update_task(task_id: str, changes: dict[str, Any], username: str) -> dict[str, Any] | None:
    current = await _tasks().find_one({"id": task_id})
    if not current:
        return None
    fields = {key: value for key, value in _public(current).items() if key not in _TASK_META}
    merged = Task(**{**fields, **changes})
    await _check_references(merged, task_id)
    # Only the edited fields are written, so two people editing different fields both win.
    dumped = merged.model_dump(mode="json")
    await _tasks().update_one({"id": task_id}, {"$set": {**{key: dumped[key] for key in changes}, **_stamp(username)}})
    return _public(await _tasks().find_one({"id": task_id}))


async def delete_task(task_id: str) -> bool:
    deleted = (await _tasks().delete_one({"id": task_id})).deleted_count > 0
    if deleted:
        await _tasks().update_many({"depends_on": task_id}, {"$pull": {"depends_on": task_id}})
    return deleted


async def create_sprint(sprint: Sprint) -> dict[str, Any]:
    return await _insert_with_next_id(_sprints(), "S", sprint.model_dump(mode="json"))


async def update_sprint(sprint_id: str, changes: dict[str, Any]) -> dict[str, Any] | None:
    current = await _sprints().find_one({"id": sprint_id})
    if not current:
        return None
    merged = Sprint(**{**{k: v for k, v in _public(current).items() if k != "id"}, **changes})
    await _sprints().update_one({"id": sprint_id}, {"$set": merged.model_dump(mode="json")})
    return {"id": sprint_id, **merged.model_dump(mode="json")}


async def delete_sprint(sprint_id: str) -> bool:
    """Remove a sprint; its tasks go back to the backlog instead of disappearing."""
    deleted = (await _sprints().delete_one({"id": sprint_id})).deleted_count > 0
    if deleted:
        await _tasks().update_many({"sprint": sprint_id}, {"$set": {"sprint": None}})
    return deleted
