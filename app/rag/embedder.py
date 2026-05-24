# app/rag/embedder.py
# This file converts each chunk's text into a vector (embedding).
# Similar texts produce similar vectors — this is what makes semantic search possible.
# Instead of matching exact words, the system matches meaning.
# The embedding model runs locally on your machine — no API call needed.

import os
import json
from sentence_transformers import SentenceTransformer
from app.utils.arabic_utils import normalize_arabic_text

# Module-level cache — the model is loaded once and reused.
# Loading the model takes a few seconds so we avoid reloading it on every call.
_model = None


def load_embedding_model() -> SentenceTransformer:
    """
    Load the multilingual sentence embedding model.

    paraphrase-multilingual-mpnet-base-v2 supports 50+ languages
    including Arabic, runs locally, and is free.
    It is cached in _model so it is only loaded once per session.
    """
    from app.flask_app.config import EMBEDDING_MODEL_NAME
    
    global _model
    if _model is None:
        print(f"Loading embedding model: {EMBEDDING_MODEL_NAME}")
        _model = SentenceTransformer(EMBEDDING_MODEL_NAME)
        print("Model loaded.")
    return _model


def embed_text(text: str) -> list[float]:
    """
    Convert a text string into an embedding vector.

    CRITICAL: Arabic text is normalized before embedding.
    This must match exactly what cleaner.py does to documents.
    If documents are normalized but queries are not (or vice versa),
    the same word produces different vectors and retrieval breaks.

    Returns a list of floats — the embedding vector.
    For mpnet-base-v2 the vector has 768 dimensions.
    """
    model      = load_embedding_model()
    normalized = normalize_arabic_text(text, apply_teh_marbuta=False)
    embedding  = model.encode(normalized).tolist()
    return embedding


def embed_all_chunks() -> list[dict]:
    """
    Load all chunks from data/chunks/, embed each one,
    and return the full list with embeddings added.

    The returned list is passed directly to
    add_chunks_to_vector_store() in vector_store.py.
    """
    from app.flask_app.config import CHUNKS_DIR
    
    embedded_chunks = []

    for filename in os.listdir(CHUNKS_DIR):
        if not filename.endswith('.jsonl'):
            continue

        filepath = os.path.join(CHUNKS_DIR, filename)

        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                chunk = json.loads(line)
                chunk['embedding'] = embed_text(chunk['text'])
                embedded_chunks.append(chunk)
                print(f"Embedded: {chunk['chunk_id']}")

    print(f"\nTotal chunks embedded: {len(embedded_chunks)}")
    return embedded_chunks