# app/services/answer_status_service.py
# Classifies every answer as complete, partial, or failed.
# Backend rules are used — not the LLM — for deterministic results.

from app.utils.constants import (STATUS_COMPLETE, STATUS_PARTIAL,
                                   STATUS_FAILED, SIMILARITY_THRESHOLD,
                                   HIGH_CONFIDENCE_THRESHOLD,
                                   OUT_OF_SCOPE_KEYWORDS)

def is_out_of_scope(question: str) -> bool:
    return any(kw in question for kw in OUT_OF_SCOPE_KEYWORDS)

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

def classify_answer(question: str,
                     answer: str,
                     retrieved_chunks: list[dict]) -> str:
    if is_out_of_scope(question):
        return STATUS_FAILED
    if not has_sufficient_evidence(retrieved_chunks):
        return STATUS_FAILED
    if is_partial_answer(retrieved_chunks):
        return STATUS_PARTIAL
    return STATUS_COMPLETE