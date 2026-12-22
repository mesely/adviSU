# Project hand-off: adviSU v1.1 "Bilge"

Read this after `CLAUDE.md`. It tells a new developer or agent what we are doing, where everything
is and what to do next. Last updated: 22 Dec 2026.

## In one paragraph

adviSU v1.0.0 (branch `main`, frozen copy on `llama`) answers with a local Llama 3.1 8B. Its
retrieval is strong (Recall@10 0.972) but its answers are not faithful enough (acceptable ≈ 0.54–0.71,
faithful ≈ 0.58; target 0.80 for both). v1.1 trains TÜBİTAK BİLGEM's open **Bilge-9B-base** into a
grounded Turkish answer model, **`adviSU-Bilge-9B-TR`**, using architecture **C (Bilge-RAFT)**, with
**A (classic Bilge-SFT)** as the fast fallback. Training runs on Google Colab A100; the model is
served on the 8 GB M2 Mac through MLX as a new `local-bilge` provider. MVP target **15 Jan 2027**,
released before February at the latest. The team is Selman and Korhan (design decisions) plus Claude
(iteration tasks).

## Documents

| File | Read it for |
|---|---|
| [ROADMAP_v1.1.md](ROADMAP_v1.1.md) | Goal, architecture C and A (diagrams), target architecture, success criteria |
| `/scrum` in the web app / [board.json](../../data/project/board.json) | Every task with owner, sprint, points, dependencies, "done when"; also the architecture and technology guide |
| [BACKLOG.md](BACKLOG.md) | Who does what, definition of done, epics, critical path |
| [SPRINTS.md](SPRINTS.md) | Friday-to-Friday calendar, the Friday ritual, how to hand a task to Claude |
| [DECISIONS.md](DECISIONS.md) | Decisions taken and still open |
| [BRANCHING.md](BRANCHING.md) | The six branches, versions, how to push |
| [COLAB.md](COLAB.md) | Colab account, compute units, notebook setup, getting results back |
| [DRIVE.md](DRIVE.md) | What is stored on Google Drive and where |
| [bilge_plan_202612_tr.md](bilge_plan_202612_tr.md) | Full original analysis in Turkish (four architectures, scoring, cleanup findings) |
| [../handbook/README.md](../handbook/README.md) | Course notes (LLM, NLP, ML, DB, DL, NetSci, SE) the design draws on |
| [../../DEVELOPERS.md](../../DEVELOPERS.md) | Developer README: setup, tech stack, how to test |

## Where things are

| Thing | Location |
|---|---|
| Code, plan, notes | GitHub `mesely/adviSU`, branch `dev` (planning) / `main` (release) |
| Bilge weights (originals) | Hugging Face `BILGEM-AI/*` (gated; license accepted by Selman's HF account); Drive `adviSU-bilge/models/BILGEM-AI/`; Selman's Windows laptop `%USERPROFILE%\models\BILGEM-AI\` |
| Datasets, checkpoints, exports | Drive `adviSU-bilge/` ([DRIVE.md](DRIVE.md)) |
| GPU | Google Colab, Selman's account, 2,400 compute units on 21 Dec 2026 ([COLAB.md](COLAB.md)) |
| Serving machine | Selman's 8 GB M2 Mac (`local_llm/advisuctl.sh`, MLX server on 127.0.0.1:8081) |
| Course notes | `docs/handbook/` in Git; originals and sources on Drive `adviSU-bilge/handbook/` |

## State on 22 Dec 2026

- Done (Sprint 0, v1.0.1): plan, branches, backlog, sprint calendar, decision log, notes in the repo.
- S0-04 done: weights, handbook sources and a docs snapshot are on Drive `adviSU-bilge/`
  (see [DRIVE.md](DRIVE.md)).
- In review: web app on Next.js, the `/scrum` board, Docker for development and tests, dead-code
  removal (C-502, C-601, C-602, C-402). The answer pipeline is unchanged. The `training/` folder does not exist yet; task C-101 creates it.

## Next steps (Sprint 1, Fri 25 Dec → Fri 1 Jan)

Decisions first, because the code depends on them:

1. **D-03** (Selman) chat template, **D-04** (Korhan) question families, **D-01** (Selman) teacher
   model, **D-02** (Korhan) Turkish instruct mix, **D-05** (Korhan) preregistration.
2. Claude, in this order, one PR each into `dev`: **C-106** notebook (needs only D-03), **C-101**
   question pool → **C-102** RAFT assembler → **C-103** teacher answers → **C-104** filter →
   **C-105** dataset.
3. **S-107** (Selman) smoke run on Colab, then gate **G-1** on 1 Jan: C or A.

## Prompt for a new agent

> Read `CLAUDE.md` and `docs/project/README.md` on branch `dev`. Then read data/project/board.json,
> BACKLOG.md and DECISIONS.md. Tell me which tasks of the current sprint are open, which decisions block them, and
> propose the order. Do not start coding until I name a task. Work only on the `claude` branch and
> open a PR into `dev` per task.

## Rules that are easy to miss

- Take one task at a time and wait for approval before the next; never run the whole plan at once.
- Decisions belong to Selman and Korhan. Claude prepares evidence, never decides.
- Nobody but the developers types passwords, tokens or app passwords (Google, Hugging Face, Groq).
- Test splits are read once. Choose methods on dev splits only.
- Derived model name `adviSU-Bilge-9B-TR`; "Built with Bilge — https://bilge.gov.tr/license" once
  the product uses it; no Llama-licensed teacher.
- Code comments and docs in English.
