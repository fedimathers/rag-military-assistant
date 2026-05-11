# app/rag/cleaner.py
# Simplified cleaning pipeline for Arabic DOCX documents.
# fix_broken_lines is removed — it caused paragraph merging in this corpus.
# The cleaning now only removes noise and normalizes Arabic text.

import os
import re
from app.utils.arabic_utils import normalize_arabic_text
from app.utils.file_utils import read_text_file, write_text_file, ensure_directory
from app.flask_app.config import EXTRACTED_TEXT_DIR, CLEANED_TEXT_DIR


def remove_repeated_separators(text: str) -> str:
    """
    Remove lines that are purely dashes, dots, or underscores.
    These are formatting artifacts from DOCX export.
    """
    return re.sub(r'\n[-_•\.]{3,}\n', '\n', text)


def remove_extra_blank_lines(text: str) -> str:
    """
    Replace multiple consecutive blank lines with a single blank line.
    Preserves paragraph structure without collapsing it.
    """
    return re.sub(r'\n{3,}', '\n\n', text)


def clean_text(text: str) -> str:
    """
    Full cleaning pipeline.

    Steps:
    1. Remove separator lines
    2. Remove excessive blank lines
    3. Apply Arabic normalization (diacritics, alef, tatweel)
    
    fix_broken_lines is intentionally excluded — it merged
    paragraphs into single lines for this specific corpus.
    """
    text = remove_repeated_separators(text)
    text = remove_extra_blank_lines(text)
    text = normalize_arabic_text(text, apply_teh_marbuta=False)
    return text


def process_all_extracted_texts() -> None:
    """
    Clean all files in data/extracted_text/.
    Save results to data/cleaned_text/.
    """
    ensure_directory(CLEANED_TEXT_DIR)

    for filename in os.listdir(EXTRACTED_TEXT_DIR):
        if not filename.endswith('.txt'):
            continue

        input_path  = os.path.join(EXTRACTED_TEXT_DIR, filename)
        output_path = os.path.join(CLEANED_TEXT_DIR, filename)

        text    = read_text_file(input_path)
        cleaned = clean_text(text)

        write_text_file(output_path, cleaned)

        print(f"Cleaned: {filename} "
              f"({len(text)} → {len(cleaned)} characters)")