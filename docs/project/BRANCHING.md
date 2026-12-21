# Branches, versions and how to push

The repository keeps exactly six branches. Anything else is deleted after it is merged.

| Branch | What it holds | Who pushes | Merges into |
|---|---|---|---|
| `main` | The working release. Today: **v1.0.0**, Llama 3.1 8B Instruct (local, MLX 3-bit) by default and Groq `openai/gpt-oss-120b` when chosen. Must always run. | Nobody directly; only a release PR from `dev` | — |
| `llama` | Frozen copy of the last Llama-only release (v1.0.0). The fallback if a Bilge release has to be rolled back, and the reference for comparisons. | Nobody (hotfixes for v1.0.x only, then merge to `main`) | `main` (hotfix only) |
| `dev` | Integration branch: the plan, backlog, notes and every finished task. Version `1.0.x` until the Bilge MVP. | Nobody directly; PRs from personal branches | `main` at a release |
| `selman` | Selman's work | Selman | `dev` via PR |
| `korhan` | Korhan's work | Korhan | `dev` via PR |
| `claude` | Work done by Claude agents | Claude agents | `dev` via PR (reviewed by Selman or Korhan) |

```mermaid
gitGraph
  commit id: "v1.0.0 (Llama + Groq)" tag: "v1.0.0"
  branch llama
  checkout main
  branch dev
  commit id: "plan, backlog, notes" tag: "v1.0.1"
  branch claude
  commit id: "C-101 ..."
  checkout dev
  merge claude
  branch selman
  commit id: "decision D-01"
  checkout dev
  merge selman
  branch korhan
  commit id: "decision D-04"
  checkout dev
  merge korhan
  checkout main
  merge dev id: "Bilge MVP" tag: "v1.1.0"
```

## Why this layout

- `main` stays deployable: the README, screenshots and the Render config describe what `main` runs.
  Planning documents live on `dev` so they never confuse a user of the product.
- `llama` makes the v1.0 baseline one checkout away. The Bilge evaluation compares against it, and
  a bad v1.1 can be rolled back by resetting `main` to it (with a PR, never a force push).
- Personal branches keep each person's (and Claude's) work reviewable; `dev` only receives reviewed
  pull requests.

## Versions

| Version | Meaning |
|---|---|
| v1.0.0 | Current Llama release (tag on `main` and `llama`) |
| v1.0.1 | This plan: branches, docs, backlog, handbook notes (tag on `dev`) |
| v1.0.2, v1.0.3, … | One patch tag on `dev` per sprint review, if something merged |
| **v1.1.0** | **Bilge MVP**: `adviSU-Bilge-9B-TR` selectable, evaluated, license notice shown |
| v1.2.0 | Next.js web app, `/documentation`, cleanup, DPO if needed |

The current version is in the `VERSION` file (on `dev` and the personal branches; `main` gets it
with v1.1.0, until then its version is the tag `v1.0.0`). `CHANGELOG.md` on `dev` records what each
tag contains. Tag with `git tag -a vX.Y.Z -m "..."` and push with `git push origin vX.Y.Z`.

## Everyday commands

```bash
# first time
git clone https://github.com/mesely/adviSU.git && cd adviSU
git checkout korhan            # or selman / claude

# start a task: bring your branch up to date with dev
git fetch origin
git merge origin/dev           # or: git rebase origin/dev (only on your own branch)

# work, then push to your own branch
git add -p && git commit -m "Build the RAFT question pool from official records"
git push origin korhan

# open a pull request: korhan -> dev (GitHub web UI), one task per PR, task id in the title
```

Rules:

- Never push to `main`, `llama` or `dev` directly; never force-push a shared branch.
- Commit messages describe the behavior that changed (see `CLAUDE.md` §9).
- Release: PR `dev -> main`, both developers approve, tag on `main`, update `CHANGELOG.md`.
- Suggested GitHub settings (Settings → Branches → rulesets): require a PR and one approval for
  `main` and `dev`; block force pushes and deletion for `main`, `llama` and `dev`.

## Note on `main` vs `llama`

They hold the same code. `main` has one extra commit: a three-line note at the top of `CLAUDE.md`
that sends developers and agents to `dev`, because GitHub shows `main` by default. That commit was
made during setup (21 Dec 2026); from now on `main` changes only through release PRs.

## Removed branches

`feat/redesign-mobile-devguide` was fully merged into `main` and deleted on 21 Dec 2026. Its tip is
kept as the tag `archive/feat-redesign-mobile-devguide`.
