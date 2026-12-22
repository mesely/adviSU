from __future__ import annotations

"""
Deterministic parser for a Sabanci University "Academic Records Summary" (transcript) PDF.

The PDF is a rendered HTML table; `pypdf`'s text extraction preserves row order but not always
column spacing -- a course title is sometimes glued directly to the LEVEL token with no space
("Civic Involvement Projects I-NUG"), and long titles wrap onto one or two extra lines before the
LEVEL/GRADE/CREDIT/ECTS/STATUS tail appears. Both are handled by accumulating each term's course
table into one flattened string and matching whole rows with a single regex, rather than parsing
line by line.

The same record can also be downloaded from e-Devlet (YÖK's "Not Döküm Belgesi"). It has another
layout: a Turkish title, the English title in parentheses, then one tail with status, language,
hours, national credit, ECTS and the points glued to the grade ("... 3 6 11.1A-  G"). It is
recognised by its heading and read by ``_yok_attempts``; everything after that is shared.

A third layout is the official "TRANSCRIPT" of Student Resources (signed or stamped, one or two
pages): term headings have a slash ("Fall 2022-2023 / Status: ..."), each course is one line with
an extra QUALITY POINT column, and words are separated by no-break spaces (``_official_attempts``).

Everything here is deterministic text extraction + arithmetic -- no model call, no invented
courses or grades. `parse_transcript` is the single entry point.
"""

import io
import logging
import re
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

from pypdf import PdfReader

logger = logging.getLogger(__name__)

# ---- vocab, straight from the transcript's own "ACADEMIC RECORDS GUIDE" pages ------------------

GRADE_POINTS: dict[str, float] = {
    "A": 4.0, "A-": 3.7, "B+": 3.3, "B": 3.0, "B-": 2.7,
    "C+": 2.3, "C": 2.0, "C-": 1.7, "D+": 1.3, "D": 1.0, "F": 0.0,
}


def round_gpa(points: float, credits: float) -> float:
    """Two decimals, halves up (2.695 -> 2.70). Plain round() goes down when the binary value is below."""
    exact = Decimal(str(round(points, 4))) / Decimal(str(credits))
    return float(exact.quantize(Decimal("0.01"), ROUND_HALF_UP))


# The transcript's full grading vocabulary (letter grades + the non-GPA administrative codes from
# its own "OTHER GRADING CODES" table), shared with modules.mongodb for manual grade-entry
# validation so the two never drift apart.
ALL_GRADES: frozenset[str] = frozenset(
    {*GRADE_POINTS, "IP", "NP", "NA", "SL", "UL", "EL", "S", "I", "P", "T", "U", "W"}
)
# Longest/most-specific alternatives first so the regex alternation cannot short-match
# ("A" before "A-" would swallow the "-" as a separate, unmatched character).
_GRADE_ALTERNATION = "|".join(re.escape(g) for g in sorted(ALL_GRADES, key=len, reverse=True))
_LEVEL_ALTERNATION = "FDY|UG|MA|DR|SP"
_SEASON_RANK = {"Fall": 0, "Spring": 1, "Summer": 2}

_TERM_HEADER_RE = re.compile(r"^(?P<term>(Fall|Spring|Summer)\s+(\d{4})-(\d{4}))\s*Status\s*:")
_ROW_RE = re.compile(
    r"(?P<code>[A-Z]{2,6}\s?\d{3,5}[A-Z]?)\s*"
    r"(?P<title>.+?)\s?"
    rf"(?P<level>{_LEVEL_ALTERNATION})\s+"
    rf"(?P<grade>{_GRADE_ALTERNATION})\s+"
    r"(?P<credit>\d+\.\d{2})\s+"
    r"(?P<ects>\d+\.\d{2})"
    r"(?:\s+(?P<status>Excluded|Repeated))?"
)
_STOP_RE = re.compile(r"^(\*\s*The Term GPA calculation|SABANCI UNIVERSITY ACADEMIC RECORDS GUIDE)")
_NORMALIZE_CODE_RE = re.compile(r"\s+")
# On its own line, or at the end of the term heading ("Fall 2023-2024 Status : ... Program : X").
_PROGRAM_LINE_RE = re.compile(
    r"^(?:(?:Fall|Spring|Summer)\s+\d{4}-\d{4}\s*Status\s*:.*?\s)?Program\s*:\s*(?P<name>.+?)\s*$"
)


