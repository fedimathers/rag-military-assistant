"""Generic text helpers used by retrieval and evaluation.

Arabic-specific character normalization stays in arabic_utils.py. This module
adds lightweight search helpers that work on normalized text.
"""

import re

from app.utils.arabic_utils import normalize_arabic_text


TOKEN_PATTERN = re.compile(r"[\u0600-\u06FF\w]+", re.UNICODE)


def normalize_for_search(text: str) -> str:
    """Normalize text before keyword checks or lexical overlap scoring."""
    return normalize_arabic_text(text or "", apply_teh_marbuta=False).lower()


def tokenize_for_search(text: str) -> list[str]:
    """Return normalized Arabic/Latin/digit tokens."""
    normalized = normalize_for_search(text)
    return TOKEN_PATTERN.findall(normalized)


def token_overlap_score(query: str, text: str) -> float:
    """
    Compute a small lexical overlap signal between query and candidate text.

    The score is intentionally simple and bounded to 0..1. It is used only as
    a reranking signal after vector search, not as a replacement for embeddings.
    """
    query_tokens = set(tokenize_for_search(query))
    if not query_tokens:
        return 0.0

    text_tokens = set(tokenize_for_search(text))
    if not text_tokens:
        return 0.0

    return len(query_tokens & text_tokens) / len(query_tokens)


def contains_any(text: str, keywords: list[str]) -> bool:
    """Return True when normalized text contains any normalized keyword."""
    normalized = normalize_for_search(text)
    return any(normalize_for_search(keyword) in normalized for keyword in keywords)
