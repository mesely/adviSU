"""Resume helper: find the newest trainer checkpoint on Drive.

What: returns the ``checkpoint-<step>`` folder with the highest step that has trainer state.
Used by: the notebook, so a disconnected runtime resumes instead of starting over.
Notes: a folder without ``trainer_state.json`` is a half-written save (disconnect mid-save) and is
skipped.
"""

from __future__ import annotations

import re
from pathlib import Path

_STEP = re.compile(r"^checkpoint-(\d+)$")


def last_checkpoint(directory: str | Path) -> str | None:
    root = Path(directory)
    if not root.is_dir():
        return None
    best: tuple[int, Path] | None = None
    for child in root.iterdir():
        match = _STEP.match(child.name)
        if not match or not child.is_dir() or not (child / "trainer_state.json").is_file():
            continue
        step = int(match.group(1))
        if best is None or step > best[0]:
            best = (step, child)
    return str(best[1]) if best else None
