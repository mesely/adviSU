"""What: the computed answers of the question tree (graduation, roadmap, this term, GPA).
Used by: main.py through ``answer``.
Notes: every number and course comes from an engine (degree audit, roadmap, planner, schedule, GPA).
``lead`` is the sentence a model may rephrase; ``details`` is printed exactly as computed.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Callable

from modules import catalog_prerequisites, course_planner, degree_audit, gpa_planner, graduation_roadmap, schedule_planner
from modules.answer_trace import RULE, record
from modules.official_lookup import _curated_prerequisite_text, _localized_expression
from modules.question_tree import fold
from modules.response_formatter import _category_label
from modules.transcript_parser import GRADE_POINTS, round_gpa

TERM_SU = gpa_planner.DEFAULT_TERM_COURSE_COUNT * gpa_planner.DEFAULT_COURSE_SU
display, norm = course_planner.display_code, course_planner.normalize_code


@dataclass
class Student:
    program: str
    term: str
    completed: list[str]
    gpa: dict[str, Any]
    academic_year: int | None = None
    schedule: dict[str, Any] | None = None
    excluded: list[str] = field(default_factory=list)


@dataclass
class TreeAnswer:
    lead: str
    details: str = ""
    sources: list[str] = field(default_factory=list)
    context: dict[str, Any] = field(default_factory=dict)
    #: Figures the lead must keep when a model rephrases it.
    facts: dict[str, Any] = field(default_factory=dict)

    @property
    def body(self) -> str:
        return f"{self.lead}\n\n{self.details}".strip()


def _table(columns: list[str], rows: list[list[Any]]) -> str:
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows])


def _title(code: str) -> str:
    return course_planner.official_name(code) or "—"


def _su(code: str, student: Student | None = None) -> int:
    if student:
        model = degree_audit.load_requirements(student.program, student.term)
        if model and display(code) in model["su_of"]:
            return int(model["su_of"][display(code)])
    return course_planner._su(code, 0)


def _requirement_source(student: Student) -> str:
    return f"degree_requirements/{student.program}/{student.term}.jsonl"


def _audit(student: Student) -> dict:
    return degree_audit.audit(student.program, student.term, student.completed)


def _clause(text: str, tr: bool) -> str:
    """'MATH 201 or MATH 212' -> 'MATH 201 veya MATH 212'; credit rules become a sentence."""
    credit = re.fullmatch(r"(\d+)\+ completed SU credits \((\d+) so far\)", text)
    if credit:
        return f"en az {credit[1]} SU tamamlamak (şu an {credit[2]})" if tr else f"at least {credit[1]} SU completed ({credit[2]} now)"
    return _localized_expression(text, "tr" if tr else "en")


def _blocked_by(code: str, student: Student, tr: bool, completed: list[str] | None = None) -> str:
    """What is still missing for a course, '' when it can be taken now."""
    have = {norm(c) for c in (student.completed if completed is None else completed)}
    if not graduation_roadmap._rule_known(code, student.program):
        return "SUIS'ten kontrol et" if tr else "check in SUIS"
    return ", ".join(_clause(m, tr) for m in course_planner._missing_prereqs(code, have))


def _offered_now(code: str) -> bool:
    return norm(code) in course_planner._offered_course_codes(str(course_planner.DEGREE_DATA_DIR))


def _credits_in(question: str, default: int) -> int:
    found = re.search(r"\b(\d{1,2})\s*(?:su\b|kredi|credit)", fold(question))
    return max(3, min(24, int(found[1]))) if found else default


def _num(value: float) -> str:
    return f"{value:g}"


# ---- how much is left ------------------------------------------------------------------------


def graduation_categories(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """Every requirement category that is still open, from the degree audit."""
    audit = _audit(student)
    language = "tr" if tr else "en"
    rows = [
        [_category_label(c["category"], language), c["required_su_credits"], c["completed_su_credits"], f"**{c['remaining_su_credits']} SU**"]
        for c in audit["categories"] if (c.get("remaining_su_credits") or 0) > 0
    ]
    rows += [
        [_category_label(e["category"], language), _num(e["required_ects"]), _num(e["completed_ects"]), f"**{_num(e['remaining_ects'])} ECTS**"]
        for e in audit["ects_requirements"] if e["remaining_ects"] > 0
    ]
    faculty = audit.get("faculty_courses") or {}
    if faculty.get("status") == "incomplete":
        count = next((c for c in faculty["constraints"] if c["constraint"] == "min_courses"), None)
        if count and count["met"] is False:
            left = count["required"] - count["completed"]
            rows.append(["Fakülte dersleri" if tr else "Faculty courses", count["required"], count["completed"], f"**{left} {'ders' if tr else 'courses'}**"])
        else:
            rows.append(["Fakülte dersleri dağılımı" if tr else "Faculty course distribution", "—", "—", "**eksik**" if tr else "**open**"])
    left = audit["remaining_su_credits"]
    if not rows:
        lead = "Tüm kategorileri tamamlamışsın." if tr else "You have completed every category."
        return TreeAnswer(lead, sources=[_requirement_source(student)])
    lead = (
        f"{len(rows)} alanda eksiğin var. Toplamda mezuniyete **{left} SU** kaldı." if tr else
        f"{len(rows)} areas are still open. In total **{left} SU** remain until graduation."
    )
    if not left:
        lead = (
            f"Mezuniyet kredisini doldurmuşsun, ama **{len(rows)}** alanda koşul hâlâ eksik." if tr else
            f"You have enough credits to graduate, but **{len(rows)}** requirements are still open."
        )
    columns = ["Alan", "Gereken", "Tamamlanan", "Kalan"] if tr else ["Area", "Required", "Completed", "Remaining"]
    return TreeAnswer(lead, _table(columns, rows), [_requirement_source(student)], facts={"left": left, "open": len(rows)})


def _missing_required(student: Student) -> list[tuple[str, list[str]]]:
    """(label, codes) of each open required item; a choice rule keeps all its options."""
    audit = _audit(student)
    groups = audit["missing_required_groups"]
    grouped = {c for g in groups for option in g["options"] for c in option}
    items = [(code, [code]) for code in audit["missing_required_course_codes"] if code not in grouped]
    have = {norm(c) for c in student.completed}
    for group in groups:
        options = [[c for c in option if norm(c) not in have] for option in group["options"]]
        items.append((" / ".join(" + ".join(o) for o in options), group["still_needed"] or [c for o in options for c in o]))
    stage = course_planner.analyze(student.program, student.completed)
    for code in stage.missing_university_sem1 + stage.missing_university_sem2 + stage.missing_university_later:
        if code == "HUM2XX":
            items.append(("HUM 2XX/3XX", []))
        else:
            items.append((display(code), [display(code)]))
    return items


def required_left(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """Required program and university courses that are not completed yet."""
    items = _missing_required(student)
    if not items:
        return TreeAnswer("Zorunlu derslerinin tamamını bitirmişsin." if tr else "You have finished all your required courses.", sources=[_requirement_source(student)])
    rows = []
    for label, codes in items:
        title = _title(codes[0]) if len(codes) == 1 else ("birini seç" if tr else "choose one") if codes else ("Büyük Eserler dersi, birini seç" if tr else "Major Works course, choose one")
        rows.append([f"**{label}**", title, _su(codes[0], student) if codes else 3])
    lead = f"**{len(items)}** zorunlu dersin kaldı." if tr else f"You have **{len(items)}** required courses left."
    columns = ["Ders", "Adı", "SU"] if tr else ["Course", "Title", "SU"]
    return TreeAnswer(lead, _table(columns, rows), [_requirement_source(student)], facts={"count": len(items)})


def required_now(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """Which of the open required courses can be taken in the published term."""
    ready, waiting = [], []
    for label, codes in _missing_required(student):
        if not codes:
            ready.append([f"**{label}**", "HUM"])
            continue
        code = next((c for c in codes if not _blocked_by(c, student, tr) and _offered_now(c)), codes[0])
        blocked = _blocked_by(code, student, tr)
        if not _offered_now(code):
            note = "bu dönem açılmıyor" if tr else "not offered this term"
            waiting.append([f"**{display(code)}**", _title(code), f"{note}; {'önce ' if tr else ''}{blocked}{'' if tr else ' first'}" if blocked else note])
        elif blocked:
            waiting.append([f"**{display(code)}**", _title(code), f"önce {blocked}" if tr else f"{blocked} first"])
        else:
            ready.append([f"**{display(code)}**", _title(code)])
    if not ready and not waiting:
        return TreeAnswer("Zorunlu derslerinin tamamını bitirmişsin." if tr else "You have finished all your required courses.", sources=[_requirement_source(student)])
    if not waiting:
        lead = f"Kalan zorunlu derslerinin hepsini (**{len(ready)}**) bu dönem alabilirsin." if tr else f"You can take all of your remaining required courses (**{len(ready)}**) this term."
    elif not ready:
        lead = f"Kalan **{len(waiting)}** zorunlu dersinin hiçbirini bu dönem alamazsın." if tr else f"You cannot take any of your **{len(waiting)}** remaining required courses this term."
    else:
        lead = (
            f"Kalan zorunlu derslerinden **{len(ready)}** tanesini bu dönem alabilirsin, **{len(waiting)}** tanesi için beklemen gerekiyor." if tr else
            f"You can take **{len(ready)}** of your remaining required courses this term; **{len(waiting)}** have to wait."
        )
    parts = []
    if ready:
        parts.append(("**Şimdi alabileceklerin**" if tr else "**You can take now**") + "\n\n" + _table(["Ders", "Adı"] if tr else ["Course", "Title"], ready))
    if waiting:
        parts.append(("**Bekleyenler**" if tr else "**Waiting**") + "\n\n" + _table(["Ders", "Adı", "Neden"] if tr else ["Course", "Title", "Why"], waiting))
    return TreeAnswer(lead, "\n\n".join(parts), [_requirement_source(student), "Sabancı SUIS course schedule (official)"], facts={"ready": len(ready), "waiting": len(waiting)})


# ---- the way to graduation ---------------------------------------------------------------------


def _roadmap(student: Student, max_su: int, context: dict, postponed: str | None = None) -> graduation_roadmap.Roadmap:
    record(RULE, "Kalan dersleri dönemlere yerleştirir, sonucu yeniden denetler", "Places the remaining courses into terms and audits the result", graduation_roadmap.build)
    result = graduation_roadmap.build(
        student.program, student.term, student.completed, max_su=max_su, postponed=postponed,
        interest_codes=context.get("roadmap_interest_codes") or [], academic_year=student.academic_year,
    )
    if result is None or not result.closes:
        raise LookupError("roadmap_not_verified")
    return result


def _assumption(plan: graduation_roadmap.Roadmap, tr: bool) -> str:
    text = (
        f"_Plan, ders programı yayımlanmış son dönemden ({plan.terms[0].label_tr}) başlar. Planladığın her dersi geçtiğini ve derslerin son güz ve bahar programlarındaki gibi açıldığını varsayar._" if tr else
        f"_The plan starts with the last term whose schedule is published ({plan.terms[0].label_en}). It assumes that you pass every planned course and that courses open as in the latest fall and spring schedules._"
    )
    if plan.unverified:
        codes = ", ".join(plan.unverified)
        text += "\n\n" + (f"Önkoşulunu SUIS'ten kontrol et: {codes}." if tr else f"Check the prerequisites in SUIS: {codes}.")
    return text


def _roadmap_sources(student: Student) -> list[str]:
    return [_requirement_source(student), "Sabancı SUIS course schedule (official)", "course_prerequisite:202601"]


def _term_rows(plan: graduation_roadmap.Roadmap, tr: bool) -> list[list[Any]]:
    return [[t.label_tr if tr else t.label_en, ", ".join(code for code, _ in t.courses), t.su] for t in plan.terms]


def terms_left(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """How many terms the remaining courses need at the given load."""
    load = _credits_in(question, graduation_roadmap.DEFAULT_MAX_SU)
    plan = _roadmap(student, load, {})
    if not plan.terms:
        return TreeAnswer("Tüm koşulları tamamlamışsın, başka döneme gerek yok." if tr else "All requirements are complete; no further term is needed.")
    count, last = len(plan.terms), plan.terms[-1]
    lead = (
        f"Dönemde en fazla {load} SU alırsan **{count} dönem** sürer; **{last.label_tr}** sonunda mezun olursun." if tr else
        f"With at most {load} SU per term it takes **{count} terms**; you graduate at the end of **{last.label_en}**."
    )
    facts: dict[str, Any] = {"terms": count, "load": load}
    if load != graduation_roadmap.DEFAULT_MAX_SU:
        usual = _roadmap(student, graduation_roadmap.DEFAULT_MAX_SU, {})
        difference = count - len(usual.terms)
        lead += (
            f" {graduation_roadmap.DEFAULT_MAX_SU} SU ile {len(usual.terms)} dönem sürerdi" + (f", yani {abs(difference)} dönem {'uzuyor' if difference > 0 else 'kısalıyor'}." if difference else "; süre değişmiyor.") if tr else
            f" With {graduation_roadmap.DEFAULT_MAX_SU} SU it would take {len(usual.terms)} terms" + (f", so it is {abs(difference)} term(s) {'longer' if difference > 0 else 'shorter'}." if difference else "; the time does not change.")
        )
    columns = ["Dönem", "Dersler", "SU"] if tr else ["Term", "Courses", "SU"]
    return TreeAnswer(lead, _table(columns, _term_rows(plan, tr)) + "\n\n" + _assumption(plan, tr), _roadmap_sources(student), facts=facts)


def _by_category(plan: graduation_roadmap.Roadmap, student: Student, tr: bool) -> str:
    names = {
        "prerequisite": ("Önkoşul için gerekenler", "Needed as prerequisites"),
        "faculty_courses": ("Fakülte dersleri", "Faculty courses"),
        "ects": ("ECTS koşulu için", "For the ECTS requirement"),
    }
    grouped: dict[str, list[str]] = {}
    for term in plan.terms:
        for code, category in term.courses:
            grouped.setdefault(category, []).append(code)
    parts = []
    for category, codes in grouped.items():
        label = names[category][0 if tr else 1] if category in names else _category_label(category, "tr" if tr else "en")
        lines = [f"- **{c}** — {_title(c)} · {_su(c, student)} SU" for c in codes]
        parts.append(f"**{label}** ({sum(_su(c, student) for c in codes)} SU)\n\n" + "\n".join(lines))
    return "\n\n".join(parts)


def roadmap_courses(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """The full set of courses that completes the degree, by category."""
    plan = _roadmap(student, graduation_roadmap.DEFAULT_MAX_SU, {})
    left = _audit(student)["remaining_su_credits"]
    if not plan.terms:
        return TreeAnswer("Mezuniyet için alman gereken ders kalmamış." if tr else "No course is left for your degree.", context={"active_topic": "graduation_roadmap"})
    lead = (
        f"Mezuniyete {left} SU kaldı. Aşağıdaki **{len(plan.codes)} ders ({plan.su} SU)** tüm koşulları tamamlıyor." if tr else
        f"{left} SU are left. The **{len(plan.codes)} courses ({plan.su} SU)** below complete every requirement."
    )
    note = "Seçmeliler öneridir; aynı kategoriden başka bir dersle değiştirebilirsin." if tr else "Electives are suggestions; you can swap one for another course of the same category."
    return TreeAnswer(
        lead, f"{_by_category(plan, student, tr)}\n\n{note}\n\n{_assumption(plan, tr)}", _roadmap_sources(student),
        {"active_topic": "graduation_roadmap", "roadmap_interest_codes": [], "roadmap_max_su": graduation_roadmap.DEFAULT_MAX_SU, "roadmap_first": ""},
        {"courses": len(plan.codes), "su": plan.su},
    )


def roadmap_terms(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """The same courses, placed term by term."""
    load = _credits_in(question, int(context.get("roadmap_max_su") or graduation_roadmap.DEFAULT_MAX_SU))
    plan = _roadmap(student, load, context)
    lead = (
        f"Dönemde en fazla {load} SU ile plan **{len(plan.terms)} döneme** yayılıyor." if tr else
        f"With at most {load} SU per term, the plan spreads over **{len(plan.terms)} terms**."
    )
    columns = ["Dönem", "Dersler", "SU"] if tr else ["Term", "Courses", "SU"]
    return TreeAnswer(lead, _table(columns, _term_rows(plan, tr)) + "\n\n" + _assumption(plan, tr), _roadmap_sources(student), {"roadmap_max_su": load}, {"terms": len(plan.terms), "load": load})


def _candidates(student: Student) -> list[str]:
    model = degree_audit.load_requirements(student.program, student.term) or {"pools": {}}
    pools = model["pools"]
    return list(dict.fromkeys(c for key in ("required_courses", "core_electives", "area_electives") for c in pools.get(key, [])))


def _first_course(student: Student, plan: graduation_roadmap.Roadmap) -> tuple[str, list[str]]:
    """The first-term course that keeps the most other courses closed."""
    ranked = [(code, graduation_roadmap.unlocks(code, _candidates(student), student.completed)) for code, _ in plan.terms[0].courses]
    required = {c for c, category in plan.terms[0].courses if category == "required_courses"}
    return max(ranked, key=lambda item: (len(item[1]), item[0] in required, item[0]))


def roadmap_first(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """Which course to take first: the one that opens the most others."""
    record(RULE, "Bir dersin hangi dersleri açtığını sayar", "Counts which courses a course opens", graduation_roadmap.unlocks)
    plan = _roadmap(student, int(context.get("roadmap_max_su") or graduation_roadmap.DEFAULT_MAX_SU), context)
    code, opened = _first_course(student, plan)
    others = [c for c, _ in plan.terms[0].courses if c != code]
    if opened:
        lead = f"Önce **{code} — {_title(code)}** dersini al; programında **{len(opened)}** dersin önünü açıyor." if tr else f"Take **{code} — {_title(code)}** first; it opens **{len(opened)}** other courses in your program."
        details = ("Açtığı dersler: " if tr else "It opens: ") + ", ".join(opened[:12]) + ("…" if len(opened) > 12 else "") + "."
    else:
        lead = f"İlk dönem derslerin arasında başka bir dersi bekleten yok; **{code} — {_title(code)}** ile başlayabilirsin." if tr else f"None of your first-term courses holds another one back; you can start with **{code} — {_title(code)}**."
        details = ""
    if others:
        details += "\n\n" + (f"Aynı döneme planladıklarım: {', '.join(others)}." if tr else f"Planned for the same term: {', '.join(others)}.")
    return TreeAnswer(lead, details.strip(), _roadmap_sources(student), {"roadmap_first": code}, {"course": code, "opened": len(opened)})


def roadmap_postpone(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """What happens when the first course is left to a later term."""
    record(RULE, "Bir dersin hangi dersleri açtığını sayar", "Counts which courses a course opens", graduation_roadmap.unlocks)
    load = int(context.get("roadmap_max_su") or graduation_roadmap.DEFAULT_MAX_SU)
    plan = _roadmap(student, load, context)
    named = re.search(r"\b([a-z]{2,5}) ?(\d{3,5}[a-z]?)\b", fold(question))
    code = f"{named[1]} {named[2]}".upper() if named else context.get("roadmap_first") or _first_course(student, plan)[0]
    if display(code) not in plan.codes:
        raise LookupError("not_in_plan")
    closed = graduation_roadmap.unlocks(code, _candidates(student), student.completed)
    later = _roadmap(student, load, context, postponed=code)
    difference = len(later.terms) - len(plan.terms)
    if closed:
        lead = f"**{code}** dersini ertelersen, onu geçene kadar **{len(closed)}** dersi alamazsın." if tr else f"If you postpone **{code}**, you cannot take **{len(closed)}** courses until you pass it."
    else:
        lead = f"**{code}** dersini ertelemen başka bir dersi kilitlemez." if tr else f"Postponing **{code}** does not lock any other course."
    lead += (
        f" Mezuniyetin **{difference} dönem** uzar." if difference > 0 else " Planı kaydırınca mezuniyet dönemin değişmiyor."
    ) if tr else (
        f" Your graduation moves **{difference} term(s)** later." if difference > 0 else " With the plan rearranged, your graduation term stays the same."
    )
    details = (("Bekleyecek dersler: " if tr else "Courses that wait: ") + ", ".join(closed) + ".") if closed else ""
    return TreeAnswer(lead, details, _roadmap_sources(student), facts={"course": code, "closed": len(closed), "delay": max(difference, 0)})


def roadmap_prerequisites(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """The official prerequisites of every course in the plan."""
    plan = _roadmap(student, int(context.get("roadmap_max_su") or graduation_roadmap.DEFAULT_MAX_SU), context)
    rows, open_count = [], 0
    for code in plan.codes:
        official = catalog_prerequisites.verified_record(code)
        if official is None:
            ours = _curated_prerequisite_text(code)
            note = "SUIS'ten kontrol et" if tr else "check in SUIS"
            rows.append([f"**{code}**", f"{_clause(ours, tr)} ({note})" if ours else note, "—"])
            continue
        else:
            expression = catalog_prerequisites.expression_string(official.get("prerequisite_tree"))
            text = _clause(expression, tr) if expression else ("yok" if tr else "none")
            if official.get("min_completed_su_credits"):
                extra = f"{official['min_completed_su_credits']}+ SU"
                text = extra if not expression else f"{text}, {extra}"
        blocked = _blocked_by(code, student, tr)
        ready = not blocked
        open_count += ready
        rows.append([f"**{code}**", text, ("karşılıyorsun" if tr else "met") if ready else ("eksik: " if tr else "missing: ") + blocked])
    lead = (
        f"Plandaki {len(rows)} dersin **{open_count}** tanesinin önkoşulunu şimdiden karşılıyorsun." if tr else
        f"You already meet the prerequisites of **{open_count}** of the {len(rows)} planned courses."
    )
    columns = ["Ders", "Önkoşul", "Durumun"] if tr else ["Course", "Prerequisite", "You"]
    return TreeAnswer(lead, _table(columns, rows), ["course_prerequisite:202601"], facts={"ready": open_count, "courses": len(rows)})


def roadmap_interest(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """The roadmap again, with electives of the named interest first."""
    codes = context.get("interest_codes") or []
    label = context.get("interest_label") or ""
    if not codes:
        raise LookupError("interest_unknown")
    load = int(context.get("roadmap_max_su") or graduation_roadmap.DEFAULT_MAX_SU)
    plan = _roadmap(student, load, {"roadmap_interest_codes": codes})
    wanted = {norm(c) for c in codes}
    placed = [c for c in plan.codes if norm(c) in wanted]
    lead = (
        f"Planı {label} ağırlıklı kurdum: **{len(placed)}** ders bu alandan. Tüm koşullar yine **{len(plan.terms)} dönemde** tamamlanıyor." if tr else
        f"I rebuilt the plan around {label}: **{len(placed)}** courses are from this area. Everything still completes in **{len(plan.terms)} terms**."
    )
    parts = []
    if placed:
        parts.append("\n".join(f"- **{c}** — {_title(c)}" for c in placed))
    parts.append(_table(["Dönem", "Dersler", "SU"] if tr else ["Term", "Courses", "SU"], _term_rows(plan, tr)))
    parts.append(_assumption(plan, tr))
    return TreeAnswer(lead, "\n\n".join(parts), _roadmap_sources(student), {"roadmap_interest_codes": codes, "roadmap_first": ""}, {"placed": len(placed), "terms": len(plan.terms)})


# ---- this term -----------------------------------------------------------------------------------


def _scheduled(student: Student) -> list[str]:
    codes = [display(c["course_id"]) for c in (student.schedule or {}).get("courses") or []]
    if not codes:
        raise LookupError("no_schedule")
    return codes


def _category_of(code: str, student: Student, tr: bool) -> tuple[str, str]:
    """(category key, label) under which a planned course would count."""
    language = "tr" if tr else "en"
    after = degree_audit.audit(student.program, student.term, [*student.completed, code])
    if any(norm(code) == norm(c) for c in course_planner.UNIVERSITY_FRESHMAN + course_planner.UNIVERSITY_LATER + course_planner.HUM_MAJOR_WORKS):
        return "university_courses", _category_label("university_courses", language)
    key = next((c["category"] for c in after["categories"] if code in c["completed_courses"]), "free_electives")
    return key, _category_label(key, language)


def term_reasons(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """Why each course of the saved schedule was chosen."""
    record(RULE, "Bir dersin hangi dersleri açtığını sayar", "Counts which courses a course opens", graduation_roadmap.unlocks)
    codes = _scheduled(student)
    candidates = _candidates(student)
    rows, required = [], 0
    for code in codes:
        key, label = _category_of(code, student, tr)
        required += key in {"required_courses", "university_courses"}
        opened = graduation_roadmap.unlocks(code, candidates, student.completed)
        reason = {
            "required_courses": ("Mezuniyet için şart", "Needed to graduate"),
            "university_courses": ("Mezuniyet için şart", "Needed to graduate"),
        }.get(key, ("Bu kategoride kredin eksik", "You still need credits here"))[0 if tr else 1]
        if opened:
            reason += f"; {len(opened)} dersin önünü açıyor" if tr else f"; opens {len(opened)} courses"
        rows.append([f"**{code}**", label, reason])
    lead = (
        f"Bu {len(codes)} dersi, önkoşullarını karşıladığın, bu dönem açılan ve saatleri çakışmayan dersler arasından seçtim. **{required}** tanesi zorunlu." if tr else
        f"I chose these {len(codes)} courses from those you are ready for, that open this term and do not overlap. **{required}** of them are required."
    )
    return TreeAnswer(lead, _table(["Ders", "Kategori", "Neden"] if tr else ["Course", "Category", "Why"], rows), [_requirement_source(student), "Sabancı SUIS course schedule (official)"], facts={"courses": len(codes), "required": required})


def term_total(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """Credits of the saved schedule and what is left after it."""
    codes = _scheduled(student)
    total = sum(_su(c, student) for c in codes)
    ects = sum((course_planner.resolve(c) or {}).get("ects") or 0 for c in codes)
    before = _audit(student)["remaining_su_credits"]
    after = degree_audit.audit(student.program, student.term, [*student.completed, *codes])["remaining_su_credits"]
    lead = (
        f"Toplam **{total} SU** ({_num(ects)} ECTS) ediyor. Hepsini geçersen mezuniyete {before} yerine **{after} SU** kalır." if tr else
        f"It adds up to **{total} SU** ({_num(ects)} ECTS). If you pass them all, **{after} SU** remain instead of {before}."
    )
    rows = [[f"**{c}**", _title(c), _su(c, student)] for c in codes]
    return TreeAnswer(lead, _table(["Ders", "Adı", "SU"] if tr else ["Course", "Title", "SU"], rows), [_requirement_source(student), "Sabancı SUIS course schedule (official)"], facts={"su": total, "after": after})


def term_swap(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """For each elective in the schedule, one replacement that fits the same timetable."""
    codes = _scheduled(student)
    record(RULE, "Değişen dersle programı yeniden kurup çakışma arar", "Rebuilds the timetable with the new course and looks for overlaps", schedule_planner.build_timetable)
    pool = course_planner.build_plan(
        student.program, student.term, student.completed, target=30, minimum_su_credits=0, max_courses=30,
        balance_by_subject=False, academic_year=student.academic_year, excluded_codes=[*codes, *student.excluded],
    ).recommended
    rows, fixed, used = [], [], set()
    for code in codes:
        key, label = _category_of(code, student, tr)
        if key in {"required_courses", "university_courses"}:
            fixed.append(code)
            continue
        rest = [norm(c) for c in codes if c != code]
        for item in pool:
            if item.code in used or item.su != _su(code) or item.category in {"required", "university"}:
                continue
            timetable = schedule_planner.build_timetable([*rest, item.code])
            if len(timetable.placed) == len(rest) + 1:
                used.add(item.code)
                rows.append([f"**{code}**", f"**{display(item.code)}** — {_title(item.code)}", _category_of(display(item.code), student, tr)[1]])
                break
    if not rows:
        lead = "Programındaki derslerin hepsi zorunlu ya da yerine çakışmayan bir ders bulamadım." if tr else "Every course in your schedule is required, or no replacement fits without an overlap."
    else:
        lead = f"**{len(rows)}** seçmeli dersin yerine, krediyi değiştirmeyen ve çakışmayan birer ders buldum." if tr else f"For **{len(rows)}** electives I found a replacement with the same credits and no overlap."
    details = _table(["Çıkarırsan", "Yerine", "Kategori"] if tr else ["If you drop", "Take", "Category"], rows) if rows else ""
    if fixed:
        details += "\n\n" + (f"Şunlar mezuniyet için şart, çıkarmanı önermem: {', '.join(fixed)}." if tr else f"These are needed to graduate, so I would keep them: {', '.join(fixed)}.")
    return TreeAnswer(lead, details.strip(), [_requirement_source(student), "Sabancı SUIS course schedule (official)"], facts={"swaps": len(rows)})


# ---- GPA -----------------------------------------------------------------------------------------


def _gpa_totals(student: Student) -> tuple[float, float]:
    courses = student.gpa["courses"]
    return sum(GRADE_POINTS[c["grade"]] * (c.get("su_credits") or 0) for c in courses), float(student.gpa["gpa_eligible_su_credits"])


def _load(question: str, context: dict) -> int:
    bulk = re.search(r"\b(\d{1,2})\s*ders", fold(question))
    if bulk:
        return max(1, min(8, int(bulk[1]))) * gpa_planner.DEFAULT_COURSE_SU
    return _credits_in(question, int(context.get("gpa_load") or TERM_SU))


_GRADE_IN = (
    r"\b([a-df][+-]?)(?:'\w+)? (?:al|gel|getir|yap|ol)", r"\b(?:all|straight) ([a-df][+-]?)(?:'?s)?(?![a-z])",
    r"\b(?:get|got|with|an?) (?:an? )?([a-df][+-]?)(?:'?s)?(?![a-z])", r"^([a-df][+-]?)$",
)


def _grade_in(question: str) -> str:
    """The letter grade a question names; LookupError rather than a guess."""
    text = fold(question)
    found = next((m for m in (re.search(p, text) for p in _GRADE_IN) if m), None)
    if found is None or found[1].upper() not in GRADE_POINTS:
        raise LookupError("grade_unknown")
    return found[1].upper()


GPA_SOURCE = "Deterministic GPA projection (student's own course-history grades)"


def _with(points: float, credit: float, load: float, grade_points: float) -> float:
    return round_gpa(points + load * grade_points, credit + load)


def gpa_raise(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """The highest GPA this term can give, and the usual grades in between."""
    points, credit = _gpa_totals(student)
    load = _load(question, context)
    now, best = student.gpa["gpa"], _with(points, credit, load, 4.0)
    lead = (
        f"GPA'n şu an **{now:.2f}**. Bu dönem {load} SU alıp hepsinden A alırsan en fazla **{best:.2f}** olur ({best - now:+.2f})." if tr else
        f"Your GPA is **{now:.2f}** now. With {load} SU this term and all A's it can reach **{best:.2f}** at most ({best - now:+.2f})."
    )
    rows = []
    for grade in ("A", "A-", "B+", "B", "B-", "C+", "C"):
        new = _with(points, credit, load, GRADE_POINTS[grade])
        rows.append([grade, f"**{new:.2f}**", f"{new - now:+.2f}"])
    columns = ["Dönem ortalaman", "Yeni GPA", "Fark"] if tr else ["Term average", "New GPA", "Change"]
    note = f"_{credit:g} SU'luk notun hesaba katıldı; bu dönem {load} SU varsaydım._" if tr else f"_Based on your {credit:g} graded SU, assuming {load} SU this term._"
    return TreeAnswer(lead, _table(columns, rows) + "\n\n" + note, [GPA_SOURCE], {"active_topic": "gpa_planning", "gpa_load": load, "gpa_target": 0, "gpa_repeat": ""}, {"now": now, "best": best})


def gpa_all_same(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """The GPA after a term with one and the same grade everywhere."""
    grade = _grade_in(question)
    points, credit = _gpa_totals(student)
    load = _load(question, context)
    now, new = student.gpa["gpa"], _with(points, credit, load, GRADE_POINTS[grade])
    direction = ("yükselir" if new > now else "düşer" if new < now else "değişmez") if tr else ("rises" if new > now else "drops" if new < now else "does not change")
    if tr:
        lead = f"Bu dönem {load} SU'nun hepsinden **{grade}** alırsan GPA'n **{now:.2f}** → **{new:.2f}** olur; {f'{abs(new - now):.2f} puan ' if new != now else ''}{direction}."
    else:
        lead = f"With **{grade}** in all {load} SU this term, your GPA goes **{now:.2f}** → **{new:.2f}**; it {direction}{f' by {abs(new - now):.2f}' if new != now else ''}."
    calculation = f"({points:g} + {load} × {GRADE_POINTS[grade]:g}) / ({credit:g} + {load}) = {new:.2f}"
    return TreeAnswer(lead, ("Hesap: " if tr else "Calculation: ") + calculation, [GPA_SOURCE], {"active_topic": "gpa_planning", "gpa_load": load}, {"now": now, "new": new})


def _target(question: str, context: dict) -> float | None:
    found = re.search(r"\b([1-4][.,]\d{1,2}|[2-4])\b(?!\s*(?:su\b|kredi|ders|donem|credit|course|term))", (question or "").translate(str.maketrans("İı", "Ii")).lower())
    if found:
        return float(found[1].replace(",", "."))
    return float(context.get("gpa_target") or 0) or None


def gpa_target(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """The term average needed to reach a target GPA."""
    target = _target(question, context)
    if target is None or target > 4:
        raise LookupError("target_unknown")
    points, credit = _gpa_totals(student)
    load = _load(question, context)
    now, best = student.gpa["gpa"], _with(points, credit, load, 4.0)
    need = (target * (credit + load) - points) / load
    reachable = best >= target  # both with two decimals, as a GPA is reported
    shown = min(4.0, max(0.0, -(-round(need * 100, 6) // 1) / 100))  # rounded up: it must be enough
    if now >= target and need <= 0:
        lead = f"GPA'n ({now:.2f}) zaten {target:.2f} üstünde ve bu dönem altına düşmez." if tr else f"Your GPA ({now:.2f}) is already above {target:.2f} and cannot fall below it this term."
    elif not reachable:
        lead = (
            f"Bu dönem **{target:.2f}** olmuyor: {load} SU'nun hepsinden A alsan bile GPA'n **{best:.2f}** olur." if tr else
            f"**{target:.2f}** is out of reach this term: even with all A's in {load} SU your GPA would be **{best:.2f}**."
        )
    else:
        lead = (
            f"GPA'nı {now:.2f}'den **{target:.2f}** yapmak için bu dönem {load} SU'da ortalaman en az **{shown:.2f}** olmalı." if tr else
            f"To move your GPA from {now:.2f} to **{target:.2f}**, you need a term average of at least **{shown:.2f}** in {load} SU."
        )
    calculation = f"({target:.2f} × ({credit:g} + {load}) − {points:g}) / {load} = {need:.2f}"
    return TreeAnswer(lead, ("Hesap: " if tr else "Calculation: ") + calculation, [GPA_SOURCE], {"active_topic": "gpa_planning", "gpa_target": target, "gpa_load": load}, {"target": target, "reachable": reachable, "need": shown, "best": best})


def gpa_target_terms(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """How many terms the target needs, and whether graduation comes first."""
    target = _target(question, context)
    if target is None or target > 4:
        raise LookupError("target_unknown")
    points, credit = _gpa_totals(student)
    load = _load(question, context)
    left = _audit(student)["remaining_su_credits"]
    ceiling = _with(points, credit, left, 4.0) if left else student.gpa["gpa"]

    def su_with(grade_points: float) -> int | None:
        """Whole credits with this average until the reported GPA (two decimals) is the target."""
        for su in range(0, 401):
            if _with(points, credit, su, grade_points) >= target:
                return su
        return None

    rows = []
    for grade in ("A", "A-", "B+"):
        su = su_with(GRADE_POINTS[grade])
        if su is None:
            text = "ulaşılamaz" if tr else "not reachable"
        elif su > left:
            text = f"{su} SU gerekir, mezuniyete {left} SU kaldı" if tr else f"needs {su} SU, only {left} SU are left"
        else:
            count = -(-su // load)
            text = f"{count} dönem ({su} SU)" if tr else f"{count} term(s) ({su} SU)"
        rows.append([grade, text])
    needed = su_with(4.0)
    fastest = None if needed is None else -(-needed // load)
    if fastest == 0:
        lead = f"GPA'n zaten {target:.2f} ya da üstünde." if tr else f"Your GPA is already {target:.2f} or higher."
    elif needed is None or needed > left:
        lead = (
            f"**{target:.2f}** mezuniyete kadar mümkün değil: kalan {left} SU'nun hepsinden A alsan GPA'n en fazla **{ceiling:.2f}** olur." if tr else
            f"**{target:.2f}** is not possible before graduation: with A in all remaining {left} SU your GPA reaches **{ceiling:.2f}** at most."
        )
    else:
        lead = (
            f"Her dönem {load} SU alıp hepsinden A alırsan **{target:.2f}** ortalamaya **{fastest} dönemde** ulaşırsın." if tr else
            f"With {load} SU and all A's every term, you reach **{target:.2f}** in **{fastest} term(s)**."
        )
    columns = ["Her dönem ortalaman", "Süre"] if tr else ["Average every term", "Time"]
    return TreeAnswer(lead, _table(columns, rows), [GPA_SOURCE, _requirement_source(student)], {"gpa_target": target}, {"target": target, "ceiling": ceiling, "terms": fastest})


def _repeat_rows(student: Student) -> list[tuple[str, str, float, float]]:
    points, credit = _gpa_totals(student)
    rows = [
        (c["code"], c["grade"], float(c.get("su_credits") or 0), round_gpa(points + (4.0 - GRADE_POINTS[c["grade"]]) * (c.get("su_credits") or 0), credit))
        for c in student.gpa["courses"] if c["grade"] != "A" and (c.get("su_credits") or 0) > 0
    ]
    return sorted(rows, key=lambda r: (-(4.0 - GRADE_POINTS[r[1]]) * r[2], r[0]))


_REPEAT_NOTE = (
    "_Tekrar alınan dersin son notu eskisinin yerine geçer. Hangi notların tekrar alınabileceğini kayıttan önce Öğrenci Kaynakları'na sor._",
    "_The latest grade of a repeated course replaces the old one. Before you register, ask Student Resources which grades may be repeated._",
)


def gpa_repeat(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """The completed course whose repetition raises the GPA most."""
    rows = _repeat_rows(student)
    if not rows:
        return TreeAnswer("Bütün notların A; tekrar almak GPA'nı yükseltmez." if tr else "All your grades are A; repeating cannot raise your GPA.", sources=[GPA_SOURCE])
    code, grade, su, new = rows[0]
    now = student.gpa["gpa"]
    lead = (
        f"En çok **{code}** yükseltir: notun {grade}, tekrar alıp A alırsan GPA'n {now:.2f} → **{new:.2f}** olur." if tr else
        f"**{code}** raises it most: your grade is {grade}; with an A your GPA goes {now:.2f} → **{new:.2f}**."
    )
    columns = ["Ders", "Şimdiki not", "SU", "A alırsan GPA"] if tr else ["Course", "Grade now", "SU", "GPA with an A"]
    table = _table(columns, [[f"**{c}**", g, f"{s:g}", f"**{n:.2f}**"] for c, g, s, n in rows[:5]])
    return TreeAnswer(lead, f"{table}\n\n{_REPEAT_NOTE[0 if tr else 1]}", [GPA_SOURCE], {"active_topic": "gpa_planning", "gpa_repeat": code}, {"course": code, "new": new})


def gpa_repeat_result(student: Student, question: str, context: dict, tr: bool) -> TreeAnswer:
    """The GPA after repeating the course that was just named with a given grade."""
    code = context.get("gpa_repeat") or (_repeat_rows(student) or [("",)])[0][0]
    course = next((c for c in student.gpa["courses"] if c["code"] == code), None)
    if course is None:
        raise LookupError("repeat_unknown")
    grade = _grade_in(question)
    points, credit = _gpa_totals(student)
    su, old = float(course.get("su_credits") or 0), course["grade"]
    now = student.gpa["gpa"]
    new = round_gpa(points + (GRADE_POINTS[grade] - GRADE_POINTS[old]) * su, credit)
    lead = (
        f"**{code}** dersinin {old} notu **{grade}** olursa GPA'n {now:.2f} → **{new:.2f}** olur ({new - now:+.2f})." if tr else
        f"If your {old} in **{code}** becomes **{grade}**, your GPA goes {now:.2f} → **{new:.2f}** ({new - now:+.2f})."
    )
    calculation = f"({points:g} − {su:g} × {GRADE_POINTS[old]:g} + {su:g} × {GRADE_POINTS[grade]:g}) / {credit:g} = {new:.2f}"
    return TreeAnswer(lead, ("Hesap: " if tr else "Calculation: ") + calculation + "\n\n" + _REPEAT_NOTE[0 if tr else 1], [GPA_SOURCE], {"gpa_repeat": code}, {"new": new, "course": code})


#: Node id -> function. Nodes that are missing here are answered by an existing branch of main.py.
HANDLERS: dict[str, Callable[[Student, str, dict, bool], TreeAnswer]] = {
    "graduation.categories": graduation_categories,
    "graduation.required": required_left,
    "graduation.required.now": required_now,
    "graduation.terms": terms_left,
    "graduation.terms.load": terms_left,
    "roadmap": roadmap_courses,
    "roadmap.terms": roadmap_terms,
    "roadmap.terms.load": roadmap_terms,
    "roadmap.first": roadmap_first,
    "roadmap.first.postpone": roadmap_postpone,
    "roadmap.interest": roadmap_interest,
    "roadmap.interest.prerequisites": roadmap_prerequisites,
    "term.why": term_reasons,
    "term.why.swap": term_swap,
    "term.total": term_total,
    "gpa": gpa_raise,
    "gpa.all_a": gpa_all_same,
    "gpa.all_a.all_b": gpa_all_same,
    "gpa.target": gpa_target,
    "gpa.target.terms": gpa_target_terms,
    "gpa.repeat": gpa_repeat,
    "gpa.repeat.result": gpa_repeat_result,
}


def answer(node_id: str, student: Student, question: str, context: dict, language: str) -> TreeAnswer:
    """Compute a node's answer. LookupError names what is missing for a verified one."""
    handler = HANDLERS[node_id]
    record(RULE, "Cevabın metnini ve tablosunu kurar", (handler.__doc__ or "").strip().splitlines()[0], handler)
    return handler(student, question, context, language == "tr")
