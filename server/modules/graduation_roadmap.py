"""What: places the courses a student still needs into future terms, term by term.
Used by: advising_answers.py.
Notes: every choice is made in code. The degree audit decides what is still needed after each course,
prerequisites come from the official catalog, and the finished plan is audited again: ``closes`` is True
only when that audit reports a complete degree. Passing every planned course is an assumption.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from modules import catalog_prerequisites, course_planner, degree_audit, schedule_planner
from modules.config import DEGREE_DATA_DIR

DEFAULT_MAX_SU = 18
MAX_TERMS = 16
#: Courses of one subject in one term, while anything else is still available.
SUBJECT_CAP = 3
#: The graduation project is a last-year course; the catalog names no credit figure, so this is ours.
SENIOR_SU = 80

norm = course_planner.normalize_code
display = course_planner.display_code


@dataclass
class RoadmapTerm:
    label_tr: str
    label_en: str
    courses: list[tuple[str, str]] = field(default_factory=list)  # (display code, audit category)

    @property
    def su(self) -> int:
        return sum(course_planner._su(code, 0) for code, _ in self.courses)


@dataclass
class Roadmap:
    terms: list[RoadmapTerm]
    closes: bool
    max_su: int
    #: Required courses whose prerequisites are not verified in the catalog: check them in SUIS.
    unverified: list[str]
    audit_after: dict

    @property
    def codes(self) -> list[str]:
        return [code for term in self.terms for code, _ in term.courses]

    @property
    def su(self) -> int:
        return sum(term.su for term in self.terms)


@lru_cache(maxsize=2)
def _offerings(data_dir: str) -> tuple[dict[str, frozenset[str]], str | None]:
    """Season ("01" fall, "02" spring) -> codes in that season's newest schedule, and the newest term."""
    folder = Path(data_dir) / "schedule"
    newest: dict[str, str] = {}
    for path in sorted(folder.glob("[0-9]*.jsonl")):
        newest[path.stem[-2:]] = path.stem
    offered = {
        season: frozenset(
            norm(json.loads(line).get("course_id", ""))
            for line in (folder / f"{term}.jsonl").open(encoding="utf-8") if line.strip()
        )
        for season, term in newest.items()
    }
    return offered, max(newest.values()) if newest else None


def term_label(code: str) -> tuple[str, str]:
    year, season = int(code[:4]), code[-2:]
    tr, en = {"01": ("Güz", "Fall"), "02": ("Bahar", "Spring")}[season]
    return f"{year}-{year + 1} {tr}", f"{en} {year}-{year + 1}"


def next_term(code: str) -> str:
    return f"{code[:4]}02" if code.endswith("01") else f"{int(code[:4]) + 1}01"


@lru_cache(maxsize=4096)
def _prerequisite_courses(code: str) -> frozenset[str]:
    record = catalog_prerequisites.verified_record(code)
    if record is not None:
        return frozenset(norm(c) for c in catalog_prerequisites.tree_courses(record.get("prerequisite_tree")))
    paths = course_planner.ALTERNATIVE_PREREQUISITE_PATHS.get(norm(code), [])
    return frozenset(course_planner.PREREQS.get(norm(code), [])) | {c for path in paths for c in path}


def unlocks(code: str, candidates: list[str], completed: list[str]) -> list[str]:
    """Which candidates cannot be taken, now or later in a chain, before ``code`` is passed."""
    have = {norm(c) for c in completed}
    target = norm(code)
    pool = [norm(c) for c in candidates if norm(c) != target and norm(c) not in have]
    # Take everything that can be taken without the course; what stays closed depends on it.
    reachable = set(have)
    progress = True
    while progress:
        progress = False
        for item in pool:
            if item not in reachable and course_planner._prereqs_met(item, reachable):
                reachable.add(item)
                progress = True
    with_target = reachable | {target}
    opened: list[str] = []
    progress = True
    while progress:
        progress = False
        for item in pool:
            if item not in with_target and course_planner._prereqs_met(item, with_target):
                with_target.add(item)
                opened.append(item)
                progress = True
    return [display(c) for c in pool if c in opened]


def _faculty_needs(audit: dict, pools: dict) -> list[str]:
    faculty = audit.get("faculty_courses") or {}
    if faculty.get("status") != "incomplete":
        return []
    codes: list[str] = []
    for item in faculty.get("constraints") or []:
        if item.get("met") is not False:
            continue
        name = item["constraint"]
        named = next((f for f in degree_audit.FACULTY_POOLS if f"min_{f.lower()}_courses" == name), None)
        keys = [degree_audit.FACULTY_POOLS[named]] if named else list(degree_audit.FACULTY_POOLS.values())
        for key in keys:
            codes += [c for c in pools.get(key, []) if name != "min_math_courses" or c.startswith("MATH ")]
    return list(dict.fromkeys(codes))


