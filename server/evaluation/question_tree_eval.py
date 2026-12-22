"""What: measures the question tree: recognition, exact figures, and the model's opening sentence.
Used by: docs/question_tree.md (run `cd server && python -m evaluation.question_tree_eval`).
Notes: the figures are checked against a second calculation in this file. It reads the raw data files and
uses exact fractions; it shares no code with the engines, so an engine error cannot confirm itself.
Students are synthetic. `--lead llama` calls a real model and costs money (about 0.0001 USD per answer).
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

SERVER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVER))

from evaluation.rag_eval import wilson  # noqa: E402
from modules import advising_answers, graduation_roadmap, lead_writer, question_tree  # noqa: E402

DATA = SERVER.parent / "data"
SETS = DATA / "benchmark" / "question_tree"
POINTS = {g: Fraction(p) for g, p in {
    "A": "4", "A-": "3.7", "B+": "3.3", "B": "3", "B-": "2.7", "C+": "2.3", "C": "2", "C-": "1.7", "D+": "1.3", "D": "1", "F": "0",
}.items()}


def rows_of(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]


# ---- the second calculation: raw files and fractions only --------------------------------------


@lru_cache(maxsize=None)
def curriculum(program: str, term: str) -> dict:
    pools, minimum, su, total = {}, {}, {}, 0
    choices: list[set[str]] = []
    for row in rows_of(DATA / "degree_requirements" / program / f"{term}.jsonl"):
        kind, category = row["document_type"], row.get("requirement_category")
        if kind == "degree_requirement_profile":
            total = row["total_min_su_credits"]
        elif kind == "degree_requirement_category_pool":
            pools[category], minimum[category] = set(row["course_ids"]), row.get("min_su_credits") or 0
        elif kind == "degree_requirement_pool_course":
            su[row["course_id"]] = max(su.get(row["course_id"], 0), row.get("su_credits") or 0)
        elif kind == "degree_requirement_rule" and category == "required_courses":
            named = set(re.findall(r"\b[A-Z]{2,5} \d{3}[A-Z]?\b", json.dumps(row, ensure_ascii=False)))
            if named:
                choices.append(named)
    return {"pools": pools, "min": minimum, "su": su, "total": total, "choices": choices}


@lru_cache(maxsize=None)
def catalog_su() -> dict[str, float]:
    return {r["course_id"]: r.get("su_credits") or 0 for r in rows_of(DATA / "course_catalog" / "current.jsonl") if r.get("course_id")}


@lru_cache(maxsize=None)
def prerequisites() -> dict[str, dict]:
    return {r["course_id"]: r for r in rows_of(DATA / "prerequisites" / "202601.jsonl")}


@lru_cache(maxsize=None)
def offered(term: str) -> frozenset[str]:
    return frozenset(r["course_id"] for r in rows_of(DATA / "schedule" / f"{term}.jsonl"))


def su_of(code: str, rules: dict) -> float:
    return rules["su"].get(code, catalog_su().get(code, 0))


def allowed(tree: dict | None, passed: set[str]) -> bool:
    if not tree:
        return True
    if "course" in tree:
        return tree["course"] in passed
    return (all if tree["op"] == "and" else any)(allowed(part, passed) for part in tree["args"])


def can_take(code: str, passed: set[str], credit: float) -> bool | None:
    """True or False from the official clause; None when the catalog clause is not verified."""
    row = prerequisites().get(code)
    if row is None or row["status"] != "verified":
        return None
    return allowed(row.get("prerequisite_tree"), passed) and credit >= (row.get("min_completed_su_credits") or 0)


def gpa(courses: list[dict], extra: list[tuple[str, int]] = ()) -> Fraction:
    marks = [(POINTS[c["grade"]], c["su_credits"]) for c in courses] + [(POINTS[g], su) for g, su in extra]
    return sum((p * su for p, su in marks), Fraction(0)) / sum(su for _, su in marks)


def shown(value: Fraction) -> str:
    return f"{round(float(value) + 1e-12, 2):.2f}"


# ---- synthetic students ----------------------------------------------------------------------------


def students(per_program: int, seed: int = 7) -> list[advising_answers.Student]:
    """Records cut from a valid plan after some terms, with random electives and grades."""
    rng, made = random.Random(seed), []
    for folder in sorted(p for p in (DATA / "degree_requirements").iterdir() if p.is_dir()):
        terms = sorted(p.stem for p in folder.glob("*.jsonl"))
        for _ in range(per_program):
            term = rng.choice(terms)
            rules = curriculum(folder.name, term)
            electives = sorted(set().union(*rules["pools"].values()))
            plan = graduation_roadmap.build(folder.name, term, [], interest_codes=rng.sample(electives, min(25, len(electives))))
            if plan is None:
                raise SystemExit(f"no requirements for {folder.name} {term}")
            count = rng.randint(1, max(1, len(plan.terms) - 1))
            codes = [code for t in plan.terms[:count] for code, _ in t.courses]
            graded = [
                {"code": c, "grade": rng.choice(list(POINTS)[:10]), "su_credits": int(su_of(c, rules))}
                for c in codes if su_of(c, rules) > 0
            ]
            credit = sum(c["su_credits"] for c in graded)
            made.append(advising_answers.Student(
                folder.name, term, codes,
                {"gpa": float(shown(gpa(graded))), "courses": graded, "gpa_eligible_su_credits": credit}, academic_year=None,
            ))
    return made


# ---- checks: each returns a list of problems -------------------------------------------------------


def table(text: str) -> list[list[str]]:
    lines = [line for line in text.splitlines() if line.startswith("|") and "---" not in line]
    return [[cell.strip().strip("*") for cell in line.strip("|").split("|")] for line in lines[1:]]


def bold(text: str) -> list[str]:
    return re.findall(r"\*\*(.+?)\*\*", text)


def missing_required(s) -> tuple[set[str], list[set[str]]]:
    """(courses that must be listed, choice groups that are still open)."""
    rules, passed = curriculum(s.program, s.term), set(s.completed)
    grouped = set().union(*rules["choices"]) if rules["choices"] else set()
    must = {c for c in rules["pools"].get("required_courses", set()) if c not in grouped and c not in passed}
    return must, [g for g in rules["choices"] if not g & passed]


def check_plan(s, answer, limit: int) -> list[str]:
    """The printed term table is a real way to graduate."""
    problems, passed, rules = [], set(s.completed), curriculum(s.program, s.term)
    credit = sum(su_of(c, rules) for c in passed)
    plan = [(row[0], row[1].split(", "), float(row[2])) for row in table(answer.details)]
    for label, codes, su in plan:
        real = sum(su_of(c, rules) for c in codes)
        if real != su or real > limit:
            problems.append(f"{label}: {real} SU, shown {su}, limit {limit}")
        season = "202601" if "Güz" in label else "202502"
        other = "202502" if season == "202601" else "202601"
        for code in codes:
            if code in passed:
                problems.append(f"{code} is planned twice or already completed")
            if can_take(code, passed, credit) is False:
                problems.append(f"{code} in {label} before its prerequisite")
            if code not in offered(season) and code in offered(other):
                problems.append(f"{code} is not taught in {label}")
        passed |= set(codes)
        credit += real
    if credit < rules["total"]:
        problems.append(f"ends with {credit} of {rules['total']} SU")
    must, _ = missing_required(s)
    if must - passed:
        problems.append(f"required courses left out: {sorted(must - passed)}")
    # Surplus moves down the chain core -> area -> free, so every tail of the chain must be covered.
    chain = [c for c in ("core_electives", "area_electives", "free_electives") if c in rules["pools"]]
    spare = passed - rules["pools"].get("required_courses", set()) | {c for c in passed if any(c in g for g in rules["choices"])}
    for end in range(1, len(chain) + 1):
        pool = set().union(*(rules["pools"][c] for c in chain[:end]))
        have, need = sum(su_of(c, rules) for c in spare & pool), sum(rules["min"][c] for c in chain[:end])
        if have < need:
            problems.append(f"{'+'.join(chain[:end])}: {have} of {need} SU")
    return problems


def check_node(node: str, s, answer, question: str, context: dict) -> list[str]:
    text, rules, marks = answer.body, curriculum(s.program, s.term), s.gpa["courses"]
    passed = set(s.completed)
    credit = sum(su_of(c, rules) for c in passed)
    now, load = s.gpa["gpa"], 15
    wrong: list[str] = []

    def expect(name: str, value: object) -> None:
        if str(value) not in text:
            wrong.append(f"{name}: {value} is not in the answer")

    if node == "graduation.categories":
        listed = {row[0]: row for row in table(answer.details)}
        for row in listed.values():
            if row[1] != "—" and f"{float(row[1]) - float(row[2]):g}" != row[3].split()[0]:
                wrong.append(f"{row}: does not add up")
        if len(listed) != answer.facts.get("open", 0):
            wrong.append("the count differs from the table")
        if answer.facts and answer.facts["left"] < rules["total"] - credit:
            wrong.append(f"left {answer.facts['left']} but at least {rules['total'] - credit}")
    elif node == "graduation.required":
        must, groups = missing_required(s)
        cells = [row[0] for row in table(answer.details)]
        listed = {c for cell in cells for c in re.findall(r"[A-Z]{2,5} \d{3}[A-Z]?", cell)}
        if must - listed:
            wrong.append(f"missing {sorted(must - listed)}")
        if listed & passed:
            wrong.append(f"already completed {sorted(listed & passed)}")
        extra = listed - must - set().union(set(), *groups) - rules["pools"].get("university_courses_mandatory", set()) - rules["pools"].get("university_courses", set())
        if extra - set(rules["pools"].get("required_courses", set())):
            wrong.append(f"not required {sorted(extra)}")
        if len(cells) != answer.facts.get("count", 0):
            wrong.append("the count differs from the table")
    elif node == "graduation.required.now":
        ready = re.search(r"\*\*Şimdi alabileceklerin\*\*(.*?)(?:\*\*Bekleyenler\*\*|$)", text, re.S)
        waiting = re.search(r"\*\*Bekleyenler\*\*(.*)$", text, re.S)
        for row in table(ready[1]) if ready else []:
            if row[0][-1].isdigit() and (can_take(row[0], passed, credit) is False or row[0] not in offered("202601")):
                wrong.append(f"{row[0]} cannot be taken now")
        for row in table(waiting[1]) if waiting else []:
            if can_take(row[0], passed, credit) and row[0] in offered("202601"):
                wrong.append(f"{row[0]} can be taken but waits")
    elif node in {"graduation.terms", "roadmap.terms", "graduation.terms.load", "roadmap.terms.load"}:
        limit = 15 if node.endswith("load") else 18
        wrong += check_plan(s, answer, limit)
        if len(table(answer.details)) != answer.facts["terms"]:
            wrong.append("the term count differs from the table")
    elif node == "roadmap":
        codes = re.findall(r"^- \*\*(.+?)\*\*", answer.details, re.M)
        su = sum(su_of(c, rules) for c in codes)
        if len(codes) != answer.facts["courses"] or su != answer.facts["su"] or credit + su < rules["total"]:
            wrong.append(f"{len(codes)} courses, {su} SU against {answer.facts}")
    elif node == "roadmap.interest.prerequisites":
        for code, _, state in table(answer.details):
            truth = can_take(code, passed, credit)
            if (truth is None) != (state == "—") or truth is not None and truth != (state == "karşılıyorsun"):
                wrong.append(f"{code}: {state}")
    elif node == "gpa":
        expect("now", f"**{now:.2f}**")
        for grade, new, change in table(answer.details):
            truth = shown(gpa(marks, [(grade, load)]))
            if new != truth or change != f"{float(truth) - now:+.2f}":
                wrong.append(f"{grade}: {new} instead of {truth}")
        expect("best", f"**{shown(gpa(marks, [('A', load)]))}**")
    elif node in {"gpa.all_a", "gpa.all_a.all_b"}:
        expect("new", f"**{shown(gpa(marks, [('A' if node == 'gpa.all_a' else 'B', load)]))}**")
    elif node == "gpa.target":
        target = answer.facts["target"]
        best = float(shown(gpa(marks, [("A", load)])))
        if answer.facts["reachable"] != (best >= target):
            wrong.append(f"reachable {answer.facts['reachable']}, best {best}, target {target}")
        elif best >= target:
            total = sum(POINTS[c["grade"]] * c["su_credits"] for c in marks)
            size = sum(c["su_credits"] for c in marks) + load
            need = answer.facts["need"]
            enough = float(shown((total + Fraction(str(need)) * load) / size)) >= target
            if not enough:
                wrong.append(f"average {need} is not enough for {target}")
            if need > 0.02 and float((total + (Fraction(str(need)) - Fraction("0.02")) * load) / size) >= target:
                wrong.append(f"average {need} is higher than needed")
    elif node == "gpa.target.terms":
        target, terms = answer.facts["target"], answer.facts["terms"]
        truth = next((n for n in range(0, 40) if (float(shown(gpa(marks, [("A", load * n)] if n else []))) >= target)), None)
        possible = truth is not None and not (terms is None)
        if possible and truth != terms:
            wrong.append(f"{terms} terms instead of {truth}")
    elif node in {"gpa.repeat", "gpa.repeat.result"} and "course" in answer.facts:
        grade = "A" if node == "gpa.repeat" else "B+"
        changed = {c["code"]: shown(gpa([{**d, "grade": grade} if d is c else d for d in marks])) for c in marks}
        expect("new", f"**{changed[answer.facts['course']]}**")
        if node == "gpa.repeat" and float(changed[answer.facts["course"]]) < max(map(float, changed.values())):
            wrong.append("another course raises the GPA more")
    return wrong


CHECKED = (
    "graduation.categories", "graduation.required", "graduation.required.now", "graduation.terms", "graduation.terms.load",
    "roadmap", "roadmap.terms", "roadmap.terms.load", "roadmap.interest.prerequisites",
    "gpa", "gpa.all_a", "gpa.all_a.all_b", "gpa.target", "gpa.target.terms", "gpa.repeat", "gpa.repeat.result",
)


def figures_run(per_program: int, seed: int) -> dict:
    result: dict[str, Counter] = defaultdict(Counter)
    problems = []
    for s in students(per_program, seed):
        context: dict = {}
        for node in CHECKED:
            item = question_tree.item(node)
            question = item["question"]["tr"]
            if node == "gpa.repeat.result":
                question = "O dersten B+ alırsam ne olur?"
            before = dict(context)
            try:
                answer = advising_answers.answer(node, s, question, before, "tr")
            except LookupError as reason:
                result[node]["abstained"] += 1
                problems.append(f"{s.program} {s.term} {len(s.completed)} courses, {node}: abstained ({reason})")
                continue
            english = advising_answers.answer(node, s, question, before, "en")
            wrong = check_node(node, s, answer, question, before)
            if answer.facts != english.facts:
                wrong.append("Turkish and English differ")
            context.update(answer.context)
            result[node]["wrong" if wrong else "right"] += 1
            problems += [f"{s.program} {s.term} {len(s.completed)} courses, {node}: {w}" for w in wrong]
    right, total = sum(c["right"] for c in result.values()), sum(sum(c.values()) for c in result.values())
    return {"nodes": {k: dict(v) for k, v in result.items()}, "right": right, "answers": total, "ci95": wilson(right, total), "problems": problems}


def recognition_run(name: str) -> dict:
    """The expected node for every wording; unrelated questions must match nothing."""
    right, wrong, total = 0, [], 0
    false_matches = unrelated = 0
    for row in rows_of(SETS / f"{name}.jsonl"):
        expected = row["node"]
        root = expected.split(".")[0] if expected else None
        topic = next(iter(question_tree.TOPICS[root])) if expected and expected != root else None
        found = question_tree.match(row["question"], {"active_topic": topic} if topic else {})
        got = found.id if found else None
        if expected is None:
            unrelated += 1
            false_matches += got is not None
        else:
            total += 1
            right += got == expected
        if got != expected:
            wrong.append(f"{expected} -> {got}: {row['question']}")
    return {"right": right, "n": total, "ci95": wilson(right, total), "unrelated": unrelated, "false_matches": false_matches, "misses": wrong}


def lead_run(choice: str, limit: int, seed: int) -> dict:
    """Share of rewrites that keep every figure and word of direction, on the chosen model."""
    from modules import model_choice
    from modules.llm import _build_llm

    model_choice.set_current(model_choice.resolve(choice))
    llm = _build_llm()
    counts, samples = Counter(), []
    pool = students(1, seed)
    rng = random.Random(seed)
    for index in range(limit):
        node = CHECKED[index % len(CHECKED)]
        s = rng.choice(pool)
        question = "O dersten B+ alırsam ne olur?" if node == "gpa.repeat.result" else question_tree.item(node)["question"]["tr"]
        try:
            answer = advising_answers.answer(node, s, question, {}, "tr")
        except LookupError:
            continue
        raw: list[str] = []

        def invoke(prompt: str):
            message = llm.invoke(prompt)
            raw.append(str(message.content))
            return message

        started = time.perf_counter()
        lead = lead_writer.write(answer.lead, "tr", invoke)
        counts[lead.status] += 1
        samples.append({
            "node": node, "status": lead.status, "seconds": round(time.perf_counter() - started, 2),
            "computed": answer.lead, "model": raw[0] if raw else None,
        })
    return {"statuses": dict(counts), "samples": samples}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--per-program", type=int, default=3)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--lead", choices=("local", "llama", "qwen", "groq"))
    parser.add_argument("--lead-n", type=int, default=16)
    args = parser.parse_args()
    report = {}
    if args.per_program:
        report["figures"] = figures_run(args.per_program, args.seed)
        report["recognition"] = {path.stem: recognition_run(path.stem) for path in sorted(SETS.glob("*.jsonl"))}
    if args.lead:
        report["lead"] = {args.lead: lead_run(args.lead, args.lead_n, args.seed)}
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
