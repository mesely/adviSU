"""What: what an imported transcript may change in the student's academic profile.
Used by: main.py (PDF with text) and routes/transcript_scan.py (picture, after the student confirmed the rows).
Notes: an unresolved program or a term without an official curriculum changes nothing; nothing is guessed.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from modules import curriculum_registry


async def update_profile(
    username: str,
    *,
    major: str | None,
    first_term: str | None,
    certain: bool,
    read_profile: Callable[[str], Awaitable[dict[str, Any]]],
    write_profile: Callable[[str, dict[str, Any]], Awaitable[Any]],
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """(major update, entry term) for the response of an import.

    The transcript's own program line is official evidence of the current major, so a resolved code replaces
    the stored one. The entry term is taken only when the profile has none; ``certain`` False (a preparatory
    year, transferred courses, a picture) leaves it to the student to confirm.
    """
    major_update: dict[str, Any] | None = None
    profile = await read_profile(username) if major or first_term else {}
    stored = (profile.get("major") or "").strip().upper()
    if major and stored != major:
        await write_profile(username, {"major": major})
        major_update = {"from": profile.get("major"), "to": major}

    program = major or stored
    if profile.get("curriculum_term") or not program or not first_term:
        return major_update, None
    curriculum = curriculum_registry.get_major_curriculum(program, first_term)
    if not curriculum:
        return major_update, None
    if certain:
        await write_profile(username, {
            "major": program, "degree_code": curriculum.get("degree_code"), "curriculum_term": first_term,
        })
    return major_update, {
        "major": program,
        "degree_code": curriculum.get("degree_code"),
        "curriculum_term": first_term,
        "label": curriculum.get("admit_term_label") or first_term,
        "saved": certain,
    }
