# Roadmap — v1.1 "Bilge" MVP

**Goal:** replace the weak link of adviSU, the local answer generator, with a Turkish model trained
for grounded answers: TÜBİTAK BİLGEM's open **Bilge-9B-base**, turned into an instruct model for
adviSU and shipped as `adviSU-Bilge-9B-TR`. Target date **15 Jan 2027**, hard deadline
**31 Jan 2027**. Calendar: [SPRINTS.md](SPRINTS.md). Tasks: [BACKLOG.md](BACKLOG.md).

The full analysis that led to this plan (four architectures, scoring criteria taken from the LLM
course notes, Colab budget, cleanup findings) is in Turkish in
[bilge_plan_202612_tr.md](bilge_plan_202612_tr.md). This file is the English summary that the
backlog follows.

## 1. Where we are (v1.0.0, measured)

| Layer | Today | Number | v1.1 target |
|---|---|---|---|
| Retrieval v4 | BM25F + multilingual-e5-small, RRF, structural routing | test Hit@5 0.978, Recall@10 0.972 (n = 2,013) | keep (Recall@10 ≥ 0.97) |
| Intent v2 | multilingual-e5-base + LR | macro-F1 0.779 | unchanged |
| Local generator | Llama 3.1 8B Instruct, MLX 3-bit, 8 GB M2 Mac | test acceptable 0.54, served v2 acceptable 0.708 / faithful 0.583, language 1.00 | **acceptable ≥ 0.80 and faithful ≥ 0.80** |
| Hosted generator | Groq `openai/gpt-oss-120b`, only when chosen | — | unchanged |

Retrieval already finds the right source almost every time; the answers are what fall short.
So the model work targets generation only.

## 2. Bilge-9B-base: facts that shape the plan

- `Qwen3ForCausalLM`, 36 layers, GQA 32 query / 8 KV heads, 40,960-token context, bf16, ~18 GB.
  Supported by `transformers`, `peft`, `trl`, `mlx-lm` and vLLM.
- **Base model.** It continues text; it does not follow instructions. SFT is required.
- **ChatML tokens exist, a chat template does not.** The tokenizer has `<|im_start|>` (bos),
  `<|im_end|>` (eos) and `<|pad|>`, but `chat_template` is empty. We write the template once
  (decision D-03) and use the identical string in training and serving.
