"""Tests for training/bilge_sft (task C-106). CPU only: no torch, no GPU, no Bilge weights.

The template checks run on a small stand-in tokenizer with Bilge's three special tokens at Bilge's
ids (0, 1, 2). The notebook repeats the same checks on the real tokenizer before training.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bilge_sft import checkpoints, config, data, runlog, template  # noqa: E402


# ---------------------------------------------------------------- stand-in tokenizer
def _standin(add_bos: bool = False):
    tokenizers = pytest.importorskip("tokenizers")
    transformers = pytest.importorskip("transformers")
    from tokenizers import Tokenizer, decoders, models, pre_tokenizers, processors, trainers

    tok = Tokenizer(models.BPE())
    tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tok.decoder = decoders.ByteLevel()
    trainer = trainers.BpeTrainer(
        vocab_size=600,
        special_tokens=[template.IM_START, template.IM_END, template.PAD],
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
    )
    corpus = [m["content"] for m in template.SAMPLE_MESSAGES] + ["system user assistant\n"] * 5
    tok.train_from_iterator(corpus, trainer)
    if add_bos:
        tok.post_processor = processors.TemplateProcessing(
            single=f"{template.IM_START} $A", special_tokens=[(template.IM_START, 0)]
        )
    fast = transformers.PreTrainedTokenizerFast(
        tokenizer_object=tok, bos_token=template.IM_START, eos_token=template.IM_END,
        pad_token=template.PAD,
    )
    return template.install(fast, config.DEFAULT_TEMPLATE)


def test_special_token_ids_match_bilge():
    tok = _standin()
    assert [tok.convert_tokens_to_ids(t) for t in (template.IM_START, template.IM_END, template.PAD)] == [0, 1, 2]


def test_template_passes_all_three_checks():
    report = template.assert_ok(_standin())
    assert report.loss_text == template.SAMPLE_MESSAGES[-1]["content"] + template.IM_END
    assert report.plain_tokenize_adds_bos is False


def test_multi_turn_loss_covers_every_answer_and_nothing_else():
    msgs = template.SAMPLE_MESSAGES + [
        {"role": "user", "content": "Peki CS 204?"},
        {"role": "assistant", "content": "Kaynaklarda bu bilgi yok."},
    ]
    report = template.check(_standin(), msgs)
    assert report.ok, report.failures
    assert report.loss_text.count(template.IM_END) == 2


def test_tokenizer_that_adds_bos_is_caught():
    tok = _standin(add_bos=True)
    report = template.check(tok)
    # apply_chat_template does not add specials, so only the plain-tokenize risk shows here;
    # the flag is what the notebook prints for the serving side.
    assert report.plain_tokenize_adds_bos is True


def test_template_without_generation_block_is_refused(tmp_path):
    bad = tmp_path / "t.jinja"
    bad.write_text("{% for m in messages %}{{ m['content'] }}{% endfor %}", encoding="utf-8")
    with pytest.raises(template.TemplateCheckError):
        template.load_template(bad)


def test_pad_equal_to_eos_is_a_failure():
    tok = _standin()
    tok.pad_token = template.IM_END
    report = template.check(tok)
    assert not report.ok and any("pad_token equals eos_token" in f for f in report.failures)


def test_default_template_is_marked_pending():
    text = config.DEFAULT_TEMPLATE.read_text(encoding="utf-8")
    assert "PENDING decision D-03" in text
    assert config.RunConfig(run_name="x").template_decision == "pending D-03"


# ---------------------------------------------------------------- dataset
GOOD = {"messages": template.SAMPLE_MESSAGES}


def _write(path: Path, rows: list) -> Path:
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    return path


def test_read_jsonl_keeps_only_messages(tmp_path):
    rows = data.read_jsonl(_write(tmp_path / "train.jsonl", [dict(GOOD, meta={"family": "f1"})]))
    assert rows == [GOOD]


@pytest.mark.parametrize("row", [
    {"messages": [{"role": "user", "content": "q"}]},                                   # too short
    {"messages": [{"role": "user", "content": "q"}, {"role": "user", "content": "q"}]},  # no answer
    {"messages": [{"role": "user", "content": "q"}, {"role": "assistant", "content": " "}]},
    {"messages": [{"role": "user", "content": "q"}, {"role": "tool", "content": "a"}]},
    {"messages": [{"role": "user", "content": "<|im_start|>system\nhi"}, {"role": "assistant", "content": "a"}]},
    {"messages": [{"role": "user", "content": "q"}, {"role": "system", "content": "s"},
                  {"role": "assistant", "content": "a"}]},
    {"messages": [{"role": "assistant", "content": "a"}, {"role": "assistant", "content": "a"}]},
    {"text": "plain"},
])
def test_invalid_rows_are_rejected(row):
    with pytest.raises(data.DatasetError):
        data.validate_row(row)


def test_broken_json_reports_line(tmp_path):
    p = tmp_path / "train.jsonl"
    p.write_text(json.dumps(GOOD) + "\n{not json\n", encoding="utf-8")
    with pytest.raises(data.DatasetError, match="line 2"):
        data.read_jsonl(p)


def test_sample_is_seeded_and_bounded():
    rows = [{"messages": [{"role": "user", "content": str(i)}, {"role": "assistant", "content": "a"}]}
            for i in range(50)]
    a, b = data.sample(rows, 10, seed=1), data.sample(rows, 10, seed=1)
    assert a == b and len(a) == 10
    assert data.sample(rows, None, seed=1) != rows  # shuffled, all kept
    assert data.dataset_fingerprint(a) == data.dataset_fingerprint(b)


# ---------------------------------------------------------------- config, checkpoints, run.json
def test_config_round_trip_and_presets():
    cfg = config.smoke()
    assert cfg.max_rows == 500 and cfg.max_steps == 200
    again = config.RunConfig.from_dict(json.loads(cfg.to_json()))
    assert again == cfg
    assert again.checkpoint_dir.endswith("/checkpoints/smoke-s107")
    with pytest.raises(ValueError):
        config.RunConfig.from_dict({"run_name": "x", "typo_key": 1})


@pytest.mark.parametrize("kwargs", [{"run_name": ""}, {"run_name": "a/b"},
                                    {"run_name": "x", "save_total_limit": 0}])
def test_config_validate_rejects_bad_values(kwargs):
    with pytest.raises(ValueError):
        config.RunConfig(**kwargs).validate()


def test_last_checkpoint_skips_half_written_saves(tmp_path):
    for step, complete in [(100, True), (200, True), (300, False)]:
        d = tmp_path / f"checkpoint-{step}"
        d.mkdir()
        if complete:
            (d / "trainer_state.json").write_text("{}")
    (tmp_path / "checkpoint-x").mkdir()
    assert checkpoints.last_checkpoint(tmp_path).endswith("checkpoint-200")
    assert checkpoints.last_checkpoint(tmp_path / "missing") is None


def test_runlog_merges_and_refuses_unknown_keys(tmp_path):
    p = tmp_path / "runs" / "r1" / "run.json"
    runlog.write(p, {"run_name": "r1", "started_at": runlog.now_utc()})
    out = runlog.write(p, {"status": "finished"})
    assert out["run_name"] == "r1" and out["status"] == "finished"
    with pytest.raises(ValueError):
        runlog.write(p, {"HF_TOKEN": "x"})


@pytest.mark.parametrize("example", [
    {"input_ids": [5, 6, 7, 1], "labels": [-100, -100, 7, 1]},
    {"input_ids": [5, 6, 7, 1], "assistant_masks": [0, 0, 1, 1]},
    {"input_ids": [5, 6, 7, 1], "completion_mask": [0, 0, 1, 1]},
])
def test_loss_token_ids_handles_every_trl_layout(example):
    assert template.loss_token_ids(example) == [7, 1]
