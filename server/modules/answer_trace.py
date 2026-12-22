"""What: records which code, data and model really produced one answer, for the development site.
Used by: main.py (starts it, attaches it to developer accounts' answers) and the ``@traced`` engines.
Notes: only file, function, line, a fixed label and a count are kept; never question text, student data
or model output. Without an active recording the decorator does nothing.
"""

from __future__ import annotations

import inspect
from contextvars import ContextVar
from functools import lru_cache, wraps
from pathlib import Path
from typing import Any, Callable

RULE, DATA, SEARCH, MODEL = "rule", "data", "search", "model"
_SERVER = Path(__file__).resolve().parents[1]
_CURRENT: ContextVar[list[dict[str, Any]] | None] = ContextVar("advisu_answer_trace", default=None)


def begin() -> None:
    _CURRENT.set([])


@lru_cache(maxsize=256)  # an engine may run thousands of times for one answer
def location(function: Callable) -> dict[str, Any]:
    """Repository path, function name and line of a function."""
    function = inspect.unwrap(function)
    path = Path(inspect.getsourcefile(function) or "").resolve()
    # The Docker image holds the server folder's content under another name; the repository path is shown.
    file = path.relative_to(_SERVER).as_posix() if path.is_relative_to(_SERVER) else path.name
    return {"file": f"server/{file}", "function": function.__qualname__, "line": function.__code__.co_firstlineno}


def record(kind: str, tr: str, en: str, function: Callable | None = None, **extra: Any) -> None:
    steps = _CURRENT.get()
    if steps is None:
        return
    where = location(function) if function else {}
    for step in steps:
        if where and step.get("file") == where["file"] and step.get("function") == where["function"]:
            step["count"] += 1
            return
    steps.append({"kind": kind, "label": {"tr": tr, "en": en}, "count": 1, **where, **extra})


def traced(kind: str, tr: str, en: str) -> Callable:
    """Record the calls of an engine function that gave a result while an answer is produced."""

    def decorate(function: Callable) -> Callable:
        if inspect.iscoroutinefunction(function):
            @wraps(function)
            async def run_async(*args: Any, **kwargs: Any) -> Any:
                result = await function(*args, **kwargs)
                if result is not None:
                    record(kind, tr, en, function)
                return result
            return run_async

        @wraps(function)
        def run(*args: Any, **kwargs: Any) -> Any:
            result = function(*args, **kwargs)
            if result is not None:
                record(kind, tr, en, function)
            return result
        return run

    return decorate


def collect() -> list[dict[str, Any]]:
    return [dict(step) for step in _CURRENT.get() or []]
