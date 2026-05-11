# app/services/retrieval_service.py
# This file decides what kind of information the question needs,
# builds the right filters, and returns the most relevant chunks.

from app.rag.vector_store import similarity_search
from app.utils.constants import (SIMILARITY_THRESHOLD, DEFAULT_TOP_K,
                                   CAMPAIGN_SPECIFIC, CAMPAIGN_SPECIFIC_KEYWORDS)

INSTITUTION_KEYWORDS = {
    "military_academy":    ["الاكاديمية العسكرية", "اكاديمية عسكرية", "فندق الجديد"],
    "naval_academy":       ["الاكاديمية البحرية", "اكاديمية بحرية", "منزل بورقيبة", "بحرية"],
    "air_force_school":    ["مدرسة الطيران", "برج العامري", "طيران"],
    "military_health_school": ["مدرسة الصحة", "صحة عسكرية", "باب سعدون"],
}

def detect_institution(question: str) -> str | None:
    for institution, keywords in INSTITUTION_KEYWORDS.items():
        for kw in keywords:
            if kw in question:
                return institution
    return None

def detect_temporal_need(question: str) -> bool:
    return any(kw in question for kw in CAMPAIGN_SPECIFIC_KEYWORDS)

def build_filters(question: str) -> dict | None:
    institution = detect_institution(question)
    is_temporal = detect_temporal_need(question)
    conditions  = []
    if institution:
        conditions.append({"institution": {"$eq": institution}})
    if is_temporal:
        conditions.append({"stability": {"$eq": CAMPAIGN_SPECIFIC}})
    if len(conditions) == 2:
        return {"$and": conditions}
    elif len(conditions) == 1:
        return conditions[0]
    return None

def retrieve_relevant_chunks(question: str,
                              top_k: int = DEFAULT_TOP_K) -> list[dict]:
    filters = build_filters(question)
    chunks  = similarity_search(question, top_k=top_k, filters=filters)
    sufficient = any(c['similarity_score'] >= SIMILARITY_THRESHOLD for c in chunks)
    if not sufficient and filters is not None:
        chunks = similarity_search(question, top_k=top_k, filters=None)
    chunks = [c for c in chunks if c['similarity_score'] >= SIMILARITY_THRESHOLD]
    return chunks