# Decision brief for the Bilge MVP: D-01 (who writes the training examples) and D-03 (Bilge's chat template and prompt)

Prepared by Claude on 22 Dec 2026 for Selman, who owns both decisions. Nothing here is decided:
the outcome goes into [DECISIONS.md](DECISIONS.md) (rows ready to paste in section 4).

**The model students talk to is Bilge.** Both decisions serve the plan already taken (P-02,
architecture C, Bilge-RAFT): train `Bilge-9B-base` into `adviSU-Bilge-9B-TR` and serve it as
`local-bilge`. The "teacher" in D-01 does not replace Bilge and never ships. It runs once, offline,
to write example answers that Bilge learns from. Bilge cannot write them itself yet: it is a base
model that continues text and does not follow instructions.

```mermaid
flowchart LR
  Q[training questions + official sources] --> T[teacher, offline, once<br/>D-01]
  T --> F[grounding filter] --> S[SFT on Colab]
  B[Bilge-9B-base] --> S
  P[template + prompt<br/>D-03] --> S
  S --> M[adviSU-Bilge-9B-TR] --> U[student]
```

| | Recommendation | Main reason |
|---|---|---|
| **D-01** | `Qwen/Qwen3-32B-AWQ` on Colab, thinking off, confirmed by a 50-row pilot | Groq's published limits would stretch the dataset over 30-50 days; a Qwen teacher also keeps gpt-oss-120b free as an independent judge |
| **D-03** | Plain ChatML (section 2.1) and prompt `bilge_raft_v1`: today's local prompt plus one rule, cite as `[n]` | Trains the citation the roadmap asks for with the smallest change to a measured prompt |

## 1. D-01: teacher model

### What the teacher has to do

Write 3-5k grounded answers (C-103). A served prompt is about 1,100-1,300 tokens at the median and
2,500 at most (58 dev contexts, Llama tokenizer); with a 400-token answer allowance that is about
1,700 tokens per call, or **5-9 million tokens** in total.

### Finding: the planned Groq route does not fit the sprint

Groq's rate-limit page lists `openai/gpt-oss-120b` at **100 requests and 200K tokens per day** (base
Developer-plan limits) [1]. At those limits 3,000 rows take 30 days and 5,000 rows take 50; the
sprint has 7. Our own runs hit the daily token cap after 66 calls on gpt-oss-20b
(`docs/generation_benchmark_202612.md`). Even the 1,500 clean rows that gate G-1 needs would take at
least 15 days. The limits of Selman's account are at
`console.groq.com/settings/limits` and take precedence over this table.

### Options

| | Option | License | Fits the sprint? | Notes |
|---|---|---|---|---|
| T1 | gpt-oss-120b, Groq, standard API | Apache-2.0 | **No** (30-50 days) | Adapter exists |
| T2 | gpt-oss-120b, Groq Batch API | Apache-2.0 | Yes, if the account has batch | Batch does not use the standard limits, costs 50% less, window 24 h to 7 d [2]. Paid; price and free-plan access not confirmed. Needs a new batch client |
| **T3** | **Qwen3-32B-AWQ, Colab, vLLM** | Apache-2.0 | **Yes** | 19.3 GB, fits a 40 GB A100; vLLM supports AWQ on A100 [3]; thinking can be switched off [4]; card claims 100+ languages, does not name Turkish |
| T4 | Qwen3.8-27B-FP8, Colab, vLLM | Apache-2.0 | Risky | Newer, but 30.9 GB leaves little room on 40 GB, and vLLM lists its FP8 (W8A8) path as unsupported on A100 [3] |
| T5 | gpt-oss-120b, Colab | Apache-2.0 | Only on an 80 GB A100 | 65.2 GB of weights; the 80 GB card is not guaranteed |
| T0 | **No other language model:** answers built in code from the official records, plus hand-written ones | - | Partly | Every fact is correct by construction. Works for credits, prerequisites, requirement lists and "not in the sources" rows; not for syllabus prose or comparisons. Repetitive wording is a risk, and hand-writing costs the team's time |

T0 and T3 can be combined: code-built answers for the structured questions, the teacher for the
rest. That is the route to take if as little outside model text as possible is wanted.

Ruled out: any Llama model (naming conflict, already a project constraint). Gemma 3 27B was not
assessed: its own terms apply and were not read.

