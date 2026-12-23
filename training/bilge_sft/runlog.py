"""``run.json`` writer (docs/project/COLAB.md, "Rules that keep runs safe").

What: records git commit, dataset version and fingerprint, config, GPU, library versions, start and
end time and compute units before/after for every run.
Used by: the notebook at the start and end of a run.
Notes: only an allow-list of fields is written. Environment variables are never read, so a token
in the Colab environment cannot reach the file.
"""

from __future__ import annotations

import datetime as dt
import json
import subprocess
from pathlib import Path
from typing import Any

ALLOWED_KEYS = {
    "run_name", "derived_model_name", "git_commit", "dataset_version", "dataset_fingerprint",
    "n_rows", "config", "template_decision", "template_report", "gpu", "library_versions",
    "started_at", "finished_at", "status", "compute_units_before", "compute_units_after",
    "resumed_from", "final_metrics", "notes",
}


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def git_commit(repo_dir: str | Path) -> str:
    try:
        out = subprocess.run(["git", "-C", str(repo_dir), "rev-parse", "HEAD"],
                             capture_output=True, text=True, check=True, timeout=10)
        return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def write(path: str | Path, record: dict[str, Any]) -> dict[str, Any]:
    """Merge ``record`` into the JSON file at ``path`` (created if missing) and return the result."""
    unknown = sorted(set(record) - ALLOWED_KEYS)
    if unknown:
        raise ValueError(f"run.json does not accept: {unknown}")
    p = Path(path)
    current: dict[str, Any] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    current.update(record)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(current, indent=2, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    tmp.replace(p)
    return current