def _normalize_code(code: str) -> str:
    return _NORMALIZE_CODE_RE.sub(" ", code.strip()).upper()


def term_sort_key(term: str) -> tuple[int, int]:
    """"Fall 2021-2022" -> (2021, 0); "Spring 2021-2022" -> (2021, 1); "Summer" -> (2021, 2).

    Matches transcript chronological order within one academic year (Fall, then Spring, then
    an optional Summer), so a plain tuple comparison tells which of two attempts is more recent.
    """
    m = re.match(r"(Fall|Spring|Summer)\s+(\d{4})-\d{4}", term)
    if not m:
        return (0, 0)
    return (int(m.group(2)), _SEASON_RANK[m.group(1)])


@dataclass
class TranscriptAttempt:
    course_code: str
    title: str
    grade: str
    credit: float
    ects: float
    term: str
    status: str | None = None  # "Excluded" | "Repeated" | None


@dataclass
class TranscriptCourse:
    course_code: str
    title: str
    grade: str
    su_credits: float
    ects: float
    term: str
    counts_in_gpa: bool


@dataclass
class ParsedTranscript:
    attempts: list[TranscriptAttempt] = field(default_factory=list)
    courses: list[TranscriptCourse] = field(default_factory=list)
    gpa: float | None = None
    total_su_credits: float | None = None
    total_ects: float | None = None
    warnings: list[str] = field(default_factory=list)
    # False for a scan or a photo: the PDF holds pictures and no text to read.
    has_text: bool = True
    # Raw text of the most recent "Program : X (FACULTY)" line in the document, e.g.
    # "Computer Science and Engineering (FENS)". None if no term block was recognised.
    # This is the student's CURRENT major (an internal transfer's earlier terms show the old
    # major first; the transcript's own chronological order makes "last seen" the right pick),
    # not a validated program code -- resolving it to one of our known codes is the caller's job.
    program_hint: str | None = None
    # Term code ("202201") of the first undergraduate semester. ``certain`` is False when the
    # document leaves the entry term open: a preparatory year before it, or transferred courses.
    first_term: str | None = None
    first_term_certain: bool = False


# ---- the e-Devlet / YÖK layout -----------------------------------------------------------------

_YOK_HEADING_RE = re.compile(r"NOT DÖKÜM BELGESİ|YOKTR", re.IGNORECASE)
_YOK_TERM_RE = re.compile(r"^(?P<start>\d{4})-(?P<end>\d{4})\s+(?P<season>Güz|Bahar|Yaz)\s+(?:Dönemi|Okulu)$")
_YOK_SEASONS = {"Güz": "Fall", "Bahar": "Spring", "Yaz": "Summer"}
_YOK_CODE_RE = re.compile(r"^(?:\*\s*)?(?P<code>[A-Z]{2,6} \d{3,5}[A-Z]{0,2})\s+(?P<title>\S.*)$")
_YOK_TAIL_RE = re.compile(
    r"^[A-ZÇĞİÖŞÜ]{1,3}\s+[A-ZÇĞİÖŞÜ][a-zçğıöşü]+\.?\s+\d+\s+\d+\s+"
    r"(?P<credit>\d+(?:[.,]\d+)?)\s+(?P<ects>\d+(?:[.,]\d+)?)\s+"
    rf"(?P<points>\d+(?:[.,]\d+)?)\s?(?P<grade>{_GRADE_ALTERNATION})(?=\s|$)"
)
_YOK_CGPA_RE = re.compile(r"^(\d(?:[.,]\d{1,2})?)\s+\d+\s+\d+\s*TUK:")
#: English-preparation courses: their terms are not undergraduate terms.
_PREPARATORY_CODE_RE = re.compile(r"^(?:ENG 0\d{3}|ELAE \d+)$")


def is_yok_transcript(pages_text: list[str]) -> bool:
    return any(_YOK_HEADING_RE.search(page) for page in pages_text)


def _number(text: str) -> float:
    return float(text.replace(",", "."))