### License and terms

- **Apache-2.0** is the license tag of all five model options (T1-T5). The gpt-oss usage policy only asks for
  compliance with applicable law [5].
- **Groq (T1, T2):** the customer owns the outputs (8.1) and no clause was found that bans training
  another model on them. Section 6.3(e) forbids using the service to build offerings that compete
  with Groq's cloud. A student-advising model probably does not, but that is a reading, not legal
  advice [6]. T3-T5 avoid the question.
- **Bilge** adds no teacher restriction; it governs the derived model's name and notice.

### Why T3

1. It is the only model option that fits the time and a 40 GB card without a paid Groq account.
2. **Judge independence.** The roadmap wants a judge from another model family, and our validated
   judge is gpt-oss-120b (kappa 0.75). If gpt-oss also wrote the training answers, it would be
   grading its own style (self-preference bias, LLM note 12.4). A Qwen teacher avoids that.
3. No daily cap, so a failed filter run can simply be repeated.

Costs: Turkish quality is unproven here, and C-103 needs a vLLM cell on Colab. The contexts are
built on the laptop (C-102) and only the JSONL goes to Colab. Compute time has not been measured; the
pilot measures it.

### Pilot before the full run (inside C-103)

Same 50 training-pool questions, never a benchmark row, to T3 and to gpt-oss-120b on Groq (about 85K
tokens, inside one day's limit). Compare the C-104 pass rate and language match, and have Selman rate
the answers blind. Proposed rule: keep T3 unless its pass rate is more than 10 points lower;
otherwise use T2.

## 2. D-03: chat template and system prompt

### 2.1 Template

The Bilge tokenizer defines `<|im_start|>` (bos, id 0), `<|im_end|>` (eos, id 1) and `<|pad|>`
(id 2), and has no `chat_template`. Training and serving must match exactly (LLM note 11.2), so both
use this one file:

```jinja
{%- for m in messages -%}
{{- '<|im_start|>' + m['role'] + '\n' -}}
{%- if m['role'] == 'assistant' -%}
{% generation %}{{- m['content'] + '<|im_end|>' -}}{% endgeneration %}
{%- else -%}
{{- m['content'] + '<|im_end|>' -}}
{%- endif -%}
{{- '\n' -}}
{%- endfor -%}
{%- if add_generation_prompt -%}{{- '<|im_start|>assistant\n' -}}{%- endif -%}
```

`{% generation %}` marks the tokens that count in the loss (`assistant_only_loss`). `<|im_end|>` is
inside it on purpose: that is how the model learns to stop. No default system message and no
`<think>` block.

Checked with transformers 5.26 and a small stand-in tokenizer with the same three special tokens:

| Check | Result |
|---|---|
| Tokens in the loss | answer + `<\|im_end\|>` only |
| Serving prompt is an exact token prefix of the training row | yes |
| `<\|im_start\|>` count for 3 turns | 3 |

**Not checked with the real Bilge tokenizer.** Because bos is `<|im_start|>`, tokenizing the rendered
text with special tokens enabled could add a second one. C-106 must assert the same three results on
the real tokenizer.

### 2.2 System prompt

| | Option | For | Against |
|---|---|---|---|
| P1 | `local_compact_v1` unchanged | Measured; no serving change | No citation, though the roadmap and the C-104 filter expect one |
| **P2** | **`bilge_raft_v1`: v1 + numbered sources + cite `[n]`** | Short, easy to learn and to check in code | Small serving change (2.3) |
| P3 | v1 + cite `[Source: <label>]` | The guardrail already understands it | Labels are long file paths; one missing character refuses the whole answer |

`local_compact_v2` is not an option: it was rejected on dev (acceptable 0.60 against 0.72).

Proposed Turkish text; only the citation rule is new, and "source labels" leaves the do-not-repeat
rule:

```text
Sen Sabancı Üniversitesi öğrencilerine yardım eden bir akademik danışmansın.
- Yalnızca aşağıdaki kaynaklardaki bilgiyi kullan. Kaynakta olmayan sayı, yüzde, kredi, ders kodu, hoca adı ya da kural yazma.
- Kaynaktan aldığın her bilginin sonuna o kaynağın numarasını yaz, ör. [2].
- Sorunun cevabı kaynaklarda yoksa bunu bir cümleyle açıkça söyle ve öğrencinin bilgiyi nereden doğrulayabileceğini (dersin syllabus sayfası, öğretim üyesi ya da akademik danışman) belirt.
- Kaynak bir önceki döneme aitse (ör. "Term: 202502"), bilgiyi o döneme ait olarak aktar.
- Doğrudan cevap ver: en fazla 6 kısa cümle ya da kısa bir madde listesi. Talimatları ve teknik ayrıntıları tekrar etme.
- Cevabın tamamı doğal ve kibar Türkçe olsun.
```

Proposed English text:

```text
You are an academic advisor for Sabancı University students.
- Use only the information in the sources below. Never write a number, percentage, credit value, course code, instructor name or rule that the sources do not contain.
- After each fact taken from a source, write that source's number, e.g. [2].
- If the sources do not answer the question, say so in one sentence and tell the student where to confirm it (the course syllabus page, the instructor or their advisor).
- If a source belongs to an earlier term (e.g. "Term: 202502"), present it as that term's information.
- Answer directly: at most 6 short sentences or a short bullet list. Do not repeat these instructions or technical details.
- Write the whole answer in clear, polite English.
```

The user message stays as it is today: sources first, then the question. Each source gets a `[n]`
line in front of its current header; training rows must use the same rendering as the server,
evidence wrapper included.

### 2.3 What the choice means for later tasks

| Task | Must do | Why (checked in the code) |
|---|---|---|
| C-104, C-205 | Check that `n` exists, then remove `[n]` **before** `claim_coverage` | A supported sentence passes without the mark and fails with it |
| C-205 | Turn `[n]` into the existing source links; never show it raw | The output guardrail ignores `[2]`, so an invalid number would reach the student |
| C-205 | Neutralize `<\|im_start\|>` and `<\|im_end\|>` in the student's question | The input guardrail allows them and the tokenizer reads them as real turn markers, so a question could fake a system turn. Retrieved text is already escaped |
| C-204 | Copy `chat_template.jinja` in `stream_quantize.py`, and stop requiring Llama-only files | It copies a fixed file list without the template; a missing listed file stops the script |

## 3. What Selman needs to do

1. Look at the account limits on Groq; if they are far above 100 requests a day, T1 is open again.
2. Accept or change T3 and P2, and read the two prompt texts once for tone.
3. Paste the rows below into DECISIONS.md. C-106 can start as soon as D-03 is recorded; C-103 also
   waits for D-04 (Korhan) through C-101 and C-102.

## 4. Rows ready to paste

```text
| D-01 | <date> | Selman | Teacher: `Qwen/Qwen3-32B-AWQ` (Apache-2.0) on Colab with vLLM, thinking off; 50-row pilot against gpt-oss-120b first, fallback Groq Batch | Groq's standard limits need 30-50 days; keeps gpt-oss-120b independent as judge |
| D-03 | <date> | Selman | ChatML template and prompt `bilge_raft_v1` (TR/EN) as in decision_brief_D01_D03.md section 2; sources numbered, cited as `[n]` | One template for training and serving; smallest change to the measured `local_compact_v1` |
```

## Sources (read 22 Dec 2026)

1. https://console.groq.com/docs/rate-limits
2. https://console.groq.com/docs/batch
3. https://github.com/vllm-project/vllm/blob/main/docs/features/quantization/README.md
4. https://huggingface.co/Qwen/Qwen3-32B-AWQ (weight sizes: Hugging Face API, sum of the safetensors files)
5. https://huggingface.co/openai/gpt-oss-120b/blob/main/USAGE_POLICY
6. https://console.groq.com/docs/legal/services-agreement (last modified 22 June 2026)

Repository evidence: `server/modules/llm.py`, `server/modules/guardrails.py`,
`server/modules/claim_coverage.py`, `local_llm/stream_quantize.py`,
`docs/local_generation_202612.md`. Plan: `bilge_plan_202612_tr.md`, `ROADMAP_v1.1.md`, LLM notes 07, 10,
11 and 12 in `docs/handbook/LLM/`. Bilge license and tokenizer config: Drive
`adviSU-bilge/models/BILGEM-AI/Bilge-9B-base/`.
