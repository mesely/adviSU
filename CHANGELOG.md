# Changelog

Versions are explained in `docs/project/BRANCHING.md`.

## Unreleased

- Fixed: signing in on the hosted site stayed on "Devam ediliyor…" while the sleeping API woke up. The sign-in
  page now wakes the API as soon as it opens, says after a few seconds that the server is waking, and sends the
  request again if the host drops or holds it, for up to two and a half minutes, before showing an error.
- Training notebook for Bilge (C-106): `training/colab/bilge_sft.ipynb` with NF4 QLoRA, assistant-only loss,
  checkpoints on Drive and resume; the chat template is checked on the real tokenizer before training. The
  template is the decision brief's proposal and stays marked as pending until D-03 is recorded.
- The test account `admin1` has no question limits; the other test accounts keep the daily quota.
- The chat suggests the next questions of the tree as buttons, so all 28 can be reached by clicking.
- Fixed: "Bu dönem hangi dersleri alayım?" asked after a graduation question got the answer about required courses.
- Question tree: four main questions and 24 follow-ups answered by code, with a page at `/dev/questions` and a
  "how was this answer made" section under answers for developer accounts (`docs/question_tree.md`).
- Term-by-term plan until graduation, checked by the degree audit before it is shown.
- Timetable search: students with few courses could make the server hang; it is now immediate, and a term's
  recommendation stays within 18 SU instead of listing every open first-year course.
- Planning runs in a worker thread and the developer trace is cached, so the hosted health check is always answered.
- Free electives near the student's own field are suggested first.
- A model may rephrase the opening sentence of a computed answer (`LEAD_WRITER_CHOICES`); measured and off by
  default, because it changed meanings.
- Fixed: failed courses counted as earned credit; GPAs ending in exactly half a hundredth were rounded down; a
  "4 courses" request could give 3; new conversations showed the wrong age outside UTC.
- Llama 3.1 8B and Qwen 3.5 35B can be offered in the model menu through OpenRouter (never in production). The
  default Groq model is `openai/gpt-oss-120b`; Groq retired the previous one.
- Interface: the left menu collapses, the schedule page uses the normal font and clearer grid lines, its panel
  button no longer looks like "back", and the completed-courses page has two equal columns.
- A transcript whose pages are pictures is read in the browser. The student compares each row with its picture and
  confirms; nothing is saved before that, and the picture itself is not stored.
- The official one- or two-page transcript of Student Resources is read as well, and upload errors say what is
  wrong (a scan, another document) in the interface language.
- Transcripts downloaded from e-Devlet (YÖK "Not Döküm Belgesi") are read, not only the SUIS record. One
  upload fills program, courses, grades and, when the document leaves no doubt, the entry term; after a
  preparatory year or a transfer the student confirms the term with one tap. Phones that send a PDF as
  `octet-stream` are accepted.
- Temporary test accounts `admin1`..`admin16` on the development site (`DEV_TEST_ACCOUNTS`): student
  rights, daily quota, refused in production.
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
- Development site on Render's free plan, `advisu-sabanci-dev.onrender.com`, updated by every push to
  `dev`. No pull requests any more (`docs/project/BRANCHING.md`).
- The API fits in 512 MB: compact BM25F postings (identical scores), shared corpus strings, and the
  embedding model of the legacy store loads only when it is used. New settings `LOCAL_LLM_ENABLED`,
  `INTENT_BERT_ENABLED` and `APP_ENV=staging`; lexical intent classifier for small instances.
- Fixed in the Docker image: minor requirements, suggested plans and syllabus facts looked for their data
  in the wrong folder and answered as if it did not exist.
- Prerequisite questions are answered from the official SUIS catalog (alternatives, credit minimum and
  corequisites included, with a link to the page) instead of the old hand-written table, and Turkish
  wordings such as "önkoşulu" are recognised.
- The Docker image prepares the search index and source links when it is built
  (`modules/index_snapshot.py`), so the first question after a wake-up no longer builds them.
- Sign-in page: campus photo, two-line headline and a typed sample question, taken from the previous
  live site. An empty week on the schedule page shows the grid instead of covering it.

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
