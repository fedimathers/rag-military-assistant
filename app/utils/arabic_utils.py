# app/utils/arabic_utils.py
# This file handles all Arabic-specific text processing.
# Arabic has unique normalization needs that standard libraries do not handle.
# Every function here must be applied consistently to BOTH document text
# during ingestion AND query text during retrieval.
# If you normalize one but not the other, the same word produces different
# vectors and retrieval quality degrades significantly.

import re

def remove_diacritics(text: str) -> str:
    """
    Remove Arabic diacritical marks (harakat / tashkeel).

    What are diacritics?
    Small marks written above or below Arabic letters to indicate
    short vowels. Example: كَتَبَ (with diacritics) vs كتب (without).

    Why remove them?
    The same word may appear with or without diacritics across documents.
    Without removal, the embedding model treats them as different words,
    weakening similarity matching between query and document chunks.

    Unicode range 0x064B to 0x065F covers all standard harakat.
    Safe to always apply.
    """
    return re.sub(r'[\u064B-\u065F]', '', text)


def normalize_alef(text: str) -> str:
    """
    Normalize Arabic Alef variants to plain Alef (ا).

    The letters أ إ آ are the same letter with different pronunciation
    markers. Documents may use any variant of the same word.

    Example: أكاديمية and اكاديمية should produce the same embedding.
    Without this, they produce different vectors.

    Safe to always apply.
    """
    return re.sub(r'[أإآ]', 'ا', text)


def remove_tatweel(text: str) -> str:
    """
    Remove Arabic tatweel / kashida (ـ).

    Tatweel is a horizontal stretching character used purely for
    visual formatting. Example: مرحبـــا vs مرحبا (same word).
    It adds no meaning and hurts tokenization.

    Safe to always apply.
    """
    return text.replace('\u0640', '')


def normalize_teh_marbuta(text: str) -> str:
    """
    Normalize Teh Marbuta (ة) to Heh (ه).

    NOT applied by default — must be explicitly enabled.

    Why it is optional:
    This normalization can improve recall by treating أكاديمية and
    أكاديميه as the same token, but depending on the embedding model
    it can also introduce mismatches.

    How to test it:
    1. Run the full evaluation with apply_teh_marbuta=False (default)
    2. Record the results
    3. Run again with apply_teh_marbuta=True
    4. Compare — enable permanently only if results improve
    This comparison will be documented in Chapter 7.
    """
    return text.replace('ة', 'ه')


def normalize_arabic_text(text: str,
                           apply_teh_marbuta: bool = False) -> str:
    """
    Full Arabic normalization pipeline.

    Always applied in this order:
    1. Remove diacritics
    2. Normalize Alef variants
    3. Remove tatweel
    4. Collapse multiple whitespace characters into one

    Optional (off by default):
    5. Teh marbuta normalization

    CRITICAL: This function must be called in exactly two places:
    - cleaner.py  → when processing document text during ingestion
    - embedder.py → when embedding user queries during retrieval

    Parameters:
        text              → the Arabic text to normalize
        apply_teh_marbuta → set to True only for evaluation testing
    """
    text = remove_diacritics(text)
    text = normalize_alef(text)
    text = remove_tatweel(text)

    if apply_teh_marbuta:
        text = normalize_teh_marbuta(text)

    # Collapse multiple spaces and newlines into a single space
    # Collapse multiple spaces but preserve newlines
    text = re.sub(r'[^\S\n]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = text.strip()

    return text


def detect_arabic_section(text: str, markers: list) -> str | None:
    """
    Check if a line of text matches a known Arabic section marker.

    Used by the chunker to detect where one section ends and another
    begins in your documents.

    How it works:
    For each marker in the list (defined in constants.py), check if
    that marker appears anywhere in the line.
    Returns the first matched marker string, or None if no match.
    """
    for marker in markers:
        if marker in text:
            return marker
    return None


def is_arabic_text(text: str) -> bool:
    """
    Check whether a piece of text is predominantly Arabic.

    Used after extraction to validate that the extractor produced
    Arabic content and not garbage encoding.

    How it works:
    Arabic Unicode characters are in range 0x0600 to 0x06FF.
    If more than 50% of non-space characters fall in this range,
    the text is considered Arabic.
    """
    arabic_chars = len(re.findall(r'[\u0600-\u06FF]', text))
    total_chars  = len(text.replace(' ', ''))

    if total_chars == 0:
        return False

    return (arabic_chars / total_chars) > 0.5