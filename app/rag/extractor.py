# app/rag/extractor.py
# This file reads your DOCX files and extracts the plain Arabic text from them.
# It is the first step of the ingestion pipeline.
# Output: one .txt file per document saved in data/extracted_text/
# After running this, always open the output files and verify the Arabic is intact.

import os
from docx import Document
from app.flask_app.config import RAW_DOCS_DIR, EXTRACTED_TEXT_DIR
from app.utils.file_utils import write_text_file, ensure_directory
from app.utils.arabic_utils import is_arabic_text


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract all paragraph text from a DOCX file.

    How python-docx works:
    A DOCX file contains a list of paragraphs.
    We iterate through them, take the text of each paragraph,
    strip leading and trailing whitespace, and join them with newlines.
    Empty paragraphs are skipped to avoid files full of blank lines.

    Returns the full extracted text as a single string.
    """
    doc = Document(file_path)

    paragraphs = [
        para.text.strip()
        for para in doc.paragraphs
        if para.text.strip()  # skip empty paragraphs
    ]

    return '\n'.join(paragraphs)


def extract_text(file_path: str) -> str:
    """
    Route to the correct extractor based on file extension.

    Currently supports DOCX and TXT.
    Raises ValueError for unsupported file types.
    """
    ext = os.path.splitext(file_path)[1].lower()

    if ext == '.docx':
        return extract_text_from_docx(file_path)
    elif ext == '.txt':
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def process_all_raw_documents() -> None:
    """
    Extract text from all files in data/raw_documents/.
    Save each result to data/extracted_text/ as a .txt file.

    After running this function, open each .txt file and verify:
    - The Arabic text is intact and readable
    - Paragraph structure is preserved
    - No encoding garbage appears (no ??? or boxes)

    If extraction looks wrong, the cleaning step cannot fix it.
    Do not proceed until extraction output looks correct.
    """
    ensure_directory(EXTRACTED_TEXT_DIR)

    for filename in os.listdir(RAW_DOCS_DIR):
        file_path = os.path.join(RAW_DOCS_DIR, filename)

        # Skip folders, only process files
        if not os.path.isfile(file_path):
            continue

        name_without_ext = os.path.splitext(filename)[0]
        output_path = os.path.join(EXTRACTED_TEXT_DIR, name_without_ext + '.txt')

        text = extract_text(file_path)

        # Validate that we actually got Arabic text
        # If this warning appears, check the file encoding or format
        if not is_arabic_text(text):
            print(f"WARNING: {filename} does not appear to contain Arabic text.")
            print(f"  Check encoding or file format before continuing.")

        write_text_file(output_path, text)
        print(f"Extracted: {filename} → {name_without_ext}.txt "
              f"({len(text)} characters)")