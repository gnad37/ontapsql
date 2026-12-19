"""Registry of all 6 UIT-format SQL practice exams."""

from .qlkb_exams import EXAMS_QLKB
from .qlpt_exams import EXAMS_QLPT
from .qlsc_exams import EXAMS_QLSC

ALL_EXAMS = EXAMS_QLPT + EXAMS_QLKB + EXAMS_QLSC
EXAMS_BY_ID = {exam["id"]: exam for exam in ALL_EXAMS}


def get_exam(exam_id: str) -> dict | None:
    return EXAMS_BY_ID.get(exam_id)


def get_question(exam_id: str, question_id: str) -> dict | None:
    exam = get_exam(exam_id)
    if not exam:
        return None
    for q in exam["questions"]:
        if q["id"] == question_id:
            return q
    return None
