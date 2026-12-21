# Training on Google Colab

All GPU work (SFT, merge, dev evaluation with batched generation) runs on Google Colab. Nothing in
the product depends on Colab; it only produces files on Google Drive.

## Account and budget

| Item | Value |
|---|---|
| Google account | Selman's personal Gmail account (`slmnylmz2002`). It owns both the Colab compute units and the Drive folder [`adviSU-bilge/`](DRIVE.md). |
| Compute units | **2,400** (reported by Selman on 21 Dec 2026). Check the live balance in Colab: the **RAM/Disk** indicator at the top right → *View resources*, or https://colab.research.google.com/signup. Write the new balance into the table below at every sprint review. |
| GPU | **A100** (Runtime → Change runtime type → A100 GPU, High-RAM on). 40 GB is enough for QLoRA on Bilge-9B; bf16 LoRA needs the 80 GB card. |
| Rate | An A100 costs roughly 10–15 compute units per hour; the exact rate is shown in *View resources*. Task S-107 records the measured number here. |
| Planned use | Smoke run ~7 units, three full SFT runs ~150–220 units, evaluation ~50 units: well under 15 % of the budget. |

| Date | Balance | Spent on |
|---|---|---|
| 2026-12-21 | 2,400 | — |

## Who does what

- **Only a developer signs in** to Google and types secrets. Claude never types passwords, app
  passwords or tokens, and none are needed: the notebook reads secrets from Colab's *Secrets*
  panel and writes results to Drive.
- A Claude agent running in the Claude desktop app can drive a Colab tab in its built-in browser
  after the developer has signed in there; otherwise the developer runs the cells and pastes the
  last output back to the agent.

## One-time setup (Selman)

1. Hugging Face: the account already accepted the Bilge license (gated models). In Colab open the
   key icon (*Secrets*) → *Add new secret* → name `HF_TOKEN`, value = a **read** token from
   https://huggingface.co/settings/tokens → enable *Notebook access*.
2. Google Drive: create the folder layout from [DRIVE.md](DRIVE.md) (task S0-04 does this).
3. Open the notebook from GitHub: *File → Open notebook → GitHub* → `mesely/adviSU`, branch `dev`,
   path `training/colab/bilge_sft.ipynb` (created by task C-106). Save a copy to Drive so Colab
   remembers the runtime type.

## The first cells of every notebook

```python
from google.colab import drive, userdata
drive.mount("/content/drive")

import os
os.environ["HF_TOKEN"] = userdata.get("HF_TOKEN")   # never print it
ROOT = "/content/drive/MyDrive/adviSU-bilge"         # see DRIVE.md
!nvidia-smi --query-gpu=name,memory.total --format=csv
```

Loading the base model, fastest first:

```python
# (a) straight from Hugging Face into the Colab disk (fast datacenter link, ~2-3 min)
from huggingface_hub import snapshot_download
base = snapshot_download("BILGEM-AI/Bilge-9B-base", local_dir="/content/Bilge-9B-base")

# (b) or copy the copy that is on Drive (no HF token needed, slower)
# !cp -r "$ROOT/models/BILGEM-AI/Bilge-9B-base" /content/
```

Never train straight from the mounted Drive path: Drive reads are slow. Copy to `/content` first.

## Rules that keep runs safe

- **Checkpoints go to Drive** (`$ROOT/checkpoints/<run-name>/`), every 100–200 steps,
  `save_total_limit=2`. If the runtime disconnects, rerun the notebook; the trainer resumes from
  the last checkpoint (`resume_from_checkpoint=True`).
- Each run writes `$ROOT/runs/<run-name>/run.json` with the git commit, dataset version, config,
  GPU name, start/end time and compute units before/after.
- Disconnect the runtime when a run ends (*Runtime → Disconnect and delete runtime*): an idle A100
  still spends units.
- Do not put student data, `.env` values or raw provider bodies into Drive or into notebook
  outputs. Clear outputs before committing a notebook (`Edit → Clear all outputs`).

## Getting results back

| Need | How |
|---|---|
| A file on this laptop or the Mac | Google Drive for desktop (the `adviSU-bilge` folder appears as a local folder), or drive.google.com → right click → *Download* |
| From the command line | `rclone copy gdrive:adviSU-bilge/exports/<name> ./<name>` after `rclone config` (the developer completes the browser sign-in) |
| Into the repo | Only small artifacts: summaries, metrics JSON, 50-row samples. Weights and full datasets stay on Drive. |

The merged bf16 model (`$ROOT/exports/adviSU-Bilge-9B-TR-bf16/`) is copied to the Mac, where
`local_llm/stream_quantize.py` produces the MLX 3-bit model that `local_llm/mlx_server.py` serves.