def _yok_attempts(pages_text: list[str]) -> list[TranscriptAttempt]:
    """Rows are a code line, title lines and a tail line, in that order. A code line whose tail
    never comes (a course still in progress) is left out, never paired with the next tail."""
    attempts: list[TranscriptAttempt] = []
    term: str | None = None
    pending: tuple[str, str] | None = None
    for line in (raw.strip() for page in pages_text for raw in page.splitlines()):
        term_match = _YOK_TERM_RE.match(line)
        if term_match:
            term = f"{_YOK_SEASONS[term_match['season']]} {term_match['start']}-{term_match['end']}"
            pending = None
            continue
        if term is None:
            continue
        code_match = _YOK_CODE_RE.match(line)
        if code_match:
            pending = (_normalize_code(code_match["code"]), code_match["title"].strip())
            continue
        tail = _YOK_TAIL_RE.match(line)
        if tail and pending:
            code, title = pending
            attempts.append(TranscriptAttempt(
                course_code=code, title=title, grade=tail["grade"],
                credit=_number(tail["credit"]), ects=_number(tail["ects"]), term=term,
            ))
            pending = None
    return attempts


def _yok_program_hint(pages_text: list[str]) -> str | None:
    joined = " ".join(line.strip() for page in pages_text for line in page.splitlines())
    match = re.search(r"\(Program/Department\)\s*\((?P<name>(?:[^()]|\([^()]*\))+)\)", joined)
    return match["name"].strip() if match else None


def _yok_reported_gpa(pages_text: list[str]) -> float | None:
    """The last cumulative average (GNO) printed at the end of a term."""
    found = [m[1] for page in pages_text for line in page.splitlines() if (m := _YOK_CGPA_RE.match(line.strip()))]
    return _number(found[-1]) if found else None


# ---- the official "TRANSCRIPT" of Student Resources ----------------------------------------------

_OFFICIAL_TERM_RE = re.compile(r"^(?P<term>(?:Fall|Spring|Summer) \d{4}-\d{4}) ?/ ?Status ?:")
_OFFICIAL_ROW_RE = re.compile(
    r"^(?P<code>[A-Z]{2,6} ?\d{3,5}[A-Z]?) (?P<title>.+?) ?"
    rf"(?P<level>{_LEVEL_ALTERNATION}) (?P<grade>{_GRADE_ALTERNATION}) "
    r"(?P<credit>\d+\.\d{2}) (?P<points>\d+\.\d{2}) (?P<ects>\d+\.\d{2})(?: (?P<status>Excluded|Repeated))?"
)
_OFFICIAL_PROGRAM_RE = re.compile(r"^Faculty ?:.*?/ ?Program ?: ?(?P<name>.+)$")
_OFFICIAL_CUMULATIVE_RE = re.compile(r"^Cumulative ?: ?[\d.]+ [\d.]+ (?P<gpa>\d\.\d{2}) (?P<su>[\d.]+) (?P<ects>[\d.]+)")


def _official_lines(pages_text: list[str]) -> list[str]:
    return [" ".join(line.split()) for page in pages_text for line in page.splitlines()]


def is_official_transcript(pages_text: list[str]) -> bool:
    return any(_OFFICIAL_TERM_RE.match(line) for line in _official_lines(pages_text))


def _official_attempts(lines: list[str]) -> list[TranscriptAttempt]:
    """One course per line; a course in progress has no grade yet and does not match."""
    attempts: list[TranscriptAttempt] = []
    term: str | None = None
    for line in lines:
        if heading := _OFFICIAL_TERM_RE.match(line):
            term = heading["term"]
        elif term and (row := _OFFICIAL_ROW_RE.match(line)):
            attempts.append(TranscriptAttempt(
                course_code=_normalize_code(row["code"]), title=row["title"].strip(" -"), grade=row["grade"],
                credit=float(row["credit"]), ects=float(row["ects"]), term=term, status=row["status"],
            ))
    return attempts


def _page_kinds(data: bytes) -> tuple[int, int]:
    """(pages with a font, pages with a picture): tells a scan from text that cannot be extracted."""
    fonts = pictures = 0
    try:
        for page in PdfReader(io.BytesIO(data)).pages:
            resources = page.get("/Resources")
            resources = resources.get_object() if resources is not None else {}
            fonts += bool(resources.get("/Font"))
            pictures += bool(resources.get("/XObject"))
    except Exception:  # only for the log line; the upload is already refused
        pass
    return fonts, pictures


def _extract_pages_text(data: bytes) -> list[str]:
    reader = PdfReader(io.BytesIO(data))
    return [page.extract_text() or "" for page in reader.pages]


