# app/rag/chunker.py
# This is the most critical file in the ingestion pipeline.
# It splits each cleaned document into small chunks that can be
# embedded and searched individually.
# Bad chunking destroys retrieval quality regardless of how good
# the embedding model is — spend real time verifying the output.
# Output: one .jsonl file per document saved in data/chunks/
# JSONL = JSON Lines = one JSON object per line, easy to read line by line.

import json
import os
from app.utils.constants import (
    ARABIC_SECTION_MARKERS, STABLE, CAMPAIGN_SPECIFIC, MIXED,
    CAMPAIGN_SPECIFIC_KEYWORDS, STABLE_KEYWORDS
)
from app.utils.arabic_utils import detect_arabic_section
from app.utils.text_utils import contains_any
from app.flask_app.config import (CLEANED_TEXT_DIR, CHUNKS_DIR,
                                   CHUNK_SIZE, CHUNK_OVERLAP)
from app.utils.file_utils import ensure_directory, read_text_file
from app.rag.metadata_manager import load_document_metadata, build_chunk_metadata


def assign_chunk_stability(section_title: str, chunk_text: str) -> str:
    """
    Determine whether a chunk is stable or campaign-specific.

    Why this matters:
    Documents are tagged as 'mixed' at document level because they contain
    both stable and campaign-specific information. But retrieval happens
    at chunk level. If chunks only inherit 'mixed', the retrieval filter
    cannot distinguish a chunk about admission conditions from a chunk
    about the academy's history.

    This function gives each chunk its own precise stability tag
    based on what that chunk actually contains.

    Logic (in priority order):
    1. Check section title against campaign-specific keywords — strongest signal
    2. Check section title against stable keywords
    3. Count keyword signals in the chunk text itself
    4. If still unclear, return MIXED as fallback
    """

    # Priority 1: section title is the strongest signal
    if contains_any(section_title, CAMPAIGN_SPECIFIC_KEYWORDS):
        return CAMPAIGN_SPECIFIC

    if contains_any(section_title, STABLE_KEYWORDS):
        return STABLE

    # Priority 2: count keyword signals in the chunk text
    campaign_signals = sum(
        1 for kw in CAMPAIGN_SPECIFIC_KEYWORDS if contains_any(chunk_text, [kw])
    )
    stable_signals = sum(
        1 for kw in STABLE_KEYWORDS if contains_any(chunk_text, [kw])
    )

    if campaign_signals > stable_signals:
        return CAMPAIGN_SPECIFIC
    elif stable_signals > campaign_signals:
        return STABLE
    else:
        # Cannot determine from content — use MIXED as fallback
        return MIXED


def split_into_sections(text: str) -> list[dict]:
    """
    Split document text into sections using known Arabic section markers.

    Your documents follow a consistent structure:
    - بطاقة تعريف سريعة  (identification card)
    - نبذة وتعريف         (overview)
    - مسارات التكوين      (training programmes)
    - بنية التكوين        (training structure)
    - شروط الانتداب       (admission conditions)
    - الاختصاصات          (specialisations)
    - الجهات المستفيدة    (beneficiary bodies)

    How it works:
    We scan line by line. When a line contains a known section marker,
    we save the current section and start a new one.

    Fallback:
    If no markers are found at all, the entire text becomes one section.
    This prevents the chunker from producing empty output.
    """
    sections      = []
    current_title = "general"
    current_lines = []

    for line in text.split('\n'):
        matched = detect_arabic_section(line, ARABIC_SECTION_MARKERS)

        if matched:
            # Save the section we were building
            if current_lines:
                sections.append({
                    "title": current_title,
                    "text":  '\n'.join(current_lines).strip()
                })
            # Start a new section
            current_title = matched
            current_lines = []
        else:
            current_lines.append(line)

    # Save the last section
    if current_lines:
        sections.append({
            "title": current_title,
            "text":  '\n'.join(current_lines).strip()
        })

    # Fallback: if no markers were found, treat entire text as one section
    if not sections:
        sections.append({"title": "general", "text": text.strip()})

    return sections


