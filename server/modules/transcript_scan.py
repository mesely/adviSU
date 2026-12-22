"""What: turns the lines that the browser read from a pictured transcript into courses to confirm.
Used by: routes/transcript_scan.py.
Notes: optical reading makes mistakes ("Cc" for "C", "uG" for "UG", "l0l" for "101"), so nothing here is
saved. Each row is checked against what the document and the catalogue say as well, and `checks` names what
a student should look at. The three layouts (SUIS, e-Devlet, Student Resources) share one row reader.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from functools import lru_cache

from modules import course_planner, curriculum_registry, transcript_parser
from modules.config import DEGREE_DATA_DIR
from modules.transcript_parser import ALL_GRADES, GRADE_POINTS, TranscriptAttempt

_NUMBER = r"\d{1,3}[.,]\d{1,2}|\d{1,2}"
_SEASON = {"g": "Fall", "b": "Spring", "y": "Summer"}
_TERM_RE = re.compile(r"^\W*(Fall|Spring|Summer)\s+(\d{4})\s*\S\s*(\d{4})\b", re.IGNORECASE)
#: "2022-2023 Güz Dönemi", also read as "Giiz Donemi". "döneminde" belongs to a sentence, not a heading.
_YOK_TERM_RE = re.compile(r"^\W*(\d{4})\s*\S\s*(\d{4})\s+([GBY])\w{2,5}\s+(?:D\w{1,3}nemi|Okulu)\b", re.IGNORECASE)
_YOK_ENGLISH_TERM_RE = re.compile(r"^\W*(\d{4})\s*\S\s*(\d{4})\s+(Fall|Spring|Summer)\s+(?:Term|School)", re.IGNORECASE)

_CODE_RE = re.compile(r"^[^\w€$]{0,3}\s?(?P<subject>[A-Za-z0-9€$|]{2,5})\s?(?P<number>[0-9OoQlI|SBZs\])]{3,5})(?P<suffix>[A-Z]{0,2})(?=\s|$)")
#: Something short, a number and a title: a row whose code was not readable.
_UNREAD_CODE_RE = re.compile(r"^(?P<code>\S{1,5}\s?[\w\]|]{2,5})\s+(?=[A-Za-z]{2})")
_SUBJECT_FIX = str.maketrans({"€": "C", "$": "S", "0": "O", "1": "I", "|": "I", "5": "S", "8": "B", "6": "G"})
_NUMBER_FIX = str.maketrans({"O": "0", "o": "0", "Q": "0", "l": "1", "I": "1", "|": "1", "]": "1", ")": "1", "s": "5", "S": "5", "B": "8", "Z": "2"})

#: GRADE CREDIT [QUALITY POINT] ECTS [STATUS], the SUIS and Student Resources layouts.
_TAIL_RE = re.compile(
    rf"(?:^|\s)(?P<grade>\S{{1,4}})\s+(?P<a>\d{{1,3}}[.,]?\d{{2}})\s+(?P<b>\d{{1,3}}[.,]?\d{{2}})"
    r"(?:\s+(?P<c>\d{1,3}[.,]?\d{2}|[\dLlI][.,]?[O0]{2}))?(?:\s+\W{0,2}(?P<status>Excluded|Repeated)\w*)?\W*$",
    re.IGNORECASE,
)
#: STATUS LANGUAGE HOURS HOURS CREDIT ECTS GRADE POINTS, the e-Devlet layout.
_YOK_TAIL_RE = re.compile(
    rf"\s\d{{1,2}}\s+\d{{1,2}}\s+(?P<credit>{_NUMBER})\s+(?P<ects>{_NUMBER})\s+(?P<grade>[^\s\d.,]\S{{0,2}})\s+(?P<points>{_NUMBER})(?=\s|$)"
)
#: The same end with damaged numbers; the language column in front keeps it from matching prose.
_YOK_DAMAGED_TAIL_RE = re.compile(
    r"\s(?P<language>[IlTt]?[nor]g?\.|[A-Za-z]{1,2}g\.|Tr)\s+\S{1,2}\s+\S{1,2}\s+(?P<credit>\S{1,3})\s+(?P<ects>\S{1,3})\s+"
    r"(?P<grade>\S{1,3})\s+(?P<points>\S{1,4})(?=\s|$)"
)
_IN_PROGRESS_RE = re.compile(r"Registered|In Progress", re.IGNORECASE)
_LEVEL_RE = re.compile(r"\s\W{0,3}\s?(?:FDY|UG|MA|DR|SP)\W*$", re.IGNORECASE)
#: The block under a term; a wrapped row never continues past it.
_END_OF_ROWS_RE = re.compile(r"^\W*(?:Standing|Dean|GPA|Term\b|Cumulative|DNO|COURSE CODE|\(GPA)", re.IGNORECASE)
_PROGRAM_RE = re.compile(r"\bProgram\s*[:;]\s*(?P<name>\S.*)$")

_TERM_GPA_RES = (
    re.compile(r"^\W*Term\W+(?P<gpa>\d[.,]?\d{2})\s+\d+[.,]?\d{2}\s+\d+[.,]?\d{2}\W*$"),
    re.compile(r"^\W*Term\W+\d+[.,]?\d{2}\s+\d+[.,]?\d{2}\s+(?P<gpa>\d[.,]?\d{2})\s"),
    re.compile(r"\bDNO\W+(?P<gpa>\d[.,]\d{1,2})\b"),
)
_CUMULATIVE_GPA_RES = (
    re.compile(r"^\W*Cumulative\W+(?P<gpa>\d[.,]?\d{2})\s+\d+[.,]?\d{2}\s+\d+[.,]?\d{2}\W*$"),
    re.compile(r"^\W*Cumulative\W+\d+[.,]?\d{2}\s+\d+[.,]?\d{2}\s+(?P<gpa>\d[.,]?\d{2})\s"),
    re.compile(r"\bGNO\W+(?P<gpa>\d[.,]\d{1,2})\b"),
)
_TITLE_MATCH = 0.6


@dataclass
class ScannedRow:
    code: str
    title: str
    grade: str
    credit: float
    ects: float
    term: str
    status: str | None
    page: int
    first_line: int
    last_line: int
    #: what the student should compare with the picture: "code", "grade"
    checks: list[str] = field(default_factory=list)
    #: the printed quality points already prove the grade
    proven: bool = False


@dataclass
class ScannedTranscript:
    rows: list[ScannedRow]
    gpa: float | None
    reported_gpa: float | None
    program: str | None
    first_term: str | None


def _value(text: str) -> float:
    """"3,00" and "300" (the point is the first thing a bad scan loses) are both 3.00."""
    text = re.sub(r"[LlI]", "1", text).replace("O", "0")
    return float(text.replace(",", ".")) if re.search(r"[.,]", text) or len(text) < 3 else int(text) / 100


def read_grade(token: str) -> tuple[str, bool]:
    """(grade, clean). ``clean`` is False when the token had to be guessed; "" when it is no grade."""
    token = re.sub(r"[–—~_=]", "-", token).strip(".,;:'\"|()[]{}‘’“”")
    if token in ALL_GRADES:
        return token, True
    # Capitals whose small letter has the same shape are read twice or in the wrong case: "Cc", "s", "Ww".
    folded = re.sub(r"^([CSWUPI])[cswupi1l|]$", r"\1", token)
    folded = folded[:1].upper() + folded[1:] if folded[:1] in "cswup" else folded
    if folded in ALL_GRADES:
        return folded, folded not in {"I", "IP"}
    guess = folded.replace("8", "B").replace("5", "S").replace("$", "S").replace("€", "C").replace("©", "C").replace("1P", "IP")
    guess = re.sub(r"^([BCD])[t4f*#]$", r"\1+", guess.upper() if len(guess) == 1 else guess)
    return (guess, False) if guess in ALL_GRADES else ("", False)


def _grade_from_points(credit: float, points: float) -> str | None:
    """The document prints credit x grade value, which settles the grade by arithmetic."""
    if credit <= 0 or points <= 0:
        return None
    fits = [grade for grade, value in GRADE_POINTS.items() if abs(value * credit - points) < 0.051 * max(credit, 1) / 2]
    return fits[0] if len(fits) == 1 else None


def _checked_grade(token: str, credit: float, points: float | None) -> tuple[str, bool, bool]:
    """(grade, certain, proven by the points). The points decide when they fit exactly one grade."""
    grade, clean = read_grade(token)
    by_points = _grade_from_points(credit, points) if points is not None else None
    if by_points:
        return by_points, by_points == grade, by_points == grade
    if points is not None and credit > 0 and grade in GRADE_POINTS and abs(GRADE_POINTS[grade] * credit - points) > 0.1:
        return grade, False, False
    return grade, clean, False


@lru_cache(maxsize=2)
def _subjects(data_dir: str) -> frozenset[str]:
    codes = list(course_planner._catalog(data_dir)) + list(course_planner._offered_course_codes(data_dir))
    return frozenset(m.group(0) for code in codes if (m := re.match(r"[A-Z]+", code)))


def _read_code(line: str) -> tuple[str, str] | None:
    """(code, rest of the line) when the line starts with a course code of a known subject."""
    match = _CODE_RE.match(line)
    if not match:
        return None
    subjects = _subjects(str(DEGREE_DATA_DIR))
    raw = match["subject"].upper()
    subject = raw if raw in subjects else raw.translate(_SUBJECT_FIX)
    if subject not in subjects and subject not in {"ELAE", "CIP", "ENG"}:
        return None
    number = match["number"].translate(_NUMBER_FIX)
    return f"{subject} {number}{match['suffix']}", line[match.end():]


def _term(line: str) -> str | None:
    if m := _TERM_RE.match(line):
        season, start, end = m[1].capitalize(), int(m[2]), int(m[3])
    elif m := _YOK_ENGLISH_TERM_RE.match(line):
        season, start, end = m[3].capitalize(), int(m[1]), int(m[2])
    elif m := _YOK_TERM_RE.match(line):
        season, start, end = _SEASON[m[3].lower()], int(m[1]), int(m[2])
    else:
        return None
    return f"{season} {start}-{start + 1}" if end == start + 1 else None


def _damaged_term(line: str, previous: str | None) -> str | None:
    """The heading whose letters or years were misread ("Falli2025:2026"): the next terms are the only candidates."""
    if not previous:
        return None
    year = int(previous.split()[1][:4])
    order = [(season, year + step) for step in (0, 1) for season in ("Fall", "Spring", "Summer")]
    at = order.index((previous.split()[0], year))
    names = [f"{season} {start}-{start + 1}" for season, start in order[at + 1: at + 4]]
    read = line[:20].lower()
    scores = sorted(((SequenceMatcher(None, read[: len(name) + 1], name.lower()).ratio(), name) for name in names), reverse=True)
    return scores[0][1] if scores[0][0] >= 0.5 and scores[0][0] - scores[1][0] > 0.05 else None


def _similar(read: str, official: str) -> float:
    left, right = (re.sub(r"[^a-z]", "", text.lower()) for text in (read, official))
    if not left or not right:
        return 0.0
    # The catalogue shortens some titles and the document others.
    size = max(min(len(left), len(right)), 6)
    return max(SequenceMatcher(None, left, right).ratio(), SequenceMatcher(None, left[:size], right[:size]).ratio())


def _tail(text: str) -> dict | None:
    """Title, grade and numbers from the text after the code, or None when the line has no such end."""
    if m := _YOK_TAIL_RE.search(text):
        credit, points = _value(m["credit"]), _value(m["points"])
        grade, sure, proven = _checked_grade(m["grade"], credit, points)
        title = re.sub(r"\s+\S{1,2}\s+\S{2,4}$", "", text[: m.start()])  # status and language columns
        return {"title": title, "grade": grade, "sure": sure, "credit": credit, "ects": _value(m["ects"]), "status": None,
                "proven": proven}
    if m := _TAIL_RE.search(text):
        credit = _value(m["a"])
        points = _value(m["b"]) if m["c"] else None
        grade, sure, proven = _checked_grade(m["grade"], credit, points)
        status = m["status"].capitalize() if m["status"] else None
        title = text[: m.start()]
        if not grade and re.fullmatch(r"\W*(?:FDY|UG|MA|DR|SP)\W*", m["grade"], re.IGNORECASE) is None and len(m["grade"]) > 3:
            title = text[: m.end("grade")]
        return {"title": title, "grade": grade, "sure": sure, "credit": credit,
                "ects": _value(m["c"] or m["b"]), "status": status, "proven": proven}
    return None


def _damaged_tail(code: str, text: str) -> dict | None:
    """A row whose numbers were misread. The catalogue gives the credit; without proof the grade stays open."""
    if _IN_PROGRESS_RE.search(text):
        return None
    record = course_planner.resolve(code) or {}
    credit = float(record.get("su_credits") or 0)
    if m := _YOK_DAMAGED_TAIL_RE.search(text):
        if re.fullmatch(_NUMBER, m["credit"]) and _value(m["credit"]) <= 8:
            credit = _value(m["credit"])
        grade, _ = read_grade(m["grade"])
        digits = re.sub(r"\D", "", m["points"].translate(_NUMBER_FIX).replace("L", "1").replace("n", "11"))
        proven = bool(grade) and any(
            _grade_from_points(credit, value) == grade for value in (int(digits or 0), int(digits or 0) / 10)
        )
        title = re.sub(r"\s+\S{1,2}$", "", text[: m.start()])
        return {"title": title, "grade": grade, "sure": proven, "credit": credit, "ects": float(record.get("ects") or 0),
                "status": None, "proven": proven}
    numbers = re.search(r"\s(?:FDY|UG)\W.*\d", text, re.IGNORECASE)
    if numbers and record:
        return {"title": text[: numbers.start()], "grade": "", "sure": False, "credit": credit,
                "ects": float(record.get("ects") or 0), "status": None, "proven": False}
    return None


def _code_from_title(read_code: str, *titles: str) -> str | None:
    """The one catalogue course with this title and nearly this number; used when the code itself is damaged."""
    digits = re.sub(r"\D", "", re.sub(r"^\S*\s", "", read_code).translate(_NUMBER_FIX))
    found: dict[str, tuple[bool, float]] = {}
    for code, record in course_planner._catalog(str(DEGREE_DATA_DIR)).items():
        number = re.sub(r"\D", "", code)
        if sum(a == b for a, b in zip(number, digits)) < 2:
            continue
        score = max((_similar(title, record.get("official_name") or "") for title in titles if len(title) > 5), default=0.0)
        if score >= 0.85:
            found[code] = (code[-len(digits):] == digits, score)
    if not found:
        return None
    best = max(found, key=lambda code: found[code])
    return course_planner.display_code(best) if sum(v == found[best] for v in found.values()) == 1 else None


def _clean_title(text: str) -> str:
    return re.sub(r"\s+", " ", _LEVEL_RE.sub("", text)).strip(" -~|.,_")


def _flag_code(row: ScannedRow, english_title: str) -> None:
    record = course_planner.resolve(row.code)
    if record is None:
        row.code = _code_from_title(row.code, row.title, english_title) or row.code
        row.checks.append("code")
        return
    official = record.get("official_name") or ""
    if max(_similar(row.title, official), _similar(english_title, official)) < _TITLE_MATCH:
        row.checks.append("code")
    else:
        row.title = official or row.title


def _settle_term(rows: list[ScannedRow], reported: float | None) -> None:
    """The printed term average confirms the letter grades of the term, or tells that one of them is wrong."""
    if reported is None or not rows:
        return
    graded = [r for r in rows if r.grade in GRADE_POINTS and r.status != "Excluded" and r.credit > 0]
    credits = sum(r.credit for r in graded)
    if not credits:
        return
    average = transcript_parser.round_gpa(sum(GRADE_POINTS[r.grade] * r.credit for r in graded), credits)
    # One hundredth is rounding; a single wrong grade moves the average of a term by more.
    fits = abs(average - reported) < 0.011
    for row in graded:
        if fits:
            row.checks = [check for check in row.checks if check != "grade"]
        elif not row.proven and "grade" not in row.checks:
            row.checks.append("grade")


def read_scan(pages: list[list[str]]) -> ScannedTranscript:
    lines = [(page, index, " ".join(text.split())) for page, texts in enumerate(pages) for index, text in enumerate(texts)]
    rows: list[ScannedRow] = []
    term: str | None = None
    term_start = 0
    heading_due = False
    program: str | None = None
    reported_gpa: float | None = None

    for at, (page, index, line) in enumerate(lines):
        if name := _PROGRAM_RE.search(line):
            program = curriculum_registry.resolve_program_code(name["name"].strip(" .,|")) or program
        if found := _term(line):
            if found != term:
                term, term_start = found, len(rows)
            heading_due = False
            continue
        if re.search(r"\bStatus\W+\w+\W+Level\b", line):
            # The heading is on the line above or below this one; page breaks repeat it.
            heading_due = _term(lines[at - 1][2]) is None if at else True
        elif heading_due:
            heading_due = False
            if found := _damaged_term(line, term):
                term, term_start = found, len(rows)
                continue
        for pattern in _CUMULATIVE_GPA_RES:
            if m := pattern.search(line):
                reported_gpa = _value(m["gpa"]) or reported_gpa
        for pattern in _TERM_GPA_RES:
            if m := pattern.search(line):
                _settle_term(rows[term_start:], _value(m["gpa"]))
        coded = _read_code(line)
        if coded is None and (m := _UNREAD_CODE_RE.match(line)) and _tail(line):
            coded = m["code"], line[m.end():]
        if coded is None or term is None:
            continue
        code, rest = coded
        tail, last = _tail(rest), at
        text = rest
        # A long title can push the grade to the next line or two.
        while tail is None and last - at < 2 and last + 1 < len(lines):
            following = lines[last + 1][2]
            if lines[last + 1][0] != page or _read_code(following) or _term(following) or _END_OF_ROWS_RE.match(following):
                break
            last += 1
            text = f"{text} {following}"
            tail = _tail(text)
        if tail is None:
            tail, last = _damaged_tail(code, rest), at
        if tail is None:
            continue
        row = ScannedRow(
            code=code, title=_clean_title(tail["title"]), grade=tail["grade"], credit=tail["credit"], ects=tail["ects"],
            term=term, status=tail["status"], page=page, first_line=index, last_line=lines[last][1],
            proven=tail["proven"],
        )
        if not tail["sure"]:
            row.checks.append("grade")
        below = lines[last + 1][2] if last + 1 < len(lines) else ""
        _flag_code(row, below if below.startswith("(") else f"{row.title} {below}")
        rows.append(row)

    if program is None:
        # e-Devlet: "(Program/Department) : (Computer Sciences And Engineering Pr.) (Entry Type) ..."
        names = (m for _, _, line in lines for m in re.findall(r"\(([^()]+?\bPr\.?)\)", line))
        program = next(filter(None, map(curriculum_registry.resolve_program_code, names)), None)
    return _result(rows, reported_gpa, program)


def _result(rows: list[ScannedRow], reported_gpa: float | None, program: str | None) -> ScannedTranscript:
    """Applies the transcript's own rules: the latest attempt counts, withdrawals and exclusions do not.
    Rows are printed in time order, so "latest" is the lowest one on the page, even if its term was not read."""
    latest: dict[str, ScannedRow] = {}
    for row in rows:
        if row.status != "Excluded":
            latest[row.code] = row
    kept = [
        row for row in rows
        if latest.get(row.code) is row and row.grade != "W"
        and not transcript_parser._PREPARATORY_CODE_RE.match(row.code)
    ]
    graded = [row for row in kept if row.grade in GRADE_POINTS]
    credits = sum(row.credit for row in graded)
    attempts = [TranscriptAttempt(r.code, r.title, r.grade, r.credit, r.ects, r.term, r.status) for r in rows]
    return ScannedTranscript(
        rows=kept,
        gpa=transcript_parser.round_gpa(sum(GRADE_POINTS[r.grade] * r.credit for r in graded), credits) if credits else None,
        reported_gpa=reported_gpa, program=program,
        first_term=transcript_parser._first_undergraduate_term(attempts)[0],
    )
