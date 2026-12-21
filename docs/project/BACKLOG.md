# Backlog — v1.1 "Bilge" MVP

Source of truth for the work. `backlog.csv` is the same list for importing into GitHub Projects
(re-export it when this file changes). Sprint dates and ceremonies: [SPRINTS.md](SPRINTS.md).
Why the work looks like this: [ROADMAP_v1.1.md](ROADMAP_v1.1.md).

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

Status values: `todo`, `in progress`, `review`, `done`, `blocked: <reason>`.
Points: 1 ≈ half a day, 2 ≈ a day, 3 ≈ two days, 5 ≈ most of a sprint, 8 ≈ more than a sprint.

## Definition of done (every task)

1. Merged into `dev` through a pull request reviewed by Selman or Korhan.
2. `pytest -q` green; `npm test && npm run build` green when `frontend/` changed.
3. No secrets, tokens, raw provider bodies or student data in the diff or in artifacts.
4. Docs touched by the change are updated (this file's status column included).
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
| E7 Next.js | Web app on Next.js + `/documentation` page | v1.2 |
| E8 Alignment | DPO (architecture B) if faithfulness is still short | v1.2 |

## Sprints

### Sprint 0 - setup (21 Dec 2026, released as v1.0.1)

| ID | Epic | Task | Owner | Type | Pts | Depends on | Done when | Status |
|---|---|---|---|---|---:|---|---|---|
| S0-01 | E0 Setup | Branch model: main, llama, dev, selman, korhan, claude; tags v1.0.0, v1.0.1 | Claude | iteration | 1 | - | Branches and tags exist on GitHub; BRANCHING.md explains them | done |
| S0-02 | E0 Setup | Project docs: CLAUDE.md section 0, DEVELOPERS.md, roadmap, backlog, sprints, decisions, Colab and Drive guides | Claude | iteration | 2 | - | A new agent can continue from CLAUDE.md alone | done |
| S0-03 | E0 Setup | Course handbook notes (LLM, NLP, ML, DB, DL, NetSci, SE) under docs/handbook | Claude | iteration | 1 | - | All 7 courses present with figures; index README | done |
| S0-04 | E0 Setup | Upload Bilge weights + handbook + plan docs to Drive folder adviSU-bilge/ | Claude + Selman | iteration | 2 | Selman signs in to Google Drive for desktop | Drive folder matches DRIVE.md layout; sizes verified | done: copied 21 Dec (70.3 GB models + 1.33 GB handbook, 0 failures); uploaded 15:12-15:31 at 50-85 MB/s, no errors in the client log |

Load (points, shared tasks counted for each owner): Claude 6, Selman 2

### Sprint 1 - Fri 25 Dec 2026 -> Fri 1 Jan 2027 - RAFT dataset v0 + Colab smoke run

| ID | Epic | Task | Owner | Type | Pts | Depends on | Done when | Status |
|---|---|---|---|---|---:|---|---|---|
| D-01 | E1 Data | Decide the teacher model for synthetic answers (must not be Llama-licensed; candidate: gpt-oss-120b via the existing Groq adapter, Apache-2.0) | Selman | decision | 2 | - | DECISIONS.md entry with license + provider terms checked | todo |
| D-02 | E1 Data | Decide the general Turkish instruct mix (datasets, licenses, size 10-20k) | Korhan | decision | 2 | - | DECISIONS.md entry; every dataset license verified | todo |
| D-03 | E1 Data | Decide the exact ChatML template and system prompt used in training AND serving | Selman | decision | 1 | - | Template string frozen in DECISIONS.md and in training/bilge/chat_template.py | todo |
| D-04 | E4 Eval | Decide question-pool families and the contamination rule (training families disjoint from every frozen test split) | Korhan | decision | 2 | - | DECISIONS.md entry; list of excluded benchmark files | todo |
| D-05 | E4 Eval | Write the v1.1 generation preregistration (metrics, thresholds, judge family, test split read once) | Korhan | decision | 3 | D-04 | docs/bilge_v11_preregistration.md committed before any full training run | todo |
| C-101 | E1 Data | Question pool builder: templates + paraphrases from data/ (requirements, syllabi, minors, suggested plans), excluding benchmark families | Claude | iteration | 3 | D-04 | training/bilge/build_questions.py; >= 6k questions; unit tests; family ids recorded | todo |
| C-102 | E1 Data | RAFT assembler: retrieval v4 top-10 -> oracle + 3-4 distractors, shuffled positions, ~15% no-oracle abstention rows | Claude | iteration | 3 | C-101 | training/bilge/build_raft.py; stats printed; tests | todo |
| C-103 | E1 Data | Teacher answer generation through the existing provider adapter, with backoff and a resumable JSONL cache | Claude | iteration | 3 | D-01, C-102 | Resumable run; no raw secrets in artifacts | todo |
| C-104 | E1 Data | Filter: claim_coverage v2 + language match + citation format; drop failures | Claude | iteration | 2 | C-103 | Filter report (kept/dropped by reason) | todo |
| C-105 | E1 Data | Format to ChatML with assistant-only labels; mix with general TR set; dataset card; upload to Drive datasets/raft_v0/ | Claude | iteration | 2 | D-02, D-03, C-104 | raft_v0 on Drive; 50-row sample committed; card lists sources and licenses | todo |
| C-106 | E2 Training | Colab notebook training/colab/bilge_sft.ipynb: Drive mount, HF_TOKEN secret, NF4 QLoRA, TRL SFTTrainer, checkpoints to Drive, resume | Claude | iteration | 3 | D-03 | Notebook runs top to bottom on a 200-row toy set | todo |
| S-107 | E2 Training | Smoke run on A100: 500 rows, ~200 steps; record compute-unit cost per hour | Selman | run | 1 | C-105, C-106 | Loss falls; checkpoint on Drive; CU/h written to COLAB.md | todo |
| G-1 | Gate | Gate A/C: if raft_v0 has < 1,500 clean rows by 1 Jan, switch the MVP to architecture A (general SFT + plain RAG answers) | Selman + Korhan | decision | 0 | C-105 | Decision recorded in DECISIONS.md | todo |

Load (points, shared tasks counted for each owner): Claude 16, Korhan 7, Selman 4

### Sprint 2 - Fri 1 Jan -> Fri 8 Jan 2027 - trained model served locally

| ID | Epic | Task | Owner | Type | Pts | Depends on | Done when | Status |
|---|---|---|---|---|---:|---|---|---|
| C-201 | E2 Training | Config grid for full SFT (3 runs: LoRA r 16/32, lr, epochs) and a run log | Claude | iteration | 2 | S-107 | training/bilge/configs/*.yaml; run log template | todo |
| S-202 | E2 Training | Run the 3 full SFT runs on Colab A100 | Selman | run | 2 | C-201 | 3 adapters on Drive checkpoints/ | todo |
| C-203 | E4 Eval | Dev evaluation script for Colab: acceptable proxy, faithful (claim_coverage), language match, TR-MMLU 500-question sample vs base | Claude | iteration | 3 | D-05 | Same script scores base, Llama outputs and each adapter on the dev split only | todo |
| D-06 | E2 Training | Pick the winning config on dev (never on test) | Selman + Korhan | decision | 1 | S-202, C-203 | DECISIONS.md entry with dev numbers | todo |
| C-204 | E3 Serving | Merge LoRA -> bf16 on Colab; Mac: stream_quantize.py to MLX 3-bit; model named adviSU-Bilge-9B-TR | Claude + Selman | iteration | 2 | D-06 | MLX folder loads in local_llm/mlx_server.py | todo |
| C-205 | E3 Serving | local-bilge provider: adapter entry, model_choice entry, ChatML prompt; one pooled httpx.Client per adapter (fixes per-request clients) | Claude | iteration | 3 | D-03 | Tests for the adapter and pooling; full pytest green | todo |
| K-206 | E3 Serving | Memory check on the 8 GB Mac with memguard.sh (API + MLX Bilge) | Korhan | run | 1 | C-204 | Peak memory recorded; D-07 opened if it does not fit | todo |
| D-07 | E3 Serving | If it does not fit: 2.5-bit / mixed precision vs turning off intent e5-base during eval | Selman + Korhan | decision | 1 | K-206 | DECISIONS.md entry | todo |
| C-207 | E5 Release | Model card, LICENSE/NOTICE for the derived model, 'Built with Bilge' text ready | Claude | iteration | 1 | D-06 | docs/model_card_adviSU-Bilge-9B-TR.md | todo |

Load (points, shared tasks counted for each owner): Claude 11, Korhan 3, Selman 6

### Sprint 3 - Fri 8 Jan -> Fri 15 Jan 2027 - test once, release v1.1.0 (MVP target)

| ID | Epic | Task | Owner | Type | Pts | Depends on | Done when | Status |
|---|---|---|---|---|---:|---|---|---|
| C-301 | E4 Eval | Run the preregistered test once (generation test + Ragas, judge from another family) for Bilge and Llama | Claude | iteration | 3 | D-05, C-204, C-205 | Run manifest bound to a clean commit; outputs redacted | todo |
| H-302 | E4 Eval | Hand-grade the test answers (acceptable / faithful), blind to the model | Selman + Korhan | run | 2 | C-301 | Grades file + agreement (kappa) | todo |
| C-303 | E5 Release | UI: 'adviSU-Bilge (local)' in the model picker; About page + README 'Built with Bilge' + https://bilge.gov.tr/license | Claude | iteration | 2 | C-205 | Frontend tests + build green; license notice visible | todo |
| C-304 | E5 Release | Report docs/bilge_generation_202701.md; update evaluation_summary and the CLAUDE.md baseline | Claude | iteration | 2 | H-302 | Numbers with CIs; decision rule applied as written | todo |
| D-08 | E5 Release | Release decision: Bilge as default local model or opt-in (default only if acceptable >= 0.80 and faithful >= 0.80) | Selman + Korhan | decision | 1 | C-304 | DECISIONS.md entry | todo |
| C-305 | E5 Release | Release v1.1.0: PR dev -> main, tag v1.1.0, CHANGELOG; llama stays at v1.0.0 | Claude | iteration | 1 | D-08 | Tag on GitHub; main runs | todo |

Load (points, shared tasks counted for each owner): Claude 8, Korhan 3, Selman 3

### Sprints 4-5 - Fri 15 Jan -> Fri 29 Jan 2027 - buffer (2 weeks), cleanup if MVP is out

| ID | Epic | Task | Owner | Type | Pts | Depends on | Done when | Status |
|---|---|---|---|---|---:|---|---|---|
| B-401 | Buffer | Absorb any slip from S1-S3; hard deadline: v1.1.0 released before 1 Feb 2027 | All | buffer | 0 | - | v1.1.0 tagged | todo |
| C-402 | E6 Cleanup | Dead-code audit with vulture + coverage + grep; deletion list for approval (only if MVP is out) | Claude | iteration | 3 | C-305 | List reviewed by Selman + Korhan before any delete | todo |
| C-403 | E6 Cleanup | Split server/main.py (5,249 lines) into APIRouter modules, same behavior | Claude | iteration | 5 | C-402 | Full pytest green; no route change | todo |
| D-404 | E6 Cleanup | Decide whether the sync pymongo client is still needed next to motor | Korhan | decision | 1 | - | DECISIONS.md entry | todo |

Load (points, shared tasks counted for each owner): All 0, Claude 8, Korhan 1

### v1.2 - February 2027 - Next.js, documentation page, DPO

| ID | Epic | Task | Owner | Type | Pts | Depends on | Done when | Status |
|---|---|---|---|---|---:|---|---|---|
| D-501 | E7 Next.js | Decide the scope of 'everything to Next.js': web only, or also replace the Flutter app | Selman + Korhan | decision | 1 | - | DECISIONS.md entry | todo |
| C-502 | E7 Next.js | Migrate the web app from Vite + react-router to Next.js App Router (static export for Render) | Claude | iteration | 8 | D-501 | All web tests ported and green; same routes | todo |
| C-503 | E7 Next.js | /documentation page rendered from docs/dev/*.md; fold the /dev page into it | Claude | iteration | 3 | C-502 | One developer page; /dev redirects | todo |
| C-504 | E6 Cleanup | Comment + logging convention across the codebase (module header What/Used by/Notes; [module] event key=value; ADVISU_DEBUG) | Claude | iteration | 3 | C-403 | Convention in DEVELOPERS.md; lint check | todo |
| C-505 | E8 Alignment | Architecture B: DPO on top of the SFT model if faithful < 0.80 (pairs labelled by claim_coverage) | Claude | iteration | 5 | D-08 | Separate prereg; dev-only selection | todo |

Load (points, shared tasks counted for each owner): Claude 19, Korhan 1, Selman 1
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