def _term_blocks(pages_text: list[str]) -> list[tuple[str, str]]:
    """Flatten the document into (term, accumulated_row_text) blocks.

    Every non-boilerplate line after a term header is appended to that term's buffer (joined with
    spaces so a wrapped title's continuation line rejoins its row). Summary/legend lines never
    match the row regex, so they are harmless to include rather than needing an exact filter.
    """
    blocks: list[tuple[str, str]] = []
    current_term: str | None = None
    buffer: list[str] = []
    stopped = False

    def flush() -> None:
        if current_term is not None and buffer:
            blocks.append((current_term, " ".join(buffer)))

    for page_text in pages_text:
        if stopped:
            break
        for raw_line in page_text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if _STOP_RE.match(line):
                stopped = True
                break
            header_match = _TERM_HEADER_RE.match(line)
            if header_match:
                flush()
                current_term = header_match.group("term")
                buffer = []
                continue
            if current_term is None:
                continue  # preamble (name/student number table) before the first term
            if line == "COURSE CODE COURSE TITLE LEVEL GRADE CREDIT ECTS STATUS":
                continue
            if line.startswith(("Program :", "Standing:", "Dean's List:", "GPA SU Credits")):
                continue
            if line in ("Term *", "Cumulative", "Term"):
                continue
            buffer.append(line)
    flush()
    return blocks


def _latest_program_hint(pages_text: list[str]) -> str | None:
    """Raw text of the most recent "Program : X (FACULTY)" line in the document, e.g.
    "Computer Science and Engineering (FENS)".

    Each term block repeats its own "Program :" line, and terms are printed in chronological
    order, so keeping only the LAST one seen naturally captures the student's current major even
    after an internal transfer (an earlier "Program :" line is a past major, not the current one).
    Scanning stops at the same boilerplate boundary as ``_term_blocks`` so the grading-guide pages
    (which never contain a "Program :" line anyway) are never considered.
    """
    latest: str | None = None
    for page_text in pages_text:
        stopped = False
        for raw_line in page_text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if _STOP_RE.match(line):
                stopped = True
                break
            program_match = _PROGRAM_LINE_RE.match(line)
            if program_match:
                latest = program_match.group("name")
        if stopped:
            break
    return latest


def _parse_attempts(blocks: list[tuple[str, str]]) -> list[TranscriptAttempt]:
    attempts: list[TranscriptAttempt] = []
    for term, text in blocks:
        for m in _ROW_RE.finditer(text):
            title = re.sub(r"\s+", " ", m.group("title")).strip(" -")
            attempts.append(TranscriptAttempt(
                course_code=_normalize_code(m.group("code")),
                title=title,
                grade=m.group("grade"),
                credit=float(m.group("credit")),
                ects=float(m.group("ects")),
                term=term,
                status=m.group("status"),
            ))
    return attempts


def _cumulative_gpa_from_summary(pages_text: list[str]) -> float | None:
    joined = " ".join(pages_text)
    m = re.search(r"CGPA\s*\*\*\s*[\r\n]?\s*[\d.]+\s+[\d.]+\s+([\d.]+)", joined)
    if m:
        try:
            return float(m.group(1))
        except ValueError:
            return None
    return None


def _totals_from_summary(pages_text: list[str]) -> tuple[float | None, float | None]:
    joined = " ".join(pages_text)
    m = re.search(r"Total Earned SU Credits.*?Total Earned ECTS.*?CGPA.*?([\d.]+)\s+([\d.]+)\s+([\d.]+)", joined, re.DOTALL)
    if m:
        try:
            return float(m.group(1)), float(m.group(2))
        except ValueError:
            return None, None
    return None, None


