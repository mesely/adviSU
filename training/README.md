# training/: QLoRA SFT of Bilge-9B-base (v1.1 "Bilge")

Code that turns `BILGEM-AI/Bilge-9B-base` into `adviSU-Bilge-9B-TR`. It runs on Google Colab (A100);
nothing in the product imports it. Plan: `docs/project/ROADMAP_v1.1.md`; Colab rules:
`docs/project/COLAB.md`; Drive layout: `docs/project/DRIVE.md`.

| Path | What |
|---|---|
| `colab/bilge_sft.ipynb` | The training notebook (task C-106). Open it in Colab from GitHub, branch `dev`. |
| `bilge_sft/config.py` | `RunConfig`, presets `smoke` (S-107) and `full` (C-201), Drive paths |
| `bilge_sft/template.py` | Installs the chat template and checks it on the real tokenizer before training |
| `bilge_sft/data.py` | Reads and validates `train.jsonl`; seeded sample; dataset fingerprint |
| `bilge_sft/checkpoints.py` | Newest complete checkpoint on Drive, for resuming after a disconnect |
| `bilge_sft/runlog.py` | Writes `runs/<run>/run.json` from an allow-list of fields |
| `templates/chatml_bilge.jinja` | ChatML template for training and serving. **Pending decision D-03** |
| `samples/format_check.jsonl` | Four placeholder rows to check the notebook's cells; never a training set |
| `tests/` | CPU tests (no GPU, no weights): `pytest -q training/tests` |

## Dataset contract (what C-105 writes)

`adviSU-bilge/datasets/<version>/train.jsonl`, one JSON object per line:

```json
{"messages": [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]}
```

- Optional first `system` message, then alternating `user` / `assistant`, ending with `assistant`.
- Only `role` and `content` per message. Other top-level keys (family, source ids) are allowed and
  ignored by training.
- No `<|im_start|>`, `<|im_end|>` or `<|pad|>` inside any content: they would fake a turn boundary.
- The loss covers every assistant message plus its `<|im_end|>` and nothing else.

## Chat template and D-03

The template is option 2.1 of `docs/project/decision_brief_D01_D03.md`. Until Selman records D-03,
`RunConfig.template_decision` is `"pending D-03"` and every `run.json` carries it. When D-03 is
recorded: change the template file if the decision differs, set `template_decision` to `"D-03"`,
and run the tests. The notebook stops before training if the template fails any of these on the
real Bilge tokenizer:

1. only the answer and its `<|im_end|>` are in the loss;
2. the serving prompt is an exact token prefix of the training row;
3. one `<|im_start|>` per message (Bilge's bos is `<|im_start|>`, so an extra bos would double it).

## What was checked without a GPU

- `pytest -q training/tests`: 27 tests, with a stand-in tokenizer that has Bilge's three special
  tokens at Bilge's ids 0, 1, 2.
- The notebook's trainer cells (TRL `SFTTrainer`, `assistant_only_loss`, LoRA on the Qwen3
  projections, checkpoint every N steps, resume) ran on CPU with a tiny random Qwen3 model: labels
  covered only the answer and `<|im_end|>`, and a second trainer resumed from the last checkpoint.
- Not checked: 4-bit loading with bitsandbytes, the real Bilge tokenizer and weights, memory and
  speed on an A100. Task S-107 checks those.
