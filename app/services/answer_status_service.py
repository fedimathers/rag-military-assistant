# app/services/answer_status_service.py
# Classifies every answer as complete, partial, or failed.
# Backend rules are used — not the LLM — for deterministic results.

from app.utils.constants import (STATUS_COMPLETE, STATUS_PARTIAL,
                                   STATUS_FAILED, SIMILARITY_THRESHOLD,
                                   HIGH_CONFIDENCE_THRESHOLD,
                                   OUT_OF_SCOPE_KEYWORDS)
from app.utils.text_utils import contains_any

GENERATION_FAILURE_MARKERS = [
    "خطأ في الاتصال",
    "انتهت مهلة الاتصال",
    "لم يتمكن النظام من توليد إجابة",
]

def is_out_of_scope(question: str) -> bool:
    return contains_any(question, OUT_OF_SCOPE_KEYWORDS)

def has_sufficient_evidence(chunks: list[dict]) -> bool:
    if not chunks:
        return False
    return any(c['similarity_score'] >= SIMILARITY_THRESHOLD for c in chunks)

def is_partial_answer(chunks: list[dict]) -> bool:
    if not chunks:
        return False
    scores   = [c['similarity_score'] for c in chunks]
    avg      = sum(scores) / len(scores)
    has_some = any(s >= SIMILARITY_THRESHOLD for s in scores)
    return has_some and avg < HIGH_CONFIDENCE_THRESHOLD


def is_generation_failure(answer: str) -> bool:
    return any(marker in answer for marker in GENERATION_FAILURE_MARKERS)


def classify_answer(question: str,
                     answer: str,
                     retrieved_chunks: list[dict]) -> str:
    if is_out_of_scope(question):
        return STATUS_FAILED
    if not has_sufficient_evidence(retrieved_chunks):
        return STATUS_FAILED
    if answer and is_generation_failure(answer):
        return STATUS_FAILED
    if is_partial_answer(retrieved_chunks):
        return STATUS_PARTIAL
    return STATUS_COMPLETE
