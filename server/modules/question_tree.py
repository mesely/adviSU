"""What: the question tree: main questions, their usual follow-ups and how each one is recognised.
Used by: main.py, routes/question_tree.py, evaluation/question_tree_eval.py.
Notes: the tree itself is data (data/question_tree/tree.json). A follow-up that points back ("bunlar",
"o ders") only matches while the conversation is on that main question. A wording no pattern knows goes to the
older branches: letting a model pick the node was measured and rejected (docs/question_tree.md).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from modules.config import DEGREE_DATA_DIR

TREE_PATH = Path(DEGREE_DATA_DIR) / "question_tree" / "tree.json"
_FOLD = str.maketrans("ıİşŞğĞüÜöÖçÇâÂîÎûÛ", "iissgguuooccaaiiuu")
_CODE = re.compile(r"\b[a-z]{2,5}\s?\d{3,5}[a-z]?\b")

#: working_context.active_topic values that mean "the conversation is on this main question".
TOPICS = {
    "graduation": {"graduation_planning"},
    "roadmap": {"graduation_roadmap"},
    "term": {"weekly_schedule", "course_recommendation"},
    "gpa": {"gpa_planning"},
}


@dataclass(frozen=True)
class Node:
    id: str
    root: str
    parent: str | None
    needs_topic: bool
    allows_code: bool
    patterns: tuple[re.Pattern[str], ...]


def fold(text: str) -> str:
    text = (text or "").translate(_FOLD).lower().replace("’", "'")
    return re.sub(r"\s+", " ", re.sub(r"[?!.,;:]", " ", text)).strip()


@lru_cache(maxsize=1)
def tree() -> dict:
    return json.loads(TREE_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def nodes() -> tuple[Node, ...]:
    # Deeper nodes first: "15 kredi alırsam kaç dönem" is the follow-up, not the question above it.
    items = sorted(tree()["nodes"], key=lambda item: -item["id"].count("."))
    return tuple(
        Node(
            id=item["id"], root=item["id"].split(".")[0], parent=item.get("parent"),
            needs_topic=bool(item.get("needs_topic")), allows_code=bool(item.get("allows_code")),
            patterns=tuple(re.compile(p) for p in item["patterns"]),
        )
        for item in items
    )


def item(node_id: str) -> dict:
    return next(i for i in tree()["nodes"] if i["id"] == node_id)


def match(question: str, working_context: dict | None = None) -> Node | None:
    """The tree node a question means, or None. Nodes of the current main question win."""
    text = fold(question)
    current = current_root(working_context)
    has_code = bool(_CODE.search(text))
    found = [
        node for node in nodes()
        if (not node.needs_topic or node.root == current)
        and (node.allows_code or not has_code)
        and any(p.search(text) for p in node.patterns)
    ]
    chosen = next((n for n in found if n.root == current), found[0] if found else None)
    return chosen



def current_root(working_context: dict | None) -> str | None:
    topic = (working_context or {}).get("active_topic")
    return next((root for root, topics in TOPICS.items() if topic in topics), None)