def split_long_section(section_text: str,
                        chunk_size: int = CHUNK_SIZE,
                        overlap: int    = CHUNK_OVERLAP) -> list[str]:
    """
    Split a section that is too long into overlapping sub-chunks.

    Why overlap?
    A sentence at the boundary of two chunks might be cut in half.
    Overlap repeats the last few characters of one chunk at the start
    of the next, so boundary sentences appear completely in at least
    one chunk.

    Critical rule for your project:
    Never split in the middle of a bullet point or admission condition.
    We split at paragraph boundaries (newlines) whenever possible,
    not at arbitrary character positions.
    """
    # If the section is short enough, return it as a single chunk
    if len(section_text) <= chunk_size:
        return [section_text]

    paragraphs    = [p.strip() for p in section_text.split('\n') if p.strip()]
    chunks        = []
    current_chunk = ''

    for para in paragraphs:
        if len(current_chunk) + len(para) + 1 <= chunk_size:
            # Paragraph fits in the current chunk
            current_chunk += ('\n' + para) if current_chunk else para
        else:
            # Paragraph does not fit — save current chunk and start a new one
            if current_chunk:
                chunks.append(current_chunk)

            # Add overlap from the end of the previous chunk
            # so context is not completely lost at the boundary
            overlap_text  = (current_chunk[-overlap:]
                             if len(current_chunk) > overlap
                             else current_chunk)
            current_chunk = (overlap_text + '\n' + para
                             if overlap_text else para)

    # Save the last chunk
    if current_chunk:
        chunks.append(current_chunk)

    return chunks if chunks else [section_text]


def chunk_document(doc_id: str,
                   text: str,
                   doc_metadata: dict) -> list[dict]:
    """
    Full chunking pipeline for one document.

    For each section in the document:
    1. Split into sub-chunks if the section is too long
    2. Assign chunk-level stability (stable/campaign_specific/mixed)
    3. Build complete metadata for the chunk
    4. Package everything as a chunk dictionary

    Returns a list of chunk dicts ready for embedding.
    """
    sections    = split_into_sections(text)
    chunks      = []
    chunk_index = 0

    for section in sections:
        sub_chunks = split_long_section(section['text'])

        for sub_chunk in sub_chunks:
            if not sub_chunk.strip():
                continue

            # Assign stability at chunk level — key design decision
            chunk_stability = assign_chunk_stability(
                section_title=section['title'],
                chunk_text=sub_chunk
            )

            # Build full metadata for this chunk
            metadata = build_chunk_metadata(
                doc_metadata=doc_metadata,
                chunk_index=chunk_index,
                section_title=section['title'],
                chunk_stability=chunk_stability
            )

            chunks.append({
                "chunk_id": metadata["chunk_id"],
                "text":     sub_chunk.strip(),
                "metadata": metadata
            })

            chunk_index += 1

    return chunks


def process_all_cleaned_documents() -> None:
    """
    Chunk all cleaned documents and save to data/chunks/.

    IMPORTANT — Manual inspection step:
    After running this, open the .jsonl files and read through the chunks.
    Verify:
    - Sections are split at the right boundaries
    - Admission conditions are not cut in half
    - Stability tags look correct for each chunk
    - Arabic text is intact and readable

    Do not proceed to embedding until chunk quality is verified.
    Fixing chunk quality after embedding means rebuilding the entire
    vector store from scratch.
    """
    ensure_directory(CHUNKS_DIR)

    for filename in os.listdir(CLEANED_TEXT_DIR):
        if not filename.endswith('.txt'):
            continue

        doc_id      = filename.replace('.txt', '')
        input_path  = os.path.join(CLEANED_TEXT_DIR, filename)
        output_path = os.path.join(CHUNKS_DIR, doc_id + '.jsonl')

        text         = read_text_file(input_path)
        doc_metadata = load_document_metadata(doc_id)
        chunks       = chunk_document(doc_id, text, doc_metadata)

        with open(output_path, 'w', encoding='utf-8') as f:
            for chunk in chunks:
                f.write(json.dumps(chunk, ensure_ascii=False) + '\n')

        stable_count   = sum(1 for c in chunks
                             if c['metadata']['stability'] == STABLE)
        campaign_count = sum(1 for c in chunks
                             if c['metadata']['stability'] == CAMPAIGN_SPECIFIC)
        mixed_count    = sum(1 for c in chunks
                             if c['metadata']['stability'] == MIXED)

        print(f"Chunked: {doc_id}")
        print(f"  Total chunks:             {len(chunks)}")
        print(f"  Stable:                   {stable_count}")
        print(f"  Campaign-specific:        {campaign_count}")
        print(f"  Mixed/undetermined:       {mixed_count}")
        print()
