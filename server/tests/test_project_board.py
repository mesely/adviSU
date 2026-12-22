from __future__ import annotations

import asyncio
import json

import pytest
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient

import main as main_module
from modules import mongodb, project_board
from modules.auth import issue_token


def _headers(role: str = "admin") -> dict[str, str]:
    token, _ = issue_token(role, role)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(mongodb, "db", AsyncMongoMockClient()["board_test"])
    asyncio.run(project_board.seed_if_empty())
    return TestClient(main_module.app, headers=_headers())


def _board(client) -> dict:
    return client.get("/scrum/board").json()


def _task(client, task_id: str) -> dict:
    return next(task for task in _board(client)["tasks"] if task["id"] == task_id)


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/scrum/board"),
        ("POST", "/scrum/tasks"),
        ("PATCH", "/scrum/tasks/C-101"),
        ("DELETE", "/scrum/tasks/C-101"),
        ("POST", "/scrum/sprints"),
        ("PATCH", "/scrum/sprints/S1"),
        ("DELETE", "/scrum/sprints/S1"),
    ],
)
def test_board_is_closed_to_students_and_visitors(client, method, path):
    body = None if method in {"GET", "DELETE"} else {"title": "x", "name": "x"}
    assert client.request(method, path, json=body, headers=_headers("student")).status_code == 403
    assert client.request(method, path, json=body, headers={"Authorization": ""}).status_code == 401


def test_first_run_loads_the_committed_board_in_date_order(client):
    board = _board(client)
    seed = json.loads(project_board.SEED_PATH.read_text(encoding="utf-8"))
    assert {task["id"] for task in board["tasks"]} == {task["id"] for task in seed["tasks"]}
    assert [sprint["id"] for sprint in board["sprints"]][:3] == ["S0", "S1", "S2"]
    assert "_id" not in board["tasks"][0]


def test_seed_never_overwrites_a_live_board(client):
    client.patch("/scrum/tasks/C-101", json={"status": "in_progress"})
    asyncio.run(project_board.seed_if_empty())
    assert _task(client, "C-101")["status"] == "in_progress"


def test_create_assign_move_and_delete_a_task(client):
    created = client.post("/scrum/tasks", json={"title": "  Yeni görev ", "owners": ["korhan", "korhan"], "depends_on": ["C-101"]})
    assert created.status_code == 201
    task = created.json()
    assert (task["id"], task["title"], task["owners"], task["sprint"]) == ("T-1", "Yeni görev", ["korhan"], None)
    assert client.post("/scrum/tasks", json={"title": "b"}).json()["id"] == "T-2"

    moved = client.patch("/scrum/tasks/T-1", json={"sprint": "S2", "status": "review", "owners": ["claude", "selman"]}).json()
    assert (moved["sprint"], moved["status"], moved["owners"]) == ("S2", "review", ["claude", "selman"])
    assert moved["updated_by"] == "admin" and moved["title"] == "Yeni görev"

    assert client.delete("/scrum/tasks/T-1").status_code == 204
    assert client.delete("/scrum/tasks/T-1").status_code == 404
    assert client.patch("/scrum/tasks/T-1", json={"status": "done"}).status_code == 404


def test_deleting_a_task_clears_it_from_dependencies(client):
    assert "C-101" in _task(client, "C-102")["depends_on"]
    client.delete("/scrum/tasks/C-101")
    assert "C-101" not in _task(client, "C-102")["depends_on"]


@pytest.mark.parametrize(
    ("payload", "code"),
    [
        ({"title": ""}, "invalid_field"),
        ({"title": "x", "owners": ["someone"]}, "invalid_field"),
        ({"title": "x", "surprise": 1}, "invalid_field"),
        ({"title": "x", "sprint": "S99"}, "unknown_sprint"),
        ({"title": "x", "depends_on": ["NOPE"]}, "unknown_dependency"),
        ({"title": "x", "type": "decision", "owners": ["claude"]}, "decision_owner"),
    ],
)
def test_invalid_tasks_are_refused_with_a_stable_code(client, payload, code):
    response = client.post("/scrum/tasks", json=payload)
    assert (response.status_code, response.json()["detail"]) == (422, code)


def test_claude_cannot_take_over_a_decision_and_a_task_cannot_wait_for_itself(client):
    assert client.patch("/scrum/tasks/D-01", json={"owners": ["claude"]}).json()["detail"] == "decision_owner"
    assert client.patch("/scrum/tasks/C-101", json={"type": "decision"}).json()["detail"] == "decision_owner"
    assert client.patch("/scrum/tasks/C-101", json={"depends_on": ["C-101"]}).json()["detail"] == "unknown_dependency"
    assert client.patch("/scrum/tasks/C-101", json={"id": "X"}).status_code == 422
    assert _task(client, "D-01")["owners"] == ["selman"]


def test_sprint_dates_can_be_edited_and_must_be_in_order(client):
    updated = client.patch("/scrum/sprints/S1", json={"end": "2027-01-04", "goal": "Yeni hedef"}).json()
    assert (updated["start"], updated["end"], updated["goal"]) == ("2026-12-25", "2027-01-04", "Yeni hedef")
    response = client.patch("/scrum/sprints/S1", json={"end": "2026-12-01"})
    assert (response.status_code, response.json()["detail"]) == (422, "sprint_dates")
    assert client.patch("/scrum/sprints/S99", json={"goal": "x"}).status_code == 404


def test_new_sprint_gets_the_next_number_and_deleting_it_keeps_its_tasks(client):
    sprint = client.post("/scrum/sprints", json={"name": "Sprint 6", "start": "2027-01-29", "end": "2027-02-05"}).json()
    assert sprint["id"] == "S6"
    client.patch("/scrum/tasks/C-101", json={"sprint": "S6"})
    assert client.delete("/scrum/sprints/S6").status_code == 204
    assert _task(client, "C-101")["sprint"] is None


def test_export_then_import_round_trips(client, monkeypatch):
    client.patch("/scrum/tasks/C-101", json={"status": "review"})
    exported = _board(client)
    monkeypatch.setattr(mongodb, "db", AsyncMongoMockClient()["another_developer"])
    asyncio.run(project_board.replace_all(exported))
    assert _task(client, "C-101")["status"] == "review"
    assert len(_board(client)["tasks"]) == len(exported["tasks"])


def test_import_refuses_a_broken_file_before_touching_the_live_board(client):
    board = _board(client)
    broken = {**board, "tasks": [{**board["tasks"][0], "sprint": "S99"}]}
    with pytest.raises(project_board.BoardError):
        asyncio.run(project_board.replace_all(broken))
    assert len(_board(client)["tasks"]) == len(board["tasks"])
