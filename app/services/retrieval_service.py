# app/services/retrieval_service.py
# This file decides what kind of information the question needs,
# builds the right filters, and returns the most relevant chunks.

from app.rag.vector_store import similarity_search
from app.utils.constants import (
    CAMPAIGN_SPECIFIC,
    CAMPAIGN_SPECIFIC_KEYWORDS,
    DEFAULT_TOP_K,
    SIMILARITY_THRESHOLD,
)
from app.utils.text_utils import normalize_for_search, token_overlap_score

INSTITUTION_KEYWORDS = {
    "military_academy": [
        "الأكاديمية العسكرية",
        "الاكاديمية العسكرية",
        "اكاديمية عسكرية",
        "الأكاديمية بفندق الجديد",
        "فندق الجديد",
    ],
    "naval_academy": [
        "الأكاديمية البحرية",
        "الاكاديمية البحرية",
        "اكاديمية بحرية",
        "منزل بورقيبة",
        "بحرية",
    ],
    "air_force_school": [
        "مدرسة الطيران",
        "مدرسة الطيران ببرج العامري",
        "برج العامري",
        "طيران",
    ],
    "military_health_school": [
        "مدرسة الصحة",
        "مدرسة الصحة العسكرية",
        "صحة عسكرية",
        "باب سعدون",
    ],
}


def _contains_keyword(text: str, keyword: str) -> bool:
    return normalize_for_search(keyword) in normalize_for_search(text)


def detect_institution(question: str) -> str | None:
    for institution, keywords in INSTITUTION_KEYWORDS.items():
        for kw in keywords:
            if _contains_keyword(question, kw):
                return institution
    return None


def detect_temporal_need(question: str) -> bool:
    return any(_contains_keyword(question, kw) for kw in CAMPAIGN_SPECIFIC_KEYWORDS)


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


def _build_query_strategies(question: str) -> list[dict | None]:
    """
    Build ordered Chroma filters for a question.

    Institution-specific campaign questions often need both the institution
    document and the general recruitment guide. We query both before falling
    back to a broad search.
    """
    institution = detect_institution(question)
    is_temporal = detect_temporal_need(question)
    strategies: list[dict | None] = []

    def add_once(filters: dict | None) -> None:
        if filters not in strategies:
            strategies.append(filters)

    if institution and is_temporal:
        add_once({
            "$and": [
                {"institution": {"$eq": institution}},
                {"stability": {"$eq": CAMPAIGN_SPECIFIC}},
            ]
        })
        add_once({
            "$and": [
                {"institution": {"$eq": "general"}},
                {"stability": {"$eq": CAMPAIGN_SPECIFIC}},
            ]
        })
        add_once({"institution": {"$eq": institution}})
    elif institution:
        add_once({"institution": {"$eq": institution}})
        add_once({"institution": {"$eq": "general"}})
    elif is_temporal:
        add_once({"stability": {"$eq": CAMPAIGN_SPECIFIC}})

    add_once(None)
    return strategies


def _rerank_chunks(question: str, chunks: list[dict]) -> list[dict]:
    institution = detect_institution(question)
    is_temporal = detect_temporal_need(question)
    reranked = []

    for chunk in chunks:
        meta = chunk.get("metadata", {})
        lexical = token_overlap_score(
            question,
            f"{meta.get('section_title', '')}\n{chunk.get('text', '')}",
        )
        institution_bonus = (
            0.08 if institution and meta.get("institution") == institution else 0.0
        )
        general_bonus = (
            0.04
            if institution and is_temporal and meta.get("institution") == "general"
            else 0.0
        )
        temporal_bonus = (
            0.05
            if is_temporal and meta.get("stability") == CAMPAIGN_SPECIFIC
            else 0.0
        )

        rerank_score = (
            chunk.get("similarity_score", 0.0)
            + (lexical * 0.12)
            + institution_bonus
            + general_bonus
            + temporal_bonus
        )
        enriched = {**chunk, "rerank_score": rerank_score}
        reranked.append(enriched)

    return sorted(reranked, key=lambda c: c["rerank_score"], reverse=True)


def _dedupe_chunks(chunks: list[dict]) -> list[dict]:
    seen = set()
    unique = []
    for chunk in chunks:
        chunk_id = chunk.get("chunk_id")
        if chunk_id in seen:
            continue
        seen.add(chunk_id)
        unique.append(chunk)
    return unique


def retrieve_relevant_chunks(question: str,
                              top_k: int = DEFAULT_TOP_K) -> list[dict]:
    """
    Retrieve the most relevant chunks for a question.
    
    Step 1: Try searching with institution/temporal filters first (specific)
    Step 2: If no good results, search without filters (broader)
    Step 3: Filter by similarity threshold to ensure quality
    
    Args:
        question: The user's question
        top_k: Number of chunks to retrieve (default 5)
    
    Returns:
        List of relevant chunks sorted by similarity score
    """
    candidate_top_k = max(top_k * 2, top_k)
    candidates = []

    for filters in _build_query_strategies(question):
        print(f"\n🔎 Searching with filters: {filters}", flush=True)
        try:
            candidates.extend(
                similarity_search(question, top_k=candidate_top_k, filters=filters)
            )
        except Exception as exc:
            print(f"⚠️  Search failed for filters {filters}: {exc}", flush=True)

    candidates = _dedupe_chunks(candidates)
    candidates = [
        c for c in candidates
        if c.get("similarity_score", 0.0) >= SIMILARITY_THRESHOLD
    ]
    chunks = _rerank_chunks(question, candidates)[:top_k]

    print(
        f"✅ Retrieved {len(chunks)} chunks above threshold "
        f"({SIMILARITY_THRESHOLD:.1%})",
        flush=True,
    )
    return chunks
