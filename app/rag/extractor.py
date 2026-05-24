# app/rag/extractor.py
# This file reads your DOCX files and extracts the plain Arabic text from them.
# It is the first step of the ingestion pipeline.
# Output: one .txt file per document saved in data/extracted_text/
# After running this, always open the output files and verify the Arabic is intact.

import os
from docx import Document
from docx.document import Document as DocxDocument
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph
from app.flask_app.config import RAW_DOCS_DIR, EXTRACTED_TEXT_DIR
from app.utils.file_utils import write_text_file, ensure_directory
from app.utils.arabic_utils import is_arabic_text


def iter_docx_blocks(document: DocxDocument):
    """Yield paragraphs and tables in the order they appear in the DOCX."""
    for child in document.element.body.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, document)
        elif isinstance(child, CT_Tbl):
            yield Table(child, document)


def extract_table_text(table: Table) -> str:
    """Convert one DOCX table into readable pipe-separated rows."""
    rows = []
    for row in table.rows:
        cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
        if cells:
            rows.append(" | ".join(cells))
    return "\n".join(rows)


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract paragraph and table text from a DOCX file.

    How python-docx works:
    A DOCX file contains ordered paragraph and table blocks. We preserve that
    order, because admission conditions, specialties, and scores may appear in
    tables near the paragraph that explains them.

    Returns the full extracted text as a single string.
    """
    doc = Document(file_path)
    blocks = []

    for block in iter_docx_blocks(doc):
        if isinstance(block, Paragraph):
            text = block.text.strip()
        else:
            text = extract_table_text(block).strip()

        if text:
            blocks.append(text)

    return '\n'.join(blocks)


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
        if filename.startswith('~$'):
            continue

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