def _rule_known(code: str, program: str) -> bool:
    """The hand-written "ENS 491 needs CS 300" describes Computer Science only."""
    if norm(code) == "ENS491" and program != "CS" and catalog_prerequisites.verified_record(code) is None:
        return False
    return course_planner._prerequisite_data_known(code)


def _ready(code: str, taken: set[str], program: str) -> bool:
    return not _rule_known(code, program) or course_planner._prereqs_met(code, taken)


def _open_needs(audit: dict, model: dict, taken: set[str], program: str) -> list[tuple[str, list[str]]]:
    """(category, candidate codes) for everything the audit still reports, most binding first."""
    pools = model["pools"]
    needs: list[tuple[str, list[str]]] = []
    required = list(audit.get("missing_required_course_codes") or [])
    for group in audit.get("missing_required_groups") or []:
        if not group.get("still_needed"):
            required += [c for option in group["options"] for c in option]
    if required:
        needs.append(("required_courses", required))
        # A required course may wait for one that no category asks for (EE 308 needs CS 303).
        named = {norm(c) for c in required}
        missing = [
            display(p) for c in required if not _ready(c, taken, program)
            for p in sorted(_prerequisite_courses(c)) if p not in taken and p not in named
        ]
        if missing:
            needs.append(("prerequisite", list(dict.fromkeys(missing))))
    stage = course_planner.analyze(program, list(taken))
    university: list[str] = []
    for code in stage.missing_university_sem1 + stage.missing_university_sem2 + stage.missing_university_later:
        university += course_planner.HUM_MAJOR_WORKS if code == "HUM2XX" else [code]
    if university:
        needs.append(("university_courses", university))
    rows = audit.get("categories") or []
    for row in rows:
        category = row["category"]
        open_su = (row.get("remaining_su_credits") or 0) > 0 or (row.get("remaining_courses") or 0) > 0
        if not open_su:
            continue
        if category == "required_courses":
            if required:
                continue
            grouped = {c for choice in model.get("choices", []) for c in choice["courses"]}
            pool = [c for c in pools.get(category, []) if c not in grouped]
        elif category == "university_courses":
            if university:
                continue  # the named courses come first; the pool only covers what they leave open
            pool = [c for key in degree_audit._UNIVERSITY_CATS for c in pools.get(key, [])]
        else:
            pool = list(pools.get(category, []))
        needs.append((category, pool))
    faculty = _faculty_needs(audit, pools)
    if faculty:
        needs.append(("faculty_courses", faculty))
    ects = {e["category"]: e["remaining_ects"] for e in audit.get("ects_requirements") or [] if e["remaining_ects"] > 0}
    everything = list(dict.fromkeys(c for key in ("core_electives", "area_electives", "free_electives") for c in pools.get(key, [])))
    if ects:
        catalog = degree_audit._course_credit_catalog(str(DEGREE_DATA_DIR))
        needs.append(("ects", [c for c in everything if any((catalog.get(c, {}).get(f"{k}_ects") or 0) > 0 for k in ects)]))
    if (audit.get("remaining_su_credits") or 0) > 0 and not needs:
        needs.append(("free_electives", everything))
    return needs


def _is_complete(audit: dict, program: str, codes: list[str]) -> bool:
    if audit.get("status") != "complete" or (audit.get("remaining_su_credits") or 0) > 0:
        return False
    stage = course_planner.analyze(program, codes)
    return not (stage.missing_university_sem1 or stage.missing_university_sem2 or stage.missing_university_later)


def build(
    program: str,
    curriculum_term: str,
    completed: list[str],
    *,
    interest_codes: list[str] | None = None,
    max_su: int = DEFAULT_MAX_SU,
    postponed: str | None = None,
    academic_year: int | None = None,
) -> Roadmap | None:
    """The term-by-term plan. ``postponed`` keeps one course out of the first term. Shared: do not change it."""
    return _build(
        program, curriculum_term, tuple(completed), tuple(interest_codes or ()), max_su, postponed, academic_year,
        str(DEGREE_DATA_DIR),
    )


