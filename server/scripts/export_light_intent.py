"""Export the lexical intent classifier for instances with too little memory for an encoder.

The intent-v2 benchmark measured `tfidf_lr` (no encoder, about 2 ms) next to the selected
multilingual-e5-base classifier: routing-stack macro-F1 0.713 against 0.860 on dev, and 0.588 for
the older MiniLM classifier. This writes that candidate, fitted on the train split with the
temperature and threshold already recorded in outputs/intent_v2/dev_results.json. It reads neither
the test split nor chooses anything new.

    python server/scripts/export_light_intent.py

Used through INTENT_V2_CLASSIFIER_PATH and INTENT_V2_SELECTION_PATH (see render.yaml).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib

SERVER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVER))

from evaluation import benchmark_intent_v2 as bench  # noqa: E402

ARTIFACT = SERVER / "models" / "intent_v2_light.joblib"
SELECTION = SERVER / "models" / "intent_v2_light.json"
NAME = "tfidf_lr"


def main() -> None:
    train, dev = bench.load_rows("train"), bench.load_rows("dev")
    recorded = json.loads(bench.DEV_RESULTS.read_text(encoding="utf-8"))[NAME]
    selection = json.loads(bench.SELECTION_PATH.read_text(encoding="utf-8"))
    candidate = bench.tfidf_candidate(train, dev)
    predictions = candidate.predict_proba([row["text"] for row in dev]).argmax(1)
    score = round(bench.macro_f1([row["label"] for row in dev], [bench.LABELS[i] for i in predictions]), 4)
    measured = selection["candidates_dev"][NAME]
    if score != measured["standalone"]:
        raise SystemExit(f"dev macro-F1 {score} differs from the recorded {measured['standalone']}")
    joblib.dump(
        {
            **candidate.artifact,
            "labels": list(bench.LABELS),
            "temperature": recorded["temperature"],
            "threshold": recorded["tau"],
            "abstain_label": bench.ABSTAIN_LABEL,
            "dev_macro_f1_standalone": score,
            "params": candidate.params,
        },
        ARTIFACT,
        compress=3,
    )
    shipped = selection["shipped_classifier_stack_dev_macro_f1"]
    SELECTION.write_text(
        json.dumps(
            {
                "winner": NAME,
                "beats_shipped": measured["stack"] > shipped,
                "stack_dev_macro_f1": measured["stack"],
                "shipped_classifier_stack_dev_macro_f1": shipped,
                "reason": "chosen for memory on small instances; the measured winner stays "
                + selection["winner"],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(ARTIFACT.name, ARTIFACT.stat().st_size, "bytes, dev macro-F1", score)


if __name__ == "__main__":
    main()
