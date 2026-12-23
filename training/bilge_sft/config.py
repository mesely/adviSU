"""Run configuration for QLoRA SFT of Bilge-9B-base.

What: one dataclass with every knob of a run, two presets (``smoke`` for S-107, ``full`` for
C-201's grid) and JSON round-tripping so ``run.json`` records exactly what ran.
Used by: the Colab notebook, ``runlog.py``.
Notes: D-03 (chat template) is not decided yet. ``template_path`` points at the default file and
``template_decision`` stays ``"pending D-03"`` until Selman records the decision; ``run.json``
carries that field so a run trained on an undecided template is never mistaken for a final one.
"""

from __future__ import annotations

import dataclasses
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

BASE_MODEL_ID = "BILGEM-AI/Bilge-9B-base"
DERIVED_MODEL_NAME = "adviSU-Bilge-9B-TR"
DRIVE_ROOT = "/content/drive/MyDrive/adviSU-bilge"
DEFAULT_TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "chatml_bilge.jinja"

# Bilge-9B-base uses the Qwen3 architecture (docs/project/DRIVE.md): attention + MLP projections.
QWEN3_LORA_TARGETS = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")


@dataclass
class RunConfig:
    run_name: str
    dataset_version: str = "raft_v0"
    base_model_id: str = BASE_MODEL_ID
    drive_root: str = DRIVE_ROOT
    template_path: str = str(DEFAULT_TEMPLATE)
    template_decision: str = "pending D-03"

    # Data
    max_rows: int | None = None          # None = every row of train.jsonl
    max_length: int = 4096               # served prompts reach ~2,500 tokens + ~400-token answer
    seed: int = 42

    # QLoRA (ROADMAP_v1.1.md section 3: r=16, NF4)
    lora_r: int = 16
    lora_alpha: int = 32
    lora_dropout: float = 0.05
    lora_targets: tuple[str, ...] = QWEN3_LORA_TARGETS

    # Optimisation
    learning_rate: float = 2e-4
    num_train_epochs: float = 2.0
    max_steps: int = -1                  # > 0 overrides epochs (smoke run)
    per_device_train_batch_size: int = 2
    gradient_accumulation_steps: int = 8
    warmup_ratio: float = 0.03
    lr_scheduler_type: str = "cosine"
    optim: str = "paged_adamw_8bit"

    # Checkpoints (COLAB.md: every 100-200 steps, keep two)
    save_steps: int = 100
    save_total_limit: int = 2
    logging_steps: int = 10

    extra: dict[str, Any] = field(default_factory=dict)

    # ---- derived paths -------------------------------------------------------------------------
    @property
    def dataset_dir(self) -> str:
        return f"{self.drive_root}/datasets/{self.dataset_version}"

    @property
    def checkpoint_dir(self) -> str:
        return f"{self.drive_root}/checkpoints/{self.run_name}"

    @property
    def run_dir(self) -> str:
        return f"{self.drive_root}/runs/{self.run_name}"

    # ---- serialisation -------------------------------------------------------------------------
    def to_dict(self) -> dict[str, Any]:
        data = dataclasses.asdict(self)
        data["lora_targets"] = list(self.lora_targets)
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RunConfig":
        known = {f.name for f in dataclasses.fields(cls)}
        unknown = sorted(set(data) - known)
        if unknown:
            raise ValueError(f"unknown config keys: {unknown}")
        data = dict(data)
        if "lora_targets" in data:
            data["lora_targets"] = tuple(data["lora_targets"])
        return cls(**data)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True)

    def validate(self) -> None:
        if not self.run_name or "/" in self.run_name or self.run_name.strip() != self.run_name:
            raise ValueError("run_name must be a non-empty folder name without '/' or spaces at the ends")
        if self.max_steps <= 0 and self.num_train_epochs <= 0:
            raise ValueError("set num_train_epochs > 0 or max_steps > 0")
        if self.save_total_limit < 1:
            raise ValueError("save_total_limit must be at least 1 so a disconnect can resume")
        if not 0 < self.learning_rate < 1:
            raise ValueError("learning_rate out of range")


def smoke(run_name: str = "smoke-s107", **overrides: Any) -> RunConfig:
    """Preset for task S-107: 500 rows, about 200 steps, frequent checkpoints."""
    cfg = RunConfig(run_name=run_name, max_rows=500, max_steps=200, save_steps=50,
                    gradient_accumulation_steps=4)
    return dataclasses.replace(cfg, **overrides)


def full(run_name: str, **overrides: Any) -> RunConfig:
    """Preset for a full run; C-201 varies lora_r, learning_rate and num_train_epochs."""
    return dataclasses.replace(RunConfig(run_name=run_name), **overrides)