@lru_cache(maxsize=128)  # follow-ups ask for the same plan again
def _build(
    program: str, curriculum_term: str, completed: tuple[str, ...], interest_codes: tuple[str, ...],
    max_su: int, postponed: str | None, academic_year: int | None, data_dir: str,
) -> Roadmap | None:
    model = degree_audit.load_requirements(program, curriculum_term)
    if model is None:
        return None
    pools = model["pools"]
    offered, newest = _offerings(str(DEGREE_DATA_DIR))
    ever_offered = frozenset().union(*offered.values()) if offered else frozenset()
    catalog = degree_audit._course_credit_catalog(str(DEGREE_DATA_DIR))
    interest = {norm(c) for c in interest_codes}
    popular = course_planner.POPULAR_LIGHT_ELECTIVES
    advising = [c for key in ("required_courses", "core_electives") for c in pools.get(key, [])]
    stage_cap = course_planner._STAGE_LEVEL_CAP.get(
        course_planner.analyze(program, list(completed), curriculum_term, academic_year).stage, 300
    )
    chain_length: dict[str, int] = {}

    def chain(code: str) -> int:
        """How many required or core courses list this one, directly, as a prerequisite."""
        if code not in chain_length:
            chain_length[code] = sum(norm(code) in _prerequisite_courses(c) for c in advising)
        return chain_length[code]

    # The first term starts with the courses "what should I take this term?" gives, so the two answers agree.
    # With an interest the electives differ by design, and the plan chooses them itself.
    first_choice: list[str] = []
    if not interest:
        _, timetable = schedule_planner.plan_term(program, curriculum_term, list(completed), academic_year=academic_year)
        first_choice = [norm(lecture.course_id) for lecture, _ in timetable.placed]
    published = offered.get((newest or "")[-2:], frozenset())
    done = [display(c) for c in completed]
    terms: list[RoadmapTerm] = []
    unverified: list[str] = []
    must = {"required_courses", "university_courses"}
    code_of_term = newest or "202601"
    audit = degree_audit.audit(program, curriculum_term, done)
    idle = 0
    while len(terms) < MAX_TERMS and not _is_complete(audit, program, done) and idle < 2:
        season = offered.get(code_of_term[-2:], frozenset())
        before = {norm(c) for c in done}
        before_su = sum(course_planner._su(c, 0) for c in before)
        taken = set(before)
        cap = min(400, stage_cap + 100 * (len(terms) // 2 + (1 if terms else 0)))
        term = RoadmapTerm(*term_label(code_of_term))
        subjects: dict[str, int] = {}

        def allowed(code: str, category: str, subject_cap: int | None) -> bool:
            n = norm(code)
            if n in taken or (n == "PHYS113" and category not in must) or (category not in must and course_planner.resolve(n) is None):
                return False
            if postponed and not terms and n == norm(postponed):
                return False
            if course_planner.course_level(n) > cap or term.su + course_planner._su(n, 0) > max_su:
                return False
            if category not in must and course_planner._su(n, 0) <= 0:
                return False
            # A course only ever taught in the other season waits for it; one in neither schedule is
            # accepted for requirements (internship, graduation project) and skipped for electives.
            if season and n not in season and (n in ever_offered or category not in must):
                return False
            subject = n.rstrip("0123456789NRDLP")
            if subject_cap and subjects.get(subject, 0) >= subject_cap:
                return False
            if n == "ENS491" and before_su < SENIOR_SU:
                return False
            # An unverified rule of a required course is reported, not guessed.
            if not (_ready(n, before, program) if category in must else course_planner._prereqs_met(n, before)):
                return False
            # The first term is the published one: its hours are known, so its courses must not overlap.
            if not terms and n in published:
                together = [norm(c) for c, _ in term.courses if norm(c) in published] + [n]
                return len(schedule_planner.build_timetable(together).placed) == len(together)
            return True

        def rank(code: str) -> tuple:
            n = norm(code)
            row = catalog.get(display(n), {})
            open_ects = sum(
                min(row.get(f"{e['category']}_ects") or 0, e["remaining_ects"])
                for e in audit.get("ects_requirements") or []
            )
            return (
                n not in interest, -chain(code), -open_ects,
                popular.index(n) if n in popular else len(popular),
                course_planner.elective_distance(program, curriculum_term, n), course_planner.course_level(n), n,
            )

        while True:
            pick = None
            needs = _open_needs(audit, model, taken, program)
            while not terms and first_choice and pick is None:
                code = first_choice.pop(0)
                category = next((k for k, pool in needs if code in {norm(c) for c in pool}), None)
                if category and allowed(code, category, None):
                    pick = (display(code), category)
            for subject_cap in () if pick else (SUBJECT_CAP, None):
                for category, pool in needs:
                    ordered = pool if category == "university_courses" else sorted(pool, key=rank)
                    pick = next(((display(c), category) for c in ordered if allowed(c, category, subject_cap)), None)
                    if pick:
                        break
                if pick:
                    break
            if pick is None:
                break
            term.courses.append(pick)
            done.append(pick[0])
            taken.add(norm(pick[0]))
            if not _rule_known(pick[0], program):
                unverified.append(pick[0])
            subject = norm(pick[0]).rstrip("0123456789NRDLP")
            subjects[subject] = subjects.get(subject, 0) + 1
            audit = degree_audit.audit(program, curriculum_term, done)
            if _is_complete(audit, program, done):
                break
        idle = 0 if term.courses else idle + 1
        if term.courses:
            terms.append(term)
        code_of_term = next_term(code_of_term)
    return Roadmap(terms=terms, closes=_is_complete(audit, program, done), max_su=max_su, unverified=unverified, audit_after=audit)
