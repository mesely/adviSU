# Question tree

Four main questions and their follow-ups, answered by code. Page: `/dev/questions` (developer accounts:
`admin` and `admin1`..`admin16`).

| Main question | Branches, each with one more follow-up |
|---|---|
| Mezuniyete ne kadar kaldı? | open categories → area electives · required courses → which now · terms left → at 15 SU |
| Mezun olana kadar hangi dersleri almalıyım? | term by term → at 15 SU · what first → what if later · by interest → prerequisites |
| Bu dönem hangi dersleri alayım? | why these → a swap · overlaps → CRNs only · total credits → a lighter load |
| Bu dönem GPA'mı ne kadar yükseltebilirim? | all A → all B · a target → how many terms · which to repeat → the result |

## Where things are

| What | File |
|---|---|
| The tree: questions, word patterns, data sources, ideal answers | `data/question_tree/tree.json` |
| Finds the node of a question | `server/modules/question_tree.py` |
| Computes the answer of a node | `server/modules/advising_answers.py` (`HANDLERS`: node → function) |
| Term-by-term plan until graduation | `server/modules/graduation_roadmap.py` |
| Lets a model rephrase the first sentence | `server/modules/lead_writer.py` |
| Records which code, data and model made an answer | `server/modules/answer_trace.py` |
| Serves the tree to the page | `server/routes/question_tree.py` |

The tree is a flat list; each node names its `parent`. The page and the matcher build the tree from it, so a
new follow-up is one entry. `ideal_answer` is empty until the team writes it.

## How a question is answered

1. The follow-up is rewritten with its subject, as for every question.
2. Word patterns pick a node. A follow-up that points back ("bunlar", "o ders") matches only while the
   conversation is on its main question. No match: the older branches answer, as before.
3. The node's function computes the answer from the student's record and the official data. Missing profile or
   courses: the student is asked for them. A plan that the degree audit does not confirm is not shown.
4. GPT-OSS-120B may rephrase the opening sentence. Code compares it with the computed one: same figures and
   course codes in the same order, same direction, nothing added, addressed to the student. If anything
   differs, the computed sentence is shown. Tables and lists never pass through the model.

Developer accounts see "Bu cevap nasıl oluştu?" under every answer: the functions that ran with file and line,
the sources, and what the model did. The server does not send this to students.

## Measured (22 December 2026)

Command: `cd server && python -m evaluation.question_tree_eval`

| Measure | Result |
|---|---|
| Exact answers: 16 kinds of question, 33 synthetic students in 11 programs | 528 / 528 (95% CI 0.993 to 1.000) |
| Recognition, first try on wordings not seen before (third set) | 63 / 84 (0.75, CI 0.65 to 0.83) |
| Unrelated questions taken for a tree question, same set | 0 / 20 |
| Recognition after the misses were added to the patterns, all three sets | 364 / 364 |

- **Exact answers.** `question_tree_eval.py` calculates again from the raw files with exact fractions and shares
  no code with the engines. For a plan it checks every prerequisite, the season, the credit limit, all required
  courses and the category minimums. The first run found two errors, both fixed: GPAs that end in exactly half a
  hundredth were rounded down (2.695 gave 2.69), and a choice such as "MATH 212 or MATH 201 + MATH 202" still
  listed a completed course.
- **Not covered by that check:** the this-term questions and "what first" were read by hand in one run of all
  28 questions; their timetable rules have their own tests.
- **Recognition.** The three wording sets have all been read, so 364 / 364 is not an estimate for new wordings;
  0.75 is the honest one. A missed wording gets the older answer, not a wrong tree answer.

### Rejected

| Tried | Result |
|---|---|
| Letting Llama 3.1 8B pick the node when no pattern matches | 33 / 53 right; 7 unrelated questions were taken for a tree question |
| Letting Llama 3.1 8B (local, 3-bit) rephrase the opening sentence | 5 of 26 passed the check, and those read badly |

GPT-OSS-120B passed 10 of 15 with the final prompt and check, usually in about one second; the rejected ones were
small wording changes ("uzuyor" became "uzarsın"), and the computed sentence was shown instead. `LEAD_WRITER_CHOICES` lists the models
that may rephrase; Llama is not in it, so a Llama answer to a tree question is computed text only. Qwen 3.5 35B
and hosted Llama are not measured yet: the OpenRouter account has no credit (HTTP 402).

## Limits

- The plan assumes that every planned course is passed and that courses open as in the latest fall and spring
  schedules. Electives are suggestions.
- "This term" means the newest published schedule in `data/schedule/`, currently Fall 2026-2027.
- About a quarter of the catalog's prerequisite clauses are not verified; those courses say "check in SUIS".
