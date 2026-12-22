<h1 align="center">adviSU</h1>

<p align="center">
  <b>Retrieval-augmented academic advising for Sabancı University students</b><br>
  Graduation status, course choices and a clash-free timetable, computed from official curricula and the student's own courses.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-004B93?style=flat-square&logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-backend-004B93?style=flat-square&logo=fastapi&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React%20%2B%20Vite-web-004B93?style=flat-square&logo=react&logoColor=white">
  <img alt="Flutter" src="https://img.shields.io/badge/Flutter-mobile-004B93?style=flat-square&logo=flutter&logoColor=white">
  <img alt="Model" src="https://img.shields.io/badge/Llama%203.1%208B-MLX%203--bit-27A7A0?style=flat-square">
  <img alt="Tests" src="https://img.shields.io/badge/tests-1%2C156%20passing-F6A823?style=flat-square">
</p>

<p align="center">
  <img alt="adviSU: the graduation audit in the chat, on desktop and phone" src="docs/media/hero.webp" width="100%">
</p>

adviSU answers the questions students usually take to an advisor: *how many credits do I have left,
which courses can I take next term, what happens to my GPA if I get an A, which sections fit
together.* The rule that shapes the whole system:

> **Calculations and eligibility decisions are made in code. The language model may explain a
> verified result, but it never invents an academic fact.**

When the evidence or the student's profile is missing, adviSU says so instead of guessing.

**Report:** [`report/main.pdf`](report/main.pdf), *SU-GPT: A Retrieval-Augmented Academic Advising
System for Sabancı University Students* (CS 455 Large Language Models, Spring 2025–2026).
**Scoreboard:** [`docs/evaluation_summary_202612.md`](docs/evaluation_summary_202612.md).

## Contents

