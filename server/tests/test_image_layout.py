"""The Docker image copies server/ to /app and data/ to /app/data, one level less than the checkout."""
from __future__ import annotations

from pathlib import Path

SERVER_ROOT = Path(__file__).resolve().parents[1]


def test_application_code_does_not_climb_out_of_the_image():
    """parents[2] is the repository here but "/" in the image, where the lookup finds no data."""
    folders = ("modules", "routes", "retrieval_lab")
    offenders = [
        str(path.relative_to(SERVER_ROOT))
        for folder in folders
        for path in (SERVER_ROOT / folder).rglob("*.py")
        if ".parents[2]" in path.read_text(encoding="utf-8")
    ]
    assert offenders == [], "use modules.config.PROJECT_ROOT or DEGREE_DATA_DIR"
