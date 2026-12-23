"""Training-set loading and validation.

What: reads ``train.jsonl`` (one ``{"messages": [...]}`` object per line, TRL's conversational
format), validates every row and takes a seeded sample.
Used by: the Colab notebook; C-105 writes files in this format.
Notes: rows are rejected, not repaired. A dataset that fails validation stops the run before a GPU
hour is spent. ``dataset_fingerprint`` goes into ``run.json``.
"""

from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path
from typing import Any, Iterable

ROLES = {"system", "user", "assistant"}
# Turn markers inside content would fake a turn boundary (decision brief 2.3).
FORBIDDEN_IN_CONTENT = ("<|im_start|>", "<|im_end|>", "<|pad|>")


class DatasetError(ValueError):
    pass


def validate_row(row: Any, line_no: int = 0) -> None:
    where = f"line {line_no}" if line_no else "row"
    if not isinstance(row, dict) or not isinstance(row.get("messages"), list):
        raise DatasetError(f"{where}: expected an object with a 'messages' list")
    msgs = row["messages"]
    if len(msgs) < 2:
        raise DatasetError(f"{where}: needs at least a user and an assistant message")
    for i, m in enumerate(msgs):
        if not isinstance(m, dict) or set(m) - {"role", "content"} or "role" not in m or "content" not in m:
            raise DatasetError(f"{where}: message {i} must have exactly 'role' and 'content'")
        if m["role"] not in ROLES:
            raise DatasetError(f"{where}: message {i} has role {m['role']!r}")
        if not isinstance(m["content"], str) or not m["content"].strip():
            raise DatasetError(f"{where}: message {i} has empty content")
        for marker in FORBIDDEN_IN_CONTENT:
            if marker in m["content"]:
                raise DatasetError(f"{where}: message {i} contains the special token {marker}")
        if m["role"] == "system" and i != 0:
            raise DatasetError(f"{where}: a system message may only come first")
    if msgs[-1]["role"] != "assistant":
        raise DatasetError(f"{where}: the last message must be the assistant answer")
    body = [m["role"] for m in msgs if m["role"] != "system"]
    for a, b in zip(body, body[1:]):
        if a == b:
            raise DatasetError(f"{where}: two {a} messages in a row")
    if body[0] != "user":
        raise DatasetError(f"{where}: the first non-system message must be from the user")


def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with open(path, encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise DatasetError(f"line {line_no}: not JSON ({exc.msg})") from None
            validate_row(row, line_no)
            rows.append({"messages": row["messages"]})  # drop metadata: only messages are trained
    if not rows:
        raise DatasetError(f"{path}: no rows")
    return rows


def sample(rows: list[dict[str, Any]], max_rows: int | None, seed: int) -> list[dict[str, Any]]:
    rows = list(rows)
    random.Random(seed).shuffle(rows)
    return rows if max_rows is None else rows[:max_rows]


def dataset_fingerprint(rows: Iterable[dict[str, Any]]) -> str:
    h = hashlib.sha256()
    for row in rows:
        h.update(json.dumps(row["messages"], ensure_ascii=False, sort_keys=True).encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()[:16]
