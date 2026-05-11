# app/rag/metadata_manager.py
# This file handles loading and saving document metadata JSON files.
# Metadata describes each document — its title, institution, year, stability, etc.
# Every other part of the pipeline uses these functions to access document metadata.
# Metadata is not just for reference — it actively controls retrieval filtering.

import os
from app.flask_app.config import METADATA_DIR
from app.utils.file_utils import read_json_file, write_json_file


def load_document_metadata(doc_id: str) -> dict:
    """
    Load the metadata JSON file for a given document.

    doc_id must match the filename in data/metadata/.
    Example: doc_id = "military_academy"
             loads  data/metadata/military_academy.json

    Returns the metadata as a Python dictionary.
    Raises FileNotFoundError if the file does not exist —
    this is intentional so missing metadata is caught early
    before it causes silent errors deeper in the pipeline.
    """
    path = os.path.join(METADATA_DIR, doc_id + '.json')

    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Metadata file not found: {path}\n"
            f"Create data/metadata/{doc_id}.json before running the pipeline."
        )

    return read_json_file(path)


def save_document_metadata(doc_id: str, metadata: dict) -> None:
    """
    Save a metadata dictionary to its JSON file.

    Used if you need to create or update metadata programmatically.

    Example: save_document_metadata("military_academy", updated_metadata)
    """
    path = os.path.join(METADATA_DIR, doc_id + '.json')
    write_json_file(path, metadata)


def list_all_document_metadata() -> list[dict]:
    """
    Load and return metadata for all documents in data/metadata/.

    Used to get a full overview of the corpus at once.
    Returns a list of metadata dictionaries, one per document.
    """
    metadata_list = []

    for filename in os.listdir(METADATA_DIR):
        if filename.endswith('.json'):
            doc_id = filename.replace('.json', '')
            metadata_list.append(load_document_metadata(doc_id))

    return metadata_list


def build_chunk_metadata(doc_metadata: dict,
                          chunk_index: int,
                          section_title: str,
                          chunk_stability: str) -> dict:
    """
    Build the metadata dictionary for one individual chunk.

    Called by the chunker for every chunk it creates.
    The chunk metadata inherits fields from the document metadata
    but adds chunk-specific fields.

    Fields:
    - chunk_id       → unique identifier built from doc_id + chunk index
    - doc_id         → which document this chunk came from
    - chunk_index    → position of this chunk within the document
    - institution    → which academy this chunk belongs to
    - year           → campaign year
    - stability      → chunk-level stability tag (stable/campaign_specific/mixed)
                       This is what the retrieval service filters on —
                       it is more precise than the document-level stability
    - doc_stability  → the original document-level stability (for reference only)
    - section_title  → which section of the document this chunk came from
    - doc_title      → the full title of the source document
    - language       → always "ar" for this project
    """
    doc_id   = doc_metadata.get("doc_id", "unknown")

    # chunk_id format: doc_id_0001, doc_id_0002, etc.
    # The :04d
    # ensures the index is always 4 digits (0001, 0002, ...)
    chunk_id = f"{doc_id}_{chunk_index:04d}"

    return {
        "chunk_id":      chunk_id,
        "doc_id":        doc_id,
        "chunk_index":   chunk_index,
        "institution":   doc_metadata.get("institution"),
        "year":          doc_metadata.get("year"),
        "stability":     chunk_stability,
        "doc_stability": doc_metadata.get("stability"),
        "section_title": section_title,
        "doc_title":     doc_metadata.get("title"),
        "language":      "ar"
    }