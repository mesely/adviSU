# Backlog — v1.1 "Bilge" MVP

The tasks themselves live on the board at **`/scrum`** (`make dev`, sign in as the admin). This
file keeps the rules around them. Why the work looks like this: [ROADMAP_v1.1.md](ROADMAP_v1.1.md).

## Where the board is stored

| Place | Role |
|---|---|
| MongoDB (`boardTasks`, `boardSprints`) | The live board that `/scrum` shows and edits |
| [`data/project/board.json`](../../data/project/board.json) | The copy in Git. It fills an empty database once, and coding agents read it |

`make board-export` writes the live board to the file; commit it at the Friday review.
`make board-import` replaces the live board with the file. Each developer has a separate database
until task D-603 decides otherwise, so agree on who exports: an import overwrites local edits.

## How the duet works

| Who | Does | Task type |
|---|---|---|
| **Claude** (agent, branch `claude`) | Iteration work: code, scripts, notebooks, tests, docs, reports | `iteration` |
| **Selman** (branch `selman`) | Researches and takes design decisions; owns the Colab account, Google Drive and the Mac that serves the model | `decision`, `run` |
| **Korhan** (branch `korhan`) | Researches and takes design decisions on data, evaluation and serving checks | `decision`, `run` |

- `decision` tasks are never closed by Claude. Claude may prepare options and evidence; a developer
  writes the decision into [DECISIONS.md](DECISIONS.md).
- `run` tasks need a human account or machine (Colab, Drive, the Mac, hand grading).
- A Claude task starts only after the developers move it to `in progress` at sprint planning, and
  one task is one pull request into `dev`.
- The owner split for Selman/Korhan is a proposal; change it at sprint planning.

Status values: `todo`, `in_progress`, `review`, `blocked`, `done`. Write the reason for `blocked` in
the task's description.
Points: 1 ≈ half a day, 2 ≈ a day, 3 ≈ two days, 5 ≈ most of a sprint, 8 ≈ more than a sprint.

## Definition of done (every task)

1. Merged into `dev` through a pull request reviewed by Selman or Korhan.
2. `pytest -q` green; `npm test && npm run build` green when `frontend/` changed.
3. No secrets, tokens, raw provider bodies or student data in the diff or in artifacts.
4. Docs touched by the change are updated, and so is the task on `/scrum`.
5. Measured claims carry n, split and confidence interval; the test split is read once.

## Epics

| Epic | Goal | Release |
|---|---|---|
| E0 Setup | Branches, docs, notes, Drive | v1.0.1 |
| E1 Data | RAFT dataset for architecture C (or A's simpler set at the gate) | v1.1.0 |
| E2 Training | QLoRA SFT of Bilge-9B-base on Colab A100 | v1.1.0 |
| E3 Serving | MLX 3-bit model behind a `local-bilge` provider on the 8 GB Mac | v1.1.0 |
| E4 Eval | Preregistered evaluation, test read once | v1.1.0 |
| E5 Release | License notice, model card, UI picker, tag | v1.1.0 |
| E6 Cleanup | Dead code, main.py split, pooled clients, comment/log convention | v1.1.x / v1.2 |
| E7 Next.js | Web app on Next.js (moved to Sprint 0), `/documentation` page | v1.0.2, v1.2 |
| E8 Alignment | DPO (architecture B) if faithfulness is still short | v1.2 |

## Critical path

```mermaid
flowchart LR
  D03[D-03 template] --> C106[C-106 notebook]
  D04[D-04 families] --> C101[C-101 questions] --> C102[C-102 RAFT] --> C103[C-103 teacher] --> C104[C-104 filter] --> C105[C-105 dataset]
  D01[D-01 teacher] --> C103
  D02[D-02 TR mix] --> C105
  C105 --> S107[S-107 smoke] --> G1{G-1 gate A/C}
  C106 --> S107
  G1 --> C201[C-201 grid] --> S202[S-202 3 runs] --> D06[D-06 pick on dev]
  D05[D-05 prereg] --> C203[C-203 dev eval] --> D06
  D06 --> C204[C-204 merge + MLX] --> C301[C-301 test once]
  C205[C-205 local-bilge] --> C301
  C301 --> H302[H-302 grading] --> C304[C-304 report] --> D08[D-08 release] --> C305[C-305 v1.1.0]
```

The longest chain runs through the data pipeline (C-101 → C-105). That is why gate G-1 exists:
if the RAFT set is not ready by 1 January, the MVP switches to architecture A, which needs only the
general Turkish mix plus plain RAG answers, and C moves to v1.2.