def _build_result(attempts: list[TranscriptAttempt]) -> ParsedTranscript:
    """Attempts -> de-duplicated completed courses + credit-weighted GPA.

    De-duplication keeps only the most recent (by term) non-"Excluded" attempt per course code --
    matching the transcript's own "only the latest grade received is included" rule -- and drops a
    course entirely if that latest attempt is a Withdrawal (never completed). Shared by
    ``parse_transcript`` and the unit tests so the two can never drift apart.
    """
    result = ParsedTranscript(attempts=attempts)
    if not attempts:
        result.warnings.append("No course rows were recognised in this PDF.")
        return result

    latest_by_code: dict[str, TranscriptAttempt] = {}
    for attempt in attempts:
        if attempt.status == "Excluded":
            continue
        existing = latest_by_code.get(attempt.course_code)
        if existing is None or term_sort_key(attempt.term) >= term_sort_key(existing.term):
            latest_by_code[attempt.course_code] = attempt

    for code, attempt in sorted(latest_by_code.items()):
        if attempt.grade == "W":
            continue  # withdrawn and never retaken -> not completed
        result.courses.append(TranscriptCourse(
            course_code=code,
            title=attempt.title,
            grade=attempt.grade,
            su_credits=attempt.credit,
            ects=attempt.ects,
            term=attempt.term,
            counts_in_gpa=attempt.grade in GRADE_POINTS,
        ))

    gpa_courses = [c for c in result.courses if c.counts_in_gpa]
    if gpa_courses:
        total_points = sum(GRADE_POINTS[c.grade] * c.su_credits for c in gpa_courses)
        total_credit = sum(c.su_credits for c in gpa_courses)
        result.gpa = round(total_points / total_credit, 2) if total_credit else None

    return result


def _first_undergraduate_term(attempts: list[TranscriptAttempt]) -> tuple[str | None, bool]:
    regular = [
        a for a in attempts
        if not _PREPARATORY_CODE_RE.match(a.course_code) and not a.course_code.startswith("CIP ")
    ]
    if not regular:
        return None, False
    first = min((a.term for a in regular), key=term_sort_key)
    year, season = term_sort_key(first)
    certain = not any(a.grade == "T" for a in attempts) and all(
        term_sort_key(a.term) >= (year, season) for a in attempts
    )
    return f"{year}{season + 1:02d}", certain


def parse_transcript_text(pages_text: list[str]) -> ParsedTranscript:
    """Same pipeline as ``parse_transcript``, from already-extracted page text. Exists so tests
    (and any caller that already has text, e.g. from a different extraction backend) never need
    to construct or store a PDF file."""
    if is_yok_transcript(pages_text):
        attempts = _yok_attempts(pages_text)
        result = _build_result(attempts)
        result.program_hint = _yok_program_hint(pages_text)
        reported_gpa = _yok_reported_gpa(pages_text)
        # Preparatory English carries no degree credit and is in no catalogue.
        result.courses = [c for c in result.courses if not _PREPARATORY_CODE_RE.match(c.course_code)]
    elif is_official_transcript(pages_text):
        lines = _official_lines(pages_text)
        attempts = _official_attempts(lines)
        result = _build_result(attempts)
        programs = [m["name"] for line in lines if (m := _OFFICIAL_PROGRAM_RE.match(line))]
        result.program_hint = programs[-1] if programs else None
        cumulative = [m for line in lines if (m := _OFFICIAL_CUMULATIVE_RE.match(line))]
        reported_gpa = float(cumulative[-1]["gpa"]) if cumulative else None
        if cumulative:
            result.total_su_credits, result.total_ects = float(cumulative[-1]["su"]), float(cumulative[-1]["ects"])
        result.courses = [c for c in result.courses if not _PREPARATORY_CODE_RE.match(c.course_code)]
    else:
        attempts = _parse_attempts(_term_blocks(pages_text))
        result = _build_result(attempts)
        result.program_hint = _latest_program_hint(pages_text)
        result.total_su_credits, result.total_ects = _totals_from_summary(pages_text)
        reported_gpa = _cumulative_gpa_from_summary(pages_text)
    result.first_term, result.first_term_certain = _first_undergraduate_term(attempts)
    if reported_gpa is not None and result.gpa is not None and abs(reported_gpa - result.gpa) > 0.02:
        result.warnings.append(
            f"Computed GPA {result.gpa} does not match the transcript's reported CGPA {reported_gpa}."
        )
    return result


def parse_transcript(data: bytes) -> ParsedTranscript:
    """Parse a Sabanci "Academic Records Summary" PDF into attempts + de-duplicated courses."""
    pages_text = _extract_pages_text(data)
    result = parse_transcript_text(pages_text)
    result.has_text = any(page.strip() for page in pages_text)
    if not result.courses:
        # Enough to recognise a new layout later; never a line of the student's document.
        logger.warning(
            "transcript without courses: pages=%s characters=%s pages_with_fonts=%s pages_with_pictures=%s",
            len(pages_text), sum(map(len, pages_text)), *_page_kinds(data),
        )
    return result
