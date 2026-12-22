# adviSU for developers

`README.md` describes the product. This file is for people who change it: where the project
stands, how to continue, what it is built with and how to check your work. Coding agents start
with `CLAUDE.md`, which holds the architecture invariants.

Team: Mehmet Selman Yılmaz and Korhan Erdoğdu (design decisions, reviews), with Claude agents
taking iteration tasks. The repository is a fork of `korhanerdogdu/SU-GPT`.

## Status (22 Dec 2026)

| Version | Branch | What it is |
|---|---|---|
| v1.0.0 | `main`, `llama` | Working release: local Llama 3.1 8B (MLX 3-bit) by default, Groq `openai/gpt-oss-120b` on explicit choice |
| v1.0.1 | `dev` | Plan for v1.1, sprints, course notes. In review: Next.js web app, `/scrum` board, Docker |
| v1.1.0 | — | Next: Bilge-9B trained for grounded Turkish answers (`adviSU-Bilge-9B-TR`). Target 15 Jan 2027 |

Plan and tasks: [`docs/project/README.md`](docs/project/README.md) →
the board at `/scrum`, [roadmap](docs/project/ROADMAP_v1.1.md), [working rules](docs/project/BACKLOG.md),
[sprints](docs/project/SPRINTS.md), [decisions](docs/project/DECISIONS.md),
[branches](docs/project/BRANCHING.md), [Colab](docs/project/COLAB.md),
[Drive](docs/project/DRIVE.md).

## How to continue

1. Check out `dev` and run `git pull --rebase`.
2. Open `/scrum` (`make dev`, then sign in as `admin`). Take a task of the current sprint that is
   assigned to you and whose dependencies are done. Set it to "Devam ediyor".
3. Work, run the checks below, commit with the task id in the message and push to `dev`. There are
   no pull requests. The push updates <https://advisu-sabanci-dev.onrender.com>.
4. Set the task to "Bitti" ("İncelemede" if you want the other developer to look first).

## Tech stack

The full guide, with what each technology does here, where it is in the code and where to learn it, is
on `/scrum` → "Mimari ve teknolojiler" (source: `frontend/src/data/techStack.ts`).

| Part | Technology | Why |
|---|---|---|
| API | Python 3.12, FastAPI, Uvicorn | Async routes and streaming answers (`/ask/stream`) |
| Database | MongoDB (motor; pymongo in one module) | Users, profiles, course history, conversations |
| Retrieval | BM25F + multilingual-e5-small (sentence-transformers), RRF; Chroma only as legacy fallback | Measured best on frozen splits (`docs/retrieval_benchmark_202612.md`) |
| Intent | multilingual-e5-base + logistic regression (scikit-learn) | `docs/intent_benchmark_202612.md` |
| Answer model (local) | Llama 3.1 8B Instruct, MLX 3-bit, served by `local_llm/mlx_server.py` (OpenAI-compatible) | Runs on an 8 GB M2 Mac |
| Answer model (hosted) | Groq `openai/gpt-oss-120b` through `server/modules/llm_providers.py` | Only when the user picks it |
| Grounding | `claim_coverage` v2 (claim-level checks) | `docs/generation_benchmark_202612.md` |
| Web | Next.js 16 (App Router, static export), React 19, TypeScript, Tailwind, Radix UI, Vitest | nginx serves plain files; no Node process in production |
| Mobile | Flutter (`mobile/`) | Same API, no academic logic on the device |
| Training (v1.1) | Google Colab A100, PyTorch, transformers, peft (QLoRA), trl, bitsandbytes | Bilge-9B SFT; see `docs/project/COLAB.md` |
| Development | Docker Compose, `make` | Same versions for everybody |
| Deployment | Render free plan (`render.yaml`) | Every push to `dev`; `docs/deployment-render.md`. AWS deferred |

## Setup

Only Docker Desktop and `make` are needed, with about 10 GB of free disk. Python, Node, MongoDB and the test tools run in containers.

```bash
make dev           # web on http://localhost:5173, API on http://localhost:8000, MongoDB
make test          # Python tests, web tests, type check, production build
make test-mobile   # Flutter analysis and tests (large image the first time)
make down          # stop; the data stays
```

The first `make dev` creates `.env` from `.env.example` and builds the images. Edits in `server/` and
`frontend/` reload by themselves. Local accounts: `student / student` and `admin / admin`; the admin
also sees the board at `/scrum`. If a port is taken, set `FRONTEND_PORT`, `BACKEND_PORT` or
`MONGO_PORT` in `.env`.

Three things to know:

- **The local model runs outside Docker.** It needs the Mac's GPU, which containers cannot reach.
  Start it as described in [`local_llm/README.md`](local_llm/README.md); the API container finds it on
  port 8081. Without it, everything that is computed in code still answers.
- **The first question is slow.** The API downloads its language models once (about 1.5 GB) and keeps
  them in a volume.
- **Dense retrieval needs its cache.** Run `make retrieval-cache` once, and again after a corpus
  change. Without it the API logs a warning and searches with BM25F only.

Docker keeps old build layers. When the disk fills up, `docker builder prune` frees them safely.

`make up` runs the production-like stack: built images with nginx in front of the API.

### Without Docker

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r server/requirements-dev.txt
cd server && ../.venv/bin/uvicorn main:app --reload --host 127.0.0.1 --port 8000
cd frontend && npm ci && npm run dev
```

Without MongoDB: `python server/scripts/run_local_mockdb.py` (UI work only).

## Checks before every push to `dev`

```bash
make test            # 946 Python tests, 145 web tests, type check, production build
make test-mobile     # only when mobile/ changed
git diff --check
```

Benchmarks that a change can affect are listed in `CLAUDE.md` §7. A test split is scored once;
choose methods on dev splits.

## Where to look

```text
server/main.py              routes and request orchestration (to be split into routers, task C-403)
server/routes/              newer routes, one router per topic (scrum), and the shared auth checks
server/modules/             academic engines, retrieval, providers, safety, persistence
server/retrieval_lab/       the retrieval pipeline shared by production and benchmarks
server/evaluation/          benchmark runners
server/tests/               pytest suite
frontend/src/               web app (app/ = routes, screens/ = pages, components/, contexts/, localization/)
mobile/                     Flutter app
local_llm/                  MLX server, quantizer, launchd control, memory guards
data/                       official curriculum data, frozen benchmarks, project/board.json (the board)
docs/                       architecture, evaluation, policies; docs/project = plan; docs/handbook = course notes
training/                   (from task C-101) Bilge data pipeline and Colab notebooks
```

## Conventions

- Code comments and docs are in English. Explain why, not what.
- Logging goes through `server/logger.py`; never log secrets, tokens, raw provider bodies or student
  data. A single comment/log convention (module header *What / Used by / Notes*, `[module] event
  key=value`, `ADVISU_DEBUG=1`) is planned in task C-504.
- Add an abstraction only when it has at least two users.
- Commit messages describe behavior, not the tool that wrote the change.

## License notes

The Bilge model license requires the derived model name to start with our name
(`adviSU-Bilge-9B-TR`) and the notice "Built with Bilge — https://bilge.gov.tr/license" in the
product's about page and docs once the product uses it (added at v1.1.0, task C-303).
