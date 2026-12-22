# Sprints

One-week sprints, **Friday to Friday**. This is a side project, so the cadence is light: one
planning and one review per week, both on Friday.

## Calendar

Sprint names, dates and goals are edited on `/scrum` → Sprintler; this table is the original plan.

| Sprint | Start (Fri) | End (Fri) | Goal | Release |
|---|---|---|---|---|
| S0 | Mon 21 Dec 2026 | Thu 24 Dec 2026 | Setup: branches, docs, notes; then the board, Next.js and Docker | v1.0.1 (done) |
| S1 | 25 Dec 2026 | 1 Jan 2027 | RAFT dataset v0 + Colab smoke run; gate G-1 (C or A) | v1.0.2 |
| S2 | 1 Jan 2027 | 8 Jan 2027 | Trained `adviSU-Bilge-9B-TR` served locally through `local-bilge` | v1.0.3 |
| S3 | 8 Jan 2027 | **15 Jan 2027** | Preregistered test read once, UI + license notice, **release v1.1.0** | **v1.1.0 — target** |
| S4 | 15 Jan 2027 | 22 Jan 2027 | Buffer week 1 (slip from S1–S3); otherwise cleanup | — |
| S5 | 22 Jan 2027 | **29 Jan 2027** | Buffer week 2; otherwise cleanup | v1.1.0 at the latest |
| — | — | **31 Jan 2027** | **Hard deadline: v1.1.0 is out before February** | — |
| v1.2 | Feb 2027 | — | `/documentation` page, comment/log convention, DPO if needed | v1.2.0 |

Notes:

- 25 Dec and 1 Jan are both Fridays and both holidays for some people; hold planning and review
  online, or move them to the Saturday after.
- The MVP target (15 Jan) carries a two-week handicap: S4 and S5 exist to absorb slips, not to add
  scope. New scope found during S1–S3 goes to v1.2 unless it blocks the release.
- Version bumps on `dev` are patch releases (v1.0.2, v1.0.3, …). The Bilge model ships as v1.1.0;
  `main` changes only at v1.1.0 (see [BRANCHING.md](BRANCHING.md)).

## Friday ritual (about one hour)

1. **Review (20 min):** demo what merged into `dev`; update the statuses on `/scrum`, run `make board-export` and commit the file.
2. **Decisions (15 min):** close the `decision` tasks that are due; write them in
   [DECISIONS.md](DECISIONS.md).
3. **Retro (10 min):** one thing to keep, one to change. Write it at the bottom of this file.
4. **Planning (15 min):** on `/scrum`, pick the next sprint's tasks and set owners; hand the `iteration` tasks to
   Claude in order (one task = one PR into `dev`).

## Giving a task to Claude

Open a Claude session on a fresh checkout and say:

> Read CLAUDE.md and docs/project/README.md. Work on task C-101 from data/project/board.json on the `claude` branch.
> Stop when the task's "done when" is met, open a PR into `dev`, and do not start the next task.

Claude must not take `decision` tasks, merge its own PRs, or push to `main`, `llama` or `dev`
directly.

## Retro log

| Sprint | Keep | Change |
|---|---|---|
| S0 | — | — |
