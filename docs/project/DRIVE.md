# Google Drive: what is where

Large files never go into Git. They live in one Drive folder owned by Selman's Google account
(Gmail `slmnylmz2002`, the same account as Colab, see [COLAB.md](COLAB.md)). Share the folder with
Korhan (Editor) from the Drive web UI; agents get access only through a developer's signed-in
browser or a developer-configured `rclone` remote.

## How files get there

Selman's Windows laptop runs **Google Drive for desktop**; the folder is
`G:\My Drive\adviSU-bilge\` there. Anything copied into it uploads in the background (check the
Drive for desktop tray icon until it says everything is synced). On the Mac or another machine use
drive.google.com, Drive for desktop, or `rclone`.

**Only adviSU / Bilge project files go into this folder.** Nothing else from the laptop is copied
to Drive; in particular no employer or client files.

## Layout

```text
My Drive/adviSU-bilge/
├── README.md                         copy of this file
├── models/
│   └── BILGEM-AI/                    original downloads, unchanged (Hugging Face, 21 Dec 2026)
│       ├── Bilge-9B-base/            ~17 GB  base model for v1.1 (Qwen3 architecture, bf16)
│       ├── Bilge-embedding-1B/       ~2.4 GB embedding model (not used in v1.1)
│       ├── Bilge-gemma3-27b-translate/ ~52 GB translation model (not used in v1.1)
│       └── indir.py                  the download script (resumable, needs HF login)
├── handbook/                         course notes (LLM, NLP, ML, DB, DL, NetSci, SE)
│   ├── out/                          the notes as Markdown + figures (same as docs/handbook in Git)
│   ├── final/                        built .docx handbooks
│   ├── inputs/                       original course notes and slides (private, not in Git)
│   ├── papers/                       cited papers (PDF, not in Git)
│   ├── src/                          text and images extracted from inputs/
│   └── scripts/, TASK.md             how the handbook is built (tools/ = pandoc + venv, not copied;
│                                     rebuild it with scripts/setup.sh)
├── docs/                             snapshot of docs/project, CLAUDE.md, DEVELOPERS.md at v1.0.1
├── datasets/                         raft_v0/, general_tr/ ... (E1)
├── checkpoints/                      <run-name>/ LoRA checkpoints (E2)
├── runs/                             <run-name>/run.json, logs (E2)
├── exports/                          adviSU-Bilge-9B-TR-bf16/, adviSU-Bilge-9B-TR-mlx-3bit/ (E3)
└── eval/                             dev and test outputs, redacted (E4)
```

Storage needed: about 72 GB for `models/` plus ~1.5 GB for `handbook/`, then ~20 GB per merged
model export. A free 15 GB Drive is not enough; a 100 GB (or larger) Google One plan is.

## Rules

- `models/BILGEM-AI/` is read-only: never overwrite the original weights. Derived models go to
  `exports/` with our name first (`adviSU-Bilge-9B-TR…`).
- The Bilge license and `TRADEMARK.md` travel with every copy of the weights.
- `inputs/` and `papers/` contain other people's course material and papers: they stay private in
  Drive and are not pushed to the public GitHub repository.
- No student data, `.env` values or tokens in Drive.

## Re-creating the model folder without uploading

The weights are public (gated) on Hugging Face. On Colab the fastest way to fill
`models/BILGEM-AI/` is to download there directly:

```python
from huggingface_hub import snapshot_download
for repo in ["BILGEM-AI/Bilge-9B-base", "BILGEM-AI/Bilge-embedding-1B",
             "BILGEM-AI/Bilge-gemma3-27b-translate"]:
    snapshot_download(repo, local_dir=f"{ROOT}/models/{repo}")
```

## Status

| Date | What | Done by |
|---|---|---|
| 2026-12-21 | Folder layout defined (task S0-04) | Claude |
| 2026-12-21 | Selman signed in to Google Drive for desktop on the Windows laptop | Selman |
| 2026-12-21 | Copied into `G:\My Drive\adviSU-bilge\`: `models/BILGEM-AI` (56 files, 70.3 GB), `handbook/` (3,599 files, 1.33 GB, without `tools/`), `docs/` (v1.0.1 snapshot); 0 failures. Uploaded to the cloud 15:12–15:31 local time at 50–85 MB/s; the Drive client log shows no quota or upload errors | Claude |