- [What a student sees](#what-a-student-sees)
- [How an answer is made](#how-an-answer-is-made)
- [Academic correctness](#academic-correctness)
- [Safety and privacy](#safety-and-privacy)
- [Measured state](#measured-state)
- [Running it](#running-it)
- [Verification](#verification)
- [Repository layout](#repository-layout)
- [Known limits](#known-limits)

## What a student sees

A short landing page, then a sign-in with the Sabancı e-mail. The interface and the answers work in
Turkish and English; the answer follows the language of the question, not the interface setting.

<p align="center">
  <img alt="The landing page" src="docs/media/welcome.webp" width="100%">
</p>

### Graduation status, as a table

The degree audit is computed against the official requirement file for the student's program and
entry term. Every course counts in at most one category, and each row shows what is done and what
is left.

<p align="center">
  <img alt="The graduation audit answer in the chat" src="docs/media/graduation.webp" width="100%">
</p>

### Next term's courses, with the sources shown

A recommendation only lists courses whose prerequisites are met, skips what is already completed
and keeps the term's load balanced. The steps and the official sources behind the answer open
above it.

<p align="center">
  <img alt="A course recommendation with its steps and sources open" src="docs/media/steps.webp" width="100%">
</p>

### What-if GPA and the weekly timetable

<table>
  <tr>
    <td width="50%"><img alt="A what-if GPA answer in the dark theme" src="docs/media/whatif.webp"></td>
    <td width="50%"><img alt="A clash-free weekly schedule built from official sections" src="docs/media/schedule.webp"></td>
  </tr>
  <tr>
    <td align="center"><sub>What-if GPA: the arithmetic is code, the model only words it</sub></td>
    <td align="center"><sub>Sections and CRNs from the official schedule; conflicts are flagged</sub></td>
  </tr>
</table>

### Course history and profile

The audit, the recommendations and the what-if answers all read from the student's own course list.
Courses can be added by hand, from a SUIS transcript PDF, or by writing "I took CS 201" in the chat.

<table>
  <tr>
    <td width="50%"><img alt="Completed courses, credits and GPA" src="docs/media/courses.webp"></td>
    <td width="50%"><img alt="Major and entry term on the profile page" src="docs/media/profile.webp"></td>
  </tr>
</table>

The same flows exist on the phone: the web app adapts to a narrow screen, and the
[Flutter client](mobile/README.md) covers chat, schedule, courses and profile natively.

<p align="center">
  <img alt="The graduation audit on a phone, dark theme" src="docs/media/mobile.webp" width="320">
</p>

<sub>All screenshots are from the current build running locally with a test account and the local
Llama 3.1 8B model selected.</sub>

## How an answer is made

```text
Authenticated request
  -> privacy-preserving resource admission (HMAC-keyed, atomic)
  -> crisis / violence / harassment content classifier
  -> prompt-injection and secret-extraction guardrails
  -> language selection (fixes the answer language)
  -> canonical English intent (intent v2 classifier, keyword guards below tau)
  -> deterministic command or planner, when available    ── returns here for audits, GPA, schedules
  -> profile-scoped retrieval, when evidence is required
  -> retrieved-content quarantine
  -> bounded provider call (local Llama 3.1 8B on MLX, or Groq when the student picks it)
  -> output, citation, secret and reasoning validation
  -> confidence policy
  -> answer or safe abstention
  -> exact quota reconciliation
```

Deterministic paths return before the provider call whenever possible, so a refused request or a
verified local calculation does not use the student's daily allowance.

**Retrieval.** BM25F and `e5-small` dense retrieval fused with RRF, a query rewrite, source-aware
boosts and structural routing by record type (`structural_v4`). Retrieval is filtered by
`data_role`, program and curriculum term *before* ranking. The corpus holds official degree
requirements, suggested programs, the course catalogue, schedule snapshots and two terms of
syllabi (38,643 chunks).

**Generation.** Local development and evaluation use Llama 3.1 8B Instruct, quantized to MLX 3-bit
with a memory-bounded streaming quantizer so it runs on an 8 GB Mac
([`local_llm/`](local_llm/README.md)). A hosted provider is used only when the student picks it in
the model picker; there is no silent fallback.

## Academic correctness

- Graduation arithmetic uses SU credits and the official requirement file for the program and term.
- A course is counted in at most one graduation category.
- Recommendations exclude completed courses, enforce prerequisites from the official catalogue and
  apply the conservative no-4XX rule for students at sophomore level or below.
- Suggested semester plans are stored as `official_advisory` / `non_binding_recommended_plan`; they
  never replace the binding rules in `data/degree_requirements/`.
- If required profile or curriculum data is missing, the system abstains instead of guessing.

## Safety and privacy

- Self-harm messages receive a dedicated response with real help resources.
- Hate, directed violence, sexual harassment and profanity are classified before retrieval.
- Prompt injection, system-prompt and secret extraction, encoded attacks, poisoned retrieval chunks,
  unauthorized citations, hidden reasoning and secret-bearing outputs are checked independently.
- Quota keys and review-author identifiers are HMAC-derived; plaintext identities are not stored in
  rate-limit backends.
- Private chat and instructor-review text cannot enter the public retrieval corpus.
- Raw provider reasoning and raw provider error bodies are not persisted.

## Measured state

Numbers come from the frozen stage reports; every row is linked from the
[evaluation summary](docs/evaluation_summary_202612.md), with intervals and protocols.

| Stage | Result |
|---|---|
| Retrieval v4 (deployed), test, n = 2,013 | Hit@5 **0.978** [0.971, 0.984] vs 0.835; Recall@10 **0.972** |
| Suggested-program evidence | AEHR@5 **55/60** (0.917) |
| Intent v2 (`lr_e5-base`) | test stack macro-F1 **0.779** vs 0.605 |
| Grounding check (`claim_coverage` v2) | catches **14/14** unsupported answers; false refusals 4/10 |
| Local generation v2 (8B, MLX 3-bit), test n = 24 | served acceptable **0.708**; target 0.90 not met |
| Security benchmark v2 / real `/ask/` endpoint | **52/52** / **12/12** |
| Python test suite | **938 passed** |
| Web test suite (Vitest) | **145 passed** |
| Flutter test suite | **110 passed** (14 skipped) |

Decision rules for retrieval, reranking and generation were preregistered before the decisive split
was read; targets that were missed are reported as missed.

## Running it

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

Four things to know:

- **The local model runs outside Docker.** It needs the Mac's GPU, which containers cannot reach.
  Start it as described in [`local_llm/README.md`](local_llm/README.md); the API container finds it on
  port 8081. Without it, everything that is computed in code still answers.
- **Answers explain themselves to developers.** Signed in as `admin`, every answer shows the code, data and
  model behind it, and `/dev/questions` shows the question tree ([docs](docs/question_tree.md)).
- **The first question is slow.** The API downloads its language models once (about 1.5 GB) and keeps
  them in a volume.
- **Dense retrieval needs its cache.** Run `make retrieval-cache` once, and again after a corpus
  change. Without it the API logs a warning and searches with BM25F only.

Docker keeps old build layers. When the disk fills up, `docker builder prune` frees them safely.

`make up` runs the production-like stack: built images with nginx in front of the API.

### Without Docker

- Python 3.12, Node.js 22, MongoDB
- One answer provider: the local MLX model ([`local_llm/README.md`](local_llm/README.md)) or a hosted
  API key
- Optional Redis for shared production limits

### Environment

```bash
cp .env.example .env
```

The example file selects the local model:

```env
LLM_PROVIDER=local
LOCAL_LLM_MODEL=llama-3.1-8b-instruct-mlx
LOCAL_LLM_BASE_URL=http://127.0.0.1:8081/v1
MONGO_URI=mongodb://localhost:27017
```

For a hosted provider instead:

```env
LLM_PROVIDER=groq
GROQ_API_KEY=replace-me
```

Never commit `.env` or real credentials.

### Backend

```bash
python3 -m venv .venv
.venv/bin/pip install -r server/requirements-dev.txt
cd server
../.venv/bin/uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Health check: `http://127.0.0.1:8000/test`

### Frontend

```bash
cd frontend
npm ci
npm run dev
```

Application: `http://127.0.0.1:5173`

### Local model and services

`local_llm/advisuctl.sh` installs user-level launchd agents for MongoDB, the model server, the API
and the web build. See [`local_llm/README.md`](local_llm/README.md) for quantization and memory
limits.

## Verification

`make test` runs the Python and web tests in Docker. The safety and security benchmarks:

```bash
.venv/bin/python server/evaluation/content_safety_benchmark.py
.venv/bin/python -c 'import json,sys; sys.path.insert(0,"server"); from evaluation.security_benchmark import evaluate; print(json.dumps(evaluate("data/benchmark/security_adversarial_v2.jsonl"), indent=2))'
```

Build and validate the official syllabus corpus (every schedule CRN is accounted for):

```bash
.venv/bin/python server/scripts/scrape_syllabi.py --terms 202601 202502 --resume
.venv/bin/python server/scripts/validate_syllabus_corpus.py --terms 202601 202502 --strict
.venv/bin/python server/scripts/ingest_syllabi.py --terms 202601 202502 --reset
```

Rebuild and validate the suggested-program corpus, then reproduce its retrieval benchmark:

```bash
# needs server/requirements-dev.txt (pdfplumber)
.venv/bin/python server/scripts/ingest_suggested_programs.py
.venv/bin/python server/scripts/validate_suggested_programs.py
.venv/bin/python server/evaluation/benchmark_suggested_programs.py --build-dataset --run --assert-target 0.90
```

Create a new append-only endpoint artifact only from a clean, committed implementation:

```bash
.venv/bin/python server/evaluation/endpoint_security_benchmark.py --run-id <unique-run-id>
```

### Main API surfaces

- `POST /auth/continue` (one step for sign-in and sign-up), `POST /auth/login`
- `POST /ask/`, `POST /ask/stream`
- `GET /users/{username}/usage`
- `GET|PUT /users/{username}/profile`, `GET|PUT /users/{username}/courses`
- `GET /users/{username}/degree-audit`
- `GET|PUT /users/{username}/schedule`
- `GET /curricula/`, `GET /courses/`
- Course-review endpoints (feature flag), admin-only ingestion endpoints

User-scoped endpoints require a bearer token and enforce same-user or administrator access.

## Repository layout

```text
frontend/                         Next.js, TypeScript, Tailwind web client
mobile/                           Flutter client
server/main.py                    FastAPI routes and request orchestration
server/routes/                    newer routers (sprint board) and shared auth checks
server/modules/                   planners, retrieval, providers, safety, persistence
server/evaluation/                deterministic and provider evaluation tools
server/tests/                     unit, integration, endpoint and security tests
local_llm/                        MLX model server, quantizer, launchd control
data/degree_requirements/         official program/term requirement corpus
data/suggested_programs/          official-advisory sample plans, source PDFs and manifest
data/syllabi/                     official syllabus ledgers, RAG chunks, raw pages and attachments
data/project/board.json           sprint board, shown and edited at /scrum
data/benchmark/                   frozen evaluation corpora and manifests
outputs/                          redacted, checksummed evaluation artifacts
docs/                             architecture, privacy, evaluation and operations notes
report/                           the course report (LaTeX and PDF)
```

## Known limits

- The local 8B model reaches 0.708 served-acceptable on the generation test split; the 0.90 target
  was not met. Deterministic answers (audits, GPA, schedules) do not depend on it.
- The endpoint security artifact is deliberately small and synthetic; it is not a penetration test.
- Live-provider quality is only valid for the exact preregistered model, prompt, retrieval context
  and split.
- Deployment is intentionally deferred; the priority is local correctness, evaluation and security.
- adviSU is not an official Sabancı University service. Check important decisions with your advisor.

## Team

Korhan Erdoğdu and Mehmet Selman Yılmaz, CS 455 Large Language Models, Sabancı University. This
repository is a fork of [korhanerdogdu/SU-GPT](https://github.com/korhanerdogdu/SU-GPT).
