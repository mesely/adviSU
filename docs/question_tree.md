# Question tree

Four main questions and their follow-ups, answered by code. Page: `/dev/questions` (developer accounts:
`admin` and `admin1`..`admin16`).

| Main question | Branches, each with one more follow-up |
|---|---|
| Mezuniyete ne kadar kaldı? | open categories → area electives · required courses → which now · terms left → at 15 SU |
| Mezun olana kadar hangi dersleri almalıyım? | term by term → at 15 SU · what first → what if later · by interest → prerequisites |
| Bu dönem hangi dersleri alayım? | why these → a swap · overlaps → CRNs only · total credits → a lighter load |
| Bu dönem GPA'mı ne kadar yükseltebilirim? | all A → all B · a target → how many terms · which to repeat → the result |

## Suggestions in the chat

The chat starts with the four main questions. Under the last answer it shows buttons: up to three open follow-ups,
the one of the current question first, and one other main question. A finished topic leads to the other main
questions. Asked questions are not repeated, except a main question whose follow-ups are still open. Clicking
alone reaches all 28 (tested in four orders). Other questions get no buttons. Every question counts
toward the daily allowance of 20, so one student account cannot click through the whole tree in a day; the
administrator account has no limit.

A click sends the question's own wording. That wording always means its node, whatever the patterns say.

## Where things are

| What | File |
|---|---|
| The tree: questions, word patterns, data sources, ideal answers | `data/question_tree/tree.json` |
| Chooses the suggested questions | `frontend/src/lib/question-tree.ts` |
| Finds the node of a question | `server/modules/question_tree.py` |
| Computes the answer of a node | `server/modules/advising_answers.py` (`HANDLERS`: node → function) |
| Term-by-term plan until graduation | `server/modules/graduation_roadmap.py` |
| Lets a model rephrase the first sentence (off) | `server/modules/lead_writer.py` |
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
4. The computed sentence is shown as it is. `LEAD_WRITER_CHOICES` can let a model rephrase the opening
   sentence; code then compares the two and keeps the computed one when figures, course codes, conditions or
   the closing verbs differ. It is empty by default, for the reasons below. Tables never pass through a model.

The first term of the plan until graduation starts with the courses that "Bu dönem hangi dersleri alayım?"
gives, so the two answers agree, and its courses do not overlap.

Developer accounts see "Bu cevap nasıl oluştu?" under every answer: the functions that ran with file and line,
the sources, and what the model did. The server does not send this to students.

## Measured (22 December 2026)

Command: `cd server && python -m evaluation.question_tree_eval`

| Measure | Result |
|---|---|
| Exact answers: 16 kinds of question, 66 synthetic students in 11 programs | 1,056 / 1,056 (95% CI 0.996 to 1.000) |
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
| Llama 3.1 8B picks the node when no pattern matches | 33 / 53 right; 7 unrelated questions were taken for a tree question |
| Llama 3.1 8B (local, 3-bit) rephrases the opening sentence | 5 of 26 passed the check, and those read badly |
| GPT-OSS-120B rephrases the opening sentence | about two thirds passed, but on the live site some changed the meaning: "ders buldum" became "ders bulursan", "alabilirsin" became "al". It also added 1 to 12 seconds, because the free Groq limit is shared |

The check now also compares conditions and closing verbs, so those rewrites are refused. What passes is almost
the computed sentence again, so the step is switched off. The ideal answers are the better way to improve the
wording: they go into the code as they are. Qwen 3.5 35B and hosted Llama are not measured yet: the OpenRouter
account has no credit (HTTP 402).

## Limits

- The plan assumes that every planned course is passed and that courses open as in the latest fall and spring
  schedules. Electives are suggestions.
- "This term" means the newest published schedule in `data/schedule/`, currently Fall 2026-2027.
- About a quarter of the catalog's prerequisite clauses are not verified; those courses say "check in SUIS".
