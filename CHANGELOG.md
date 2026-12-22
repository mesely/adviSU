# Changelog

Versions are explained in `docs/project/BRANCHING.md`.

## Unreleased

- Web app moved from Vite and react-router to Next.js 16 (App Router, static export). Same addresses,
  same design. npm is the only package manager.
- `/scrum` (also `/backlog`): sprint board for the team with sprints, dates, owners, dependencies and
  a guide to the architecture and technologies. Admin only. Git copy: `data/project/board.json`,
  which replaces `docs/project/backlog.csv`.
- Docker for daily work: `make dev`, `make test`, `make test-mobile`, `make up`. Python packages are
  pinned to the tested versions.
- `.env.example` works as it is: demo accounts match the sign-in page, and hosted models are offered
  only after a key is set. Docker ports are published on this computer only (`BIND_ADDRESS`).
- The local model address may also be `host.docker.internal`, Docker's name for the same computer.
- Removed code that nothing used (20 functions, `modules/pdf_handlers.py`, `server/test.py`, three UI
  components, the Streamlit dev container, an unrelated tutorial PDF and image). Retired logos moved
  from the public site to `docs/brand_archive/`.
- `render.yaml`: builds the Next.js site, follows `main`; automatic deployment is off.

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
