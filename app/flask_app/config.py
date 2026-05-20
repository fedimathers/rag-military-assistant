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
# paraphrase-multilingual-mpnet-base-v2 supports 50+ languages including Arabic.
# It runs locally on your machine — no API call needed.
# It is an upgrade from MiniLM offering better Arabic semantic understanding.
EMBEDDING_MODEL_NAME = r"C:\Users\youss\Desktop\rag-military-assistant\models\multilingual-MiniLM"
# ─── LLM ───────────────────────────────────────────────────────────
# Aya-23-8B is a multilingual LLM with strong Arabic generation quality.
# It runs on Hugging Face servers — your machine only sends HTTP requests.
# HF_API_KEY must be set as an environment variable on your machine.
# Never hardcode your API key directly in this file.
LLM_MODEL_NAME = "mistralai/Mistral-7B-Instruct-v0.3"

HF_API_KEY     = os.environ.get("HF_API_KEY", "")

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