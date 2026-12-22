"""What: lets the chosen model rephrase the opening sentence of a computed answer, nothing else.
Used by: main.py for question-tree answers.
Notes: tables, numbers and course lists never pass through the model. A rewrite is used only when every
figure, course code and direction word of the computed sentence is still there and nothing was added;
otherwise the computed sentence is shown as it is.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable

from modules.question_tree import fold

PROMPT_VERSION = "lead_v2"
TIMEOUT_SECONDS = 4.0

# The student's question is left out on purpose: a small model repeats it or answers in the first person.
_PROMPT = {
    "tr": (
        "Aşağıdaki CÜMLE bir öğrenciye söyleniyor. Aynı bilgiyi daha doğal ve samimi bir dille, yine "
        "ikinci tekil kişiyle (\"alırsan\", \"olursun\" gibi) yaz.\n"
        "Kurallar: Sayıları, ders kodlarını, notları ve dönemleri aynen ve aynı sırada koru. ** işaretlerini koru. "
        "Yeni bilgi, tavsiye ya da soru ekleme. Yalnız yeni cümleyi yaz.\n\n"
        "ÖRNEK CÜMLE: Toplam **12 SU** ediyor. Hepsini geçersen mezuniyete 40 yerine **28 SU** kalır.\n"
        "ÖRNEK YENİ CÜMLE: Bu dersler toplam **12 SU** ediyor; hepsini geçersen mezuniyete 40 değil **28 SU** kalır.\n\n"
        "CÜMLE: {lead}\nYENİ CÜMLE:"
    ),
    "en": (
        "The SENTENCE below is said to a student. Say the same thing in a more natural, friendly way, still "
        "addressing the student as \"you\".\n"
        "Rules: keep every number, course code, grade and term exactly, in the same order. Keep the ** marks. "
        "Add no new information, advice or question. Write only the new sentence.\n\n"
        "EXAMPLE SENTENCE: It adds up to **12 SU**. If you pass them all, **28 SU** remain instead of 40.\n"
        "EXAMPLE NEW SENTENCE: These add up to **12 SU**; pass them all and **28 SU** remain instead of 40.\n\n"
        "SENTENCE: {lead}\nNEW SENTENCE:"
    ),
}

_FIGURE = re.compile(r"\b[A-Z]{2,5} \d{3,5}[A-Z]?\b|(?<![\w.])[+\-−]?\d+(?:[.,]\d+)?|(?<![\w'])[A-DF][+-]?(?![\w'+-])")
#: Words that carry the direction of a statement; losing or adding one can reverse the meaning.
_POLARITY = (
    r"degil", r"\w+m[ae]z\b", r"\w+m[iu]yor\w*", r"yok\b", r"yuksel", r"dus[eu]", r"uza", r"uzuyor", r"kisal", r"degis",
    r"en fazla", r"en az", r"beklem", r"zorunlu", r"secmeli", r"zaten", r"\bnot\b|n't\b|cannot", r"\bno\b", r"\bnone\b", r"rise",
    r"drop", r"longer", r"shorter", r"at most", r"at least", r"required", r"already", r"out of reach",
)
_WORD = re.compile(r"[a-z]{4,}")
_CONDITION = re.compile(r"\b\w+(?:sa|se|san|sen)\b|\bif\b")
#: The advisor speaks to one student: "alırsam", "biliyorum", "alırsanız" are the wrong person.
_WRONG_PERSON = re.compile(r"\b\w{2,}(?:sam|sem|sim|yorum|yoruz|siniz|sunuz|saniz|seniz|miyim|meliyim|maliyim)\b|\b(?:benim|my|our)\b")


@dataclass(frozen=True)
class Lead:
    text: str
    by_model: bool
    #: "accepted" | "rejected" | "unavailable" | "off"
    status: str
    telemetry: dict[str, Any] | None = None


def figures(text: str) -> list[str]:
    return [f.replace("−", "-").replace(",", ".") for f in _FIGURE.findall(text)]


def is_faithful(lead: str, rewrite: str) -> bool:
    """Same figures in the same order, same direction words, no new content."""
    if not rewrite or "\n" in rewrite.strip() or len(rewrite) > 1.5 * len(lead) + 40 or re.search(r"[?\"“”]", rewrite):
        return False
    if figures(lead) != figures(rewrite) or rewrite.count("**") != lead.count("**"):
        return False
    before, after = fold(lead), fold(rewrite)
    if any(bool(re.search(p, before)) != bool(re.search(p, after)) for p in _POLARITY):
        return False
    # What each sentence says stands in its last word: "buldum" must not become "bulursan" or "al".
    kept = set(re.findall(r"[a-z0-9]+", after))
    if any(words and words[-1] not in kept for words in (re.findall(r"[a-z0-9]+", part) for part in re.split(r"[.;:] ", before))):
        return False
    if len(_CONDITION.findall(before)) != len(_CONDITION.findall(after)):
        return False
    if set(_WRONG_PERSON.findall(after)) - set(_WRONG_PERSON.findall(before)):
        return False
    old, new = ({w[:5] for w in _WORD.findall(t)} for t in (before, after))
    return len(old & new) >= 0.6 * len(old) and len(new - old) <= max(2, 0.35 * len(old))


def write(lead: str, language: str, invoke: Callable[[str], Any]) -> Lead:
    """Ask the model once; any doubt or failure keeps the computed sentence."""
    prompt = _PROMPT[language if language in _PROMPT else "tr"].format(lead=lead)
    try:
        message = invoke(prompt)
    except Exception:  # the answer is already complete without the model
        return Lead(lead, False, "unavailable")
    telemetry = (getattr(message, "response_metadata", None) or {}).get("provider_telemetry")
    text = str(getattr(message, "content", message) or "").strip().strip('"').strip()
    if is_faithful(lead, text):
        return Lead(text, True, "accepted", telemetry)
    return Lead(lead, False, "rejected", telemetry)
