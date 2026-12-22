# Branches, versions and how to push

Three branches matter. There are no pull requests (decision P-07).

| Branch | What it holds | Who pushes |
|---|---|---|
| `dev` | Daily work: code, plan, board and notes. Every push deploys <https://advisu-sabanci-dev.onrender.com>, so it must always run. | Selman, Korhan and Claude, directly |
| `main` | The released version. Today **v1.0.0**: Llama 3.1 8B Instruct (local, MLX 3-bit) by default, Groq `openai/gpt-oss-120b` when chosen. | A developer, by merging `dev` at a release |
| `llama` | Frozen copy of v1.0.0: the fallback if a Bilge release has to be rolled back, and the reference for comparisons. | Nobody |

`selman`, `korhan` and `claude` still exist and are optional: use one to keep unfinished work off
`dev`, then merge it into `dev` yourself.

## Why this layout

- One place for current work: nobody has to ask which branch is up to date.
- The development site always shows what is in `dev`, so a change can be looked at minutes after a
  push.
- `llama` makes the v1.0 baseline one checkout away.

## Versions

| Version | Meaning |
|---|---|
| v1.0.0 | Current Llama release (tag on `main` and `llama`) |
| v1.0.1 | This plan: branches, docs, backlog, handbook notes (tag on `dev`) |
| v1.0.2, v1.0.3, … | One patch tag on `dev` per sprint review, if something merged |
| **v1.1.0** | **Bilge MVP**: `adviSU-Bilge-9B-TR` selectable, evaluated, license notice shown |
| v1.2.0 | Next.js web app, `/documentation`, cleanup, DPO if needed |

The current version is in the `VERSION` file (on `dev`; `main` gets it
with v1.1.0, until then its version is the tag `v1.0.0`). `CHANGELOG.md` on `dev` records what each
tag contains. Tag with `git tag -a vX.Y.Z -m "..."` and push with `git push origin vX.Y.Z`.

## Everyday commands

```bash
# first time
git clone https://github.com/mesely/adviSU.git && cd adviSU
git checkout dev

# start: get the latest work
git pull --rebase

# finish: run the checks, commit with the task id, push
make test
git add -p && git commit -m "C-101 Build the RAFT question pool from official records"
git pull --rebase && git push
```

Rules:

- Run `make test` before pushing to `dev`; a broken push breaks the development site.
- Small commits, one task at a time, task id in the message (see `CLAUDE.md` section 9 for wording).
- Never force-push `dev`, `main` or `llama`.
- Release: merge `dev` into `main`, tag on `main`, update `CHANGELOG.md`.

## Note on `main` vs `llama`

They hold the same code. `main` has one extra commit: a three-line note at the top of `CLAUDE.md`
that sends developers and agents to `dev`, because GitHub shows `main` by default. That commit was
made during setup (21 Dec 2026); from now on `main` changes only at a release.

## Removed branches

`feat/redesign-mobile-devguide` was fully merged into `main` and deleted on 21 Dec 2026. Its tip is
kept as the tag `archive/feat-redesign-mobile-devguide`.