- **License: Bilge Community License 1.0** (`LICENSE` next to the weights,
  https://bilge.gov.tr/license):
  - A derived model's name must start with our own name: **`adviSU-Bilge-9B-TR`**. Suffixes such
    as `-Instruct`, `-Chat`, `-Base` on a bare "Bilge" name are reserved.
  - The product must show **"Built with Bilge"** (or "Bilge ile geliştirilmiştir") with the license
    link in its about page and documentation. Task C-303 adds it at release, not before.
  - Model outputs may be used to train models.
- **Teacher model caveat.** If a Llama model writes our training answers, Llama's license requires
  the derived name to start with "Llama", which conflicts with Bilge's rule. The teacher must have
  a permissive license (decision D-01; the obvious candidate is `openai/gpt-oss-120b`, Apache-2.0,
  already wired through the Groq adapter).

## 3. Chosen architecture: C — Bilge-RAFT (MVP)

Same training stack as plain SFT, but the domain data teaches the exact job adviSU needs: given a
question and several retrieved passages, of which only one is right, answer from the right one with
a citation, or say the answer is not in the sources.

```mermaid
flowchart TB
  subgraph Data["S1 · data (this repo, any laptop)"]
    Q[Question pool<br/>templates + paraphrases<br/>families disjoint from tests] --> RET[retrieval v4 top-10]
    RET --> RAFT[oracle passage + 3-4 distractors<br/>positions shuffled]
    RAFT --> TEA[teacher answer<br/>permissive-license model]
    TEA --> FIL{claim_coverage v2<br/>+ language + citation}
    FIL -->|pass| DS[(raft_v0 ~3-5k)]
    FIL -->|fail| DROP[drop]
    ABS[no-oracle rows ~15%<br/>-> 'not in the sources'] --> DS
    GEN[general Turkish instruct 10-20k] --> DS
  end
  subgraph Train["S1-S2 · Colab A100"]
    DS --> SFT[QLoRA r=16 NF4, ChatML,<br/>assistant-only loss]
    SFT --> DEV[dev eval: acceptable, faithful,<br/>language, TR-MMLU sample]
  end
  subgraph Serve["S2 · Mac (8 GB M2)"]
    DEV --> MRG[merge LoRA -> bf16 -> MLX 3-bit]
    MRG --> PROV[provider local-bilge<br/>picked in the model menu]
  end
  PROV --> TEST[S3 · preregistered test, read once]
```

Why C: it trains the failure we measured (unfaithful answers and missing abstention) directly, the
distractors come from retrieval v4's own top-10 (the real distribution), and the data pipeline
reuses modules already in the repo (`retrieval_lab`, `claim_coverage`). Score in the plan:
potential 90, feasibility 86, speed 82 → **87/100**.

## 4. Fast fallback: A — Bilge-SFT (classic instruct)

A uses the same notebook and serving path. The only difference is the data: general Turkish
instruct rows plus plain RAG answers (question + the retrieved context → answer), without the
distractor construction. It is quicker to build and slightly weaker on faithfulness. Score:
potential 80, feasibility 92, speed 88 → **86/100**.

```mermaid
flowchart LR
  subgraph Colab["Colab A100"]
    D1[general TR instruct ~20k] --> MIX[mix + ChatML]
    D2[adviSU RAG answers ~3k<br/>teacher + grounding filter] --> MIX
    MIX --> SFT[QLoRA SFT<br/>assistant-only loss]
    SFT --> MRG[merge -> bf16]
  end
  MRG --> Q[Mac: stream_quantize.py<br/>MLX 3-bit ~4.3 GB]
  Q --> P[provider local-bilge]
  subgraph adviSU["adviSU pipeline (unchanged)"]
    R[retrieval v4] --> P --> G[grounding v2 + confidence]
  end
```

**Gate G-1 (end of S1, 1 Jan):** if the RAFT set has fewer than 1,500 clean rows, the MVP ships as
A, and C moves to v1.2. Because A and C share the notebook, the model name, the provider and the
evaluation, the switch costs no rework.

Architectures B (SFT + DPO, 80/100) and D (Bilge only for query rewriting, Llama keeps answering,
78/100) are not in the MVP. B is the v1.2 step if faithfulness stays under 0.80 (task C-505).

## 5. Target architecture after v1.1

```mermaid
flowchart LR
  U[student question] --> SAFE[language + safety + guardrails]
  SAFE --> INT[intent v2]
  INT -->|deterministic path| DET[degree audit / planner / tools] --> OUT
  INT -->|RAG path| RET[retrieval v4]
  RET --> FOC[context focus]
  FOC --> PICK{model picker}
  PICK -->|default if D-08 says so| BIL[local-bilge<br/>adviSU-Bilge-9B-TR MLX 3-bit]
  PICK --> LLA[local Llama 3.1 8B]
  PICK -->|explicit choice| GRQ[Groq gpt-oss-120b]
  BIL --> VAL[output validation + claim_coverage v2 + confidence]
  LLA --> VAL
  GRQ --> VAL
  VAL --> OUT[answer + sources]
```

Only the provider layer changes. Retrieval, intent, deterministic engines, safety and grounding
stay as they are, so a regression in any of them is a bug, not a trade-off.

## 6. How we know it worked

Written down before training (task D-05) and read once (task C-301):

1. **Primary:** acceptable ≥ 0.80 and faithful ≥ 0.80 on the generation test split, better than
   Llama in a paired bootstrap.
2. **Ragas four metrics** (faithfulness, answer relevance, context precision, context recall) with a
   judge from a different model family, run twice with swapped positions.
3. **Guards:** language match 1.00; retrieval Recall@10 ≥ 0.97; TurkishMMLU-style 500-question
   sample at most 2 points below the base model.
4. **Contamination:** training question families are disjoint from every frozen test split.

## 7. Hardware and memory

- Training: Google Colab, A100 (40 GB with QLoRA; bf16 LoRA if an 80 GB card is given). Budget and
  how to run: [COLAB.md](COLAB.md).
- Serving: the 8 GB M2 Mac. Bilge-9B at 3 bits is about 4.3 GB versus 3.5 GB for Llama, and the API
  already sits near the limit (`CLAUDE.md` §11). K-206 measures it; D-07 decides the fallback
  (2.5-bit / mixed precision, or turning off intent e5-base during evaluation).

## 8. Out of scope for v1.1

Next.js migration, the `/documentation` page, the `main.py` split and the dead-code removal are
real goals of this project, but they are scheduled after the MVP (S4–S5 if time allows, otherwise
v1.2) so the model is not integrated into a moving codebase. Bilge-embedding-1B and
Bilge-gemma3-27b-translate are downloaded (see [DRIVE.md](DRIVE.md)) but not used in v1.1.
