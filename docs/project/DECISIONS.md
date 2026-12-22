# Decision log

Design decisions are taken by the developers (Selman, Korhan), not by Claude. Claude may collect
options and evidence for a `decision` task; the owner writes the outcome here. Newest first inside
each section. Format: id, date, decided by, decision, why, consequences.

## Taken

| ID | Date | By | Decision | Why |
|---|---|---|---|---|
| P-07 | 2026-12-22 | Selman | Simple branches: everybody, Claude included, works directly on `dev`; no pull requests. `dev` is deployed to `advisu-sabanci-dev.onrender.com` on Render's free plan. Replaces the pull-request part of P-04 and P-05 | Two developers do not need the extra steps; the current state is always visible at one address |
| P-06 | 2026-12-22 | Selman | The web app moves to **Next.js** now, before the Bilge work; the mobile app stays in **Flutter**. Developers work in Docker, and tasks live on the `/scrum` board. Closes D-501 | A sound base before new work starts; one place where people and agents see who does what |
| P-05 | 2026-12-21 | Selman | Work as a duet: Claude takes `iteration` tasks, the developers research and take design decisions; one task = one PR into `dev` | Keeps decisions human and work reviewable |
| P-04 | 2026-12-21 | Selman | Branches: `main`, `llama`, `dev`, `selman`, `korhan`, `claude`; versions v1.0.0 (Llama) → v1.0.x (planning, sprints) → v1.1.0 (Bilge MVP) | See [BRANCHING.md](BRANCHING.md) |
| P-03 | 2026-12-21 | Selman | One-week sprints, Friday to Friday, starting Fri 25 Dec 2026; MVP target 15 Jan 2027, two weeks of slip allowed, released before February | See [SPRINTS.md](SPRINTS.md) |
| P-02 | 2026-12-21 | Selman | MVP architecture **C (Bilge-RAFT)**; **A (Bilge-SFT)** is the recorded fast fallback, chosen at gate G-1 | C targets the measured weakness (faithfulness); A shares the whole stack, so switching costs nothing |
| P-01 | 2026-12-21 | Selman | GitHub `main` at `dc39e04` is the source of truth. An earlier Bilge attempt that lived only on the Mac is dropped; the integration restarts from this plan | The attempt was never pushed and is not needed |

## Constraints that every decision must respect

- Derived model name: **`adviSU-Bilge-9B-TR`** (our name first; no bare `Bilge-…-Instruct`).
- "Built with Bilge — https://bilge.gov.tr/license" must be visible in the product's about page and
  docs once Bilge is used by the product.
- No Llama-licensed teacher for training data (Llama would force a "Llama…" model name).
- `CLAUDE.md` invariants: frozen prompt hash for hosted providers, test splits read once, no secrets
  or student data in artifacts, AWS deployment deferred.

## Open (owner, due sprint)

| ID | Owner | Due | Question | Starting point |
|---|---|---|---|---|
| D-01 | Selman | S1 | Teacher model for synthetic answers | Options and evidence: [decision_brief_D01_D03.md](decision_brief_D01_D03.md). `openai/gpt-oss-120b` (Apache-2.0) through the existing Groq adapter; check Groq's terms on using outputs for training; alternative: a Qwen3 model (Apache-2.0) run on Colab |
| D-02 | Korhan | S1 | General Turkish instruct mix (10–20k rows) | Check each candidate dataset's license and the share of machine-translated rows before using it |
| D-03 | Selman | S1 | Exact ChatML template + system prompt | Options: [decision_brief_D01_D03.md](decision_brief_D01_D03.md). Bilge tokenizer: `<|im_start|>` / `<|im_end|>` / `<|pad|>`, no `chat_template`; the local generator's compact prompt `local_compact_v1` is the starting system prompt |
| D-04 | Korhan | S1 | Question families and contamination rule | Existing benchmarks use paraphrase-family splits; training families must not overlap any frozen test family |
| D-05 | Korhan | S1 | v1.1 preregistration | Section 6 of [ROADMAP_v1.1.md](ROADMAP_v1.1.md) |
| G-1 | Selman + Korhan | 1 Jan | C or A for the MVP | Rule: < 1,500 clean RAFT rows → A |
| D-06 | Selman + Korhan | S2 | Winning training config (dev only) | 3 runs from C-201 |
| D-07 | Selman + Korhan | S2 | Memory fallback on the 8 GB Mac | Only if K-206 shows it does not fit |
| D-08 | Selman + Korhan | S3 | Bilge as default local model or opt-in | Default only if acceptable ≥ 0.80 and faithful ≥ 0.80 |
| D-404 | Korhan | S4–S5 | Keep the sync `pymongo` client next to `motor`? | `modules/source_of_truth.py` vs `modules/mongodb.py` |
| D-603 | Selman + Korhan | — | Where does the shared board database live? | Today each developer has a local one, synced through `data/project/board.json` |
| D-604 | Selman + Korhan | — | How do developers sign in to the board? | Today with the shared admin account; sign-up does not verify e-mail ownership (`docs/auth_flow.md`) |
