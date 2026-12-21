# Google Drive: what is where

Large files never go into Git. They live in one Drive folder owned by Selman's Google account
(Gmail `slmnylmz2002`, the same account as Colab, see [COLAB.md](COLAB.md)). Share the folder with
Korhan (Editor) from the Drive web UI; agents get access only through a developer's signed-in
browser or a developer-configured `rclone` remote.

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
│   └── scripts/, TASK.md             how the handbook is built
├── docs/                             snapshot of docs/project at v1.0.1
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
| 2026-12-21 | Folder layout defined; upload pending Google sign-in and enough storage (task S0-04) | Claude |
