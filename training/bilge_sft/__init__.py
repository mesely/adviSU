"""Training helpers for adviSU-Bilge-9B-TR (task C-106).

What: configuration, chat-template checks, dataset validation, checkpoint and run-log helpers
that the Colab notebook ``training/colab/bilge_sft.ipynb`` imports.
Used by: the notebook (on Colab, A100) and ``training/tests`` (on CPU, no GPU or weights).
Notes: nothing here imports torch, so the checks run in the API container and in CI.
"""

__all__ = ["config", "template", "data", "checkpoints", "runlog"]
