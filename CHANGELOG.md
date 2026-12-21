# Changelog

Versions are explained in `docs/project/BRANCHING.md`.

## v1.0.1 — 21 Dec 2026 (`dev`)

Planning release for v1.1 "Bilge". No application code changed.

- Plan: architecture C (Bilge-RAFT) for the MVP, A (Bilge-SFT) as fast fallback
  (`docs/project/ROADMAP_v1.1.md`, original Turkish analysis in `docs/project/bilge_plan_202612_tr.md`).
- Backlog of 41 tasks over Sprint 0–5 and v1.2, with owners (Selman, Korhan, Claude)
  (`docs/project/BACKLOG.md`, `backlog.csv`), sprint calendar (`SPRINTS.md`), decision log
  (`DECISIONS.md`).
- Branch model `main` / `llama` / `dev` / `selman` / `korhan` / `claude` (`BRANCHING.md`).
- Colab and Google Drive guides (`COLAB.md`, `DRIVE.md`).
- `CLAUDE.md` section 0 and `DEVELOPERS.md` for the hand-off.
- Course handbook notes (LLM, NLP, ML, DB, DL, NetSci, SE) in `docs/handbook/`.
- Google Drive `adviSU-bilge/`: Bilge weights (70.3 GB), full handbook sources, docs snapshot.

## v1.0.0 — 18 Dec 2026 (`main`, `llama`)

Working release: local Llama 3.1 8B Instruct (MLX 3-bit) by default, Groq `openai/gpt-oss-120b`
on explicit choice; retrieval v4 (test Recall@10 0.972), intent v2, grounding v2. See `README.md`.
