"""Chat-template install and checks for the Bilge tokenizer.

What: puts the ChatML template on a tokenizer and asserts, on the real tokenizer, the three
properties that decision_brief_D01_D03.md section 2.1 could only check on a stand-in:
  1. only the assistant answer and its ``<|im_end|>`` are in the loss;
  2. the serving prompt is an exact token prefix of the training row;
  3. one ``<|im_start|>`` per message, i.e. no extra bos is added by the tokenizer.
Used by: the Colab notebook before training starts; ``training/tests``.
Notes: Bilge's bos IS ``<|im_start|>``, so any path that adds bos on top of the template puts two
turn markers at the start of a row. Check 3 covers the token ids training uses
(``apply_chat_template``). ``plain_tokenize_adds_bos`` reports the same risk for code that
tokenizes the rendered text with ``add_special_tokens=True``; ``local_llm/mlx_server.py`` passes
token ids from ``apply_chat_template``, so serving today is not exposed to it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

IM_START = "<|im_start|>"
IM_END = "<|im_end|>"
PAD = "<|pad|>"

# A neutral three-turn sample: system, user, assistant. Turkish characters on purpose.
SAMPLE_MESSAGES: list[dict[str, str]] = [
    {"role": "system", "content": "Sen Sabancı Üniversitesi öğrencilerine yardım eden bir akademik danışmansın."},
    {"role": "user", "content": "[1] CS 201 ön koşulu: CS 102.\n\nSoru: CS 201'in ön koşulu nedir?"},
    {"role": "assistant", "content": "CS 201'in ön koşulu CS 102'dir [1]."},
]


class TemplateCheckError(AssertionError):
    """Raised when the template and tokenizer do not satisfy the training/serving contract."""


@dataclass
class TemplateReport:
    ok: bool
    failures: list[str] = field(default_factory=list)
    special_ids: dict[str, int] = field(default_factory=dict)
    loss_text: str = ""
    plain_tokenize_adds_bos: bool | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "failures": list(self.failures),
            "special_ids": dict(self.special_ids),
            "loss_text": self.loss_text,
            "plain_tokenize_adds_bos": self.plain_tokenize_adds_bos,
        }


def load_template(path: str | Path) -> str:
    text = Path(path).read_text(encoding="utf-8")
    if "{% generation %}" not in text:
        raise TemplateCheckError("template has no {% generation %} block: assistant-only loss would be empty")
    return text


def install(tokenizer: Any, path: str | Path) -> Any:
    """Set the template and the pad token on ``tokenizer`` in place and return it."""
    tokenizer.chat_template = load_template(path)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = PAD
    return tokenizer


def _ids(encoded: Any) -> list[int]:
    ids = encoded["input_ids"] if isinstance(encoded, dict) or hasattr(encoded, "keys") else encoded
    if ids and isinstance(ids[0], list):  # batched shape from some versions
        ids = ids[0]
    return list(ids)


def check(tokenizer: Any, messages: list[dict[str, str]] | None = None) -> TemplateReport:
    """Run the three contract checks. Never raises; see ``assert_ok``."""
    messages = messages or SAMPLE_MESSAGES
    failures: list[str] = []
    special: dict[str, int] = {}

    for tok in (IM_START, IM_END, PAD):
        ids = tokenizer.encode(tok, add_special_tokens=False)
        if len(ids) != 1:
            failures.append(f"{tok} is not a single token ({ids})")
        else:
            special[tok] = ids[0]
    if len(set(special.values())) != len(special):
        failures.append(f"special tokens share ids: {special}")
    if tokenizer.eos_token != IM_END:
        failures.append(f"eos_token is {tokenizer.eos_token!r}, expected {IM_END!r}")
    if tokenizer.pad_token == tokenizer.eos_token:
        failures.append("pad_token equals eos_token: the stop token would be masked as padding")

    report = TemplateReport(ok=False, failures=failures, special_ids=special)
    if failures:
        return report

    # Check 1: loss mask.
    enc = tokenizer.apply_chat_template(
        messages, tokenize=True, return_dict=True, return_assistant_tokens_mask=True
    )
    train_ids = _ids(enc)
    mask = list(enc["assistant_masks"])
    if mask and isinstance(mask[0], list):
        mask = mask[0]
    loss_ids = [t for t, m in zip(train_ids, mask) if m]
    report.loss_text = tokenizer.decode(loss_ids, skip_special_tokens=False)
    expected = "".join(m["content"] + IM_END for m in messages if m["role"] == "assistant")
    if report.loss_text != expected:
        failures.append(f"loss covers {report.loss_text!r}, expected {expected!r}")
    if loss_ids and loss_ids[-1] != special[IM_END]:
        failures.append("last loss token is not <|im_end|>: the model would not learn to stop")

    # Check 2: serving prompt is a token prefix of the training row.
    if messages[-1]["role"] == "assistant":
        prompt = tokenizer.apply_chat_template(
            messages[:-1], tokenize=True, return_dict=True, add_generation_prompt=True
        )
        prompt_ids = _ids(prompt)
        if train_ids[: len(prompt_ids)] != prompt_ids:
            failures.append("serving prompt is not an exact token prefix of the training row")

    # Check 3: one <|im_start|> per message.
    n_start = train_ids.count(special[IM_START])
    if n_start != len(messages):
        failures.append(f"{n_start} <|im_start|> tokens for {len(messages)} messages (extra bos?)")

    # Serving-side risk, reported but not a failure: tokenizing the rendered text with specials on.
    rendered = tokenizer.apply_chat_template(messages, tokenize=False)
    plain = tokenizer(rendered, add_special_tokens=True)["input_ids"]
    report.plain_tokenize_adds_bos = plain.count(special[IM_START]) > len(messages)

    report.ok = not failures
    return report


def assert_ok(tokenizer: Any, messages: list[dict[str, str]] | None = None) -> TemplateReport:
    report = check(tokenizer, messages)
    if not report.ok:
        raise TemplateCheckError("; ".join(report.failures))
    return report


def loss_token_ids(example: dict[str, Any]) -> list[int]:
    """Token ids that count in the loss for one row as the trainer prepared it.

    TRL versions differ: newer ones store ``labels`` (-100 outside the loss), older ones
    ``assistant_masks`` or ``completion_mask``. All three are handled so the notebook's sanity
    check does not depend on the TRL version Colab installs.
    """
    ids = list(example["input_ids"])
    if "labels" in example:
        return [t for t, lab in zip(ids, example["labels"]) if lab != -100]
    for key in ("assistant_masks", "completion_mask"):
        if key in example:
            return [t for t, m in zip(ids, example[key]) if m]
    raise KeyError("prepared row has no labels, assistant_masks or completion_mask")
