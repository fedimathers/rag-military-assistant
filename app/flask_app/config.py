# app/flask_app/config.py
# This file contains all configuration constants for the project.
# All file paths and model names are defined here.
# When you move the project to a different machine, only this file needs updating.

import os

# ─── Base directories ──────────────────────────────────────────────
# BASE_DIR is the root of the project (rag-military-assistant/).
# os.path.abspath gives the absolute path of this file.
# os.path.dirname walks up the folder tree.
# We call dirname twice because config.py is two levels deep:
# config.py → flask_app/ → app/ → project root
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

# DATA_DIR is where all document processing outputs are stored
DATA_DIR = os.path.join(BASE_DIR, "data")

# ─── Data subdirectories ───────────────────────────────────────────
# Each folder corresponds to one stage of the ingestion pipeline.
# raw_documents  → your original DOCX files go here
# extracted_text → plain text output after extraction
# cleaned_text   → normalized Arabic text after cleaning
# chunks         → chunked JSONL files ready for embedding
# metadata       → one JSON file per document describing its properties
# logs           → all question, answer, and source logs
RAW_DOCS_DIR       = os.path.join(DATA_DIR, "raw_documents")
EXTRACTED_TEXT_DIR = os.path.join(DATA_DIR, "extracted_text")
CLEANED_TEXT_DIR   = os.path.join(DATA_DIR, "cleaned_text")
CHUNKS_DIR         = os.path.join(DATA_DIR, "chunks")
METADATA_DIR       = os.path.join(DATA_DIR, "metadata")
LOGS_DIR           = os.path.join(DATA_DIR, "logs")

# ─── Vector store ──────────────────────────────────────────────────
# ChromaDB stores its data in vector_store/ at the project root.
# PersistentClient means the data survives between restarts —
# you only need to rebuild when documents change.
# CHROMA_COLLECTION_NAME is the name of the collection inside ChromaDB.
VECTOR_STORE_DIR       = os.path.join(BASE_DIR, "vector_store")
CHROMA_COLLECTION_NAME = "military_assistant_corpus"

# ─── Embedding model ───────────────────────────────────────────────
# This model converts Arabic text into vectors (embeddings).
# The default path is relative to the project so the repo can move between
# machines. Override EMBEDDING_MODEL_NAME if the model lives elsewhere.
EMBEDDING_MODEL_NAME = os.environ.get(
    "EMBEDDING_MODEL_NAME",
    os.path.join(BASE_DIR, "models", "multilingual-MiniLM")
)

# ─── LLM generation ────────────────────────────────────────────────
# The app currently uses a local Ollama chat model. Keep these values here so
# Flask, Dash, tests, and scripts share one source of truth.
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:1.5b")
OLLAMA_TIMEOUT_SECONDS = int(os.environ.get("OLLAMA_TIMEOUT_SECONDS", "120"))

# Low temperature reduces creative completions and helps keep answers grounded
# in retrieved context.
OLLAMA_TEMPERATURE = float(os.environ.get("OLLAMA_TEMPERATURE", "0.1"))

# ─── Chunking parameters ───────────────────────────────────────────
# CHUNK_SIZE: maximum number of characters per chunk.
#             400 characters is roughly 50-80 Arabic words.
#             Increase if answers are missing context,
#             decrease if retrieved chunks are too noisy.
# CHUNK_OVERLAP: number of characters repeated at the start of each new chunk.
#             This prevents losing context at chunk boundaries.
CHUNK_SIZE    = 400
CHUNK_OVERLAP = 80

# ─── Retrieval ─────────────────────────────────────────────────────
# Number of chunks to retrieve from ChromaDB per query.
TOP_K_RETRIEVAL = 5

# ─── Server ────────────────────────────────────────────────────────
FLASK_HOST = os.environ.get("FLASK_HOST", "0.0.0.0")
FLASK_PORT = int(os.environ.get("FLASK_PORT", "5000"))
FLASK_DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
