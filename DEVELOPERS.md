# adviSU for developers

`README.md` describes the product. This file is for people who change it: where the project
stands, how to continue, what it is built with and how to check your work. Coding agents start
with `CLAUDE.md`, which holds the architecture invariants.

Team: Mehmet Selman Yılmaz and Korhan Erdoğdu (design decisions, reviews), with Claude agents
taking iteration tasks. The repository is a fork of `korhanerdogdu/SU-GPT`.

## Status (21 Dec 2026)

| Version | Branch | What it is |
|---|---|---|
| v1.0.0 | `main`, `llama` | Working release: local Llama 3.1 8B (MLX 3-bit) by default, Groq `openai/gpt-oss-120b` on explicit choice |
| v1.0.1 | `dev` | Plan for v1.1, backlog, sprints, course notes. No code changes |
| v1.1.0 | — | Next: Bilge-9B trained for grounded Turkish answers (`adviSU-Bilge-9B-TR`). Target 15 Jan 2027 |

Plan and tasks: [`docs/project/README.md`](docs/project/README.md) →
[roadmap](docs/project/ROADMAP_v1.1.md), [backlog](docs/project/BACKLOG.md),
[sprints](docs/project/SPRINTS.md), [decisions](docs/project/DECISIONS.md),
[branches](docs/project/BRANCHING.md), [Colab](docs/project/COLAB.md),
[Drive](docs/project/DRIVE.md).

## How to continue

1. Check out your branch (`selman`, `korhan` or `claude`) and merge `origin/dev` into it.
2. Open [`BACKLOG.md`](docs/project/BACKLOG.md), take a task of the current sprint that is assigned
   to you and whose dependencies are done.
3. Work, run the checks below, push to your branch, open a PR into `dev` with the task id in the
   title. One task per PR.
4. Update the task's status in `BACKLOG.md` in the same PR.

## Tech stack

| Part | Technology | Why |
|---|---|---|
| API | Python 3.12, FastAPI, Uvicorn | Async routes and streaming answers (`/ask/stream`) |
| Database | MongoDB (motor; pymongo in one module) | Users, profiles, course history, conversations |
| Retrieval | BM25F + multilingual-e5-small (sentence-transformers), RRF; Chroma only as legacy fallback | Measured best on frozen splits (`docs/retrieval_benchmark_202612.md`) |
| Intent | multilingual-e5-base + logistic regression (scikit-learn) | `docs/intent_benchmark_202612.md` |
| Answer model (local) | Llama 3.1 8B Instruct, MLX 3-bit, served by `local_llm/mlx_server.py` (OpenAI-compatible) | Runs on an 8 GB M2 Mac |
| Answer model (hosted) | Groq `openai/gpt-oss-120b` through `server/modules/llm_providers.py` | Only when the user picks it |
| Grounding | `claim_coverage` v2 (claim-level checks) | `docs/generation_benchmark_202612.md` |
| Web | React 18, Vite 5, TypeScript, Tailwind, Radix UI, react-router 6, Vitest | Next.js migration planned for v1.2 |
| Mobile | Flutter (`mobile/`) | Same API, no academic logic on the device |
| Training (v1.1) | Google Colab A100, PyTorch, transformers, peft (QLoRA), trl, bitsandbytes | Bilge-9B SFT; see `docs/project/COLAB.md` |
| Deployment | Render (`render.yaml`), Docker Compose locally | AWS deferred |

## Setup (short version; details in `README.md` → "Running it")

```bash
cp .env.example .env                       # never commit .env
python3 -m venv .venv && .venv/bin/pip install -r server/requirements.txt
cd server && ../.venv/bin/uvicorn main:app --reload --host 127.0.0.1 --port 8000
cd frontend && npm install && npm run dev -- --host 127.0.0.1 --port 5173
```

Local model on the Mac: `local_llm/README.md`. Without MongoDB:
`python server/scripts/run_local_mockdb.py` (UI work only).

## Checks before every PR

```bash
.venv/bin/pytest -q                                  # 916 tests on v1.0.0
cd frontend && npm test && npm run build             # 130 tests + production build
cd mobile && flutter analyze && flutter test         # only when mobile/ changed
git diff --check
```

Benchmarks that a change can affect are listed in `CLAUDE.md` §7. A test split is scored once;
choose methods on dev splits.

## Where to look

```text
server/main.py              routes and request orchestration (to be split into routers, task C-403)
server/modules/             academic engines, retrieval, providers, safety, persistence
server/retrieval_lab/       the retrieval pipeline shared by production and benchmarks
server/evaluation/          benchmark runners
server/tests/               pytest suite
frontend/src/               web app (pages/, components/, contexts/, localization/)
mobile/                     Flutter app
local_llm/                  MLX server, quantizer, launchd control, memory guards
data/                       official curriculum data and frozen benchmarks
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
