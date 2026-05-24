# app/rag/vector_store.py
# This file manages ChromaDB — the vector database.
# ChromaDB stores embeddings and allows fast similarity search.
# Think of it as a library where you search by meaning, not by title.

import chromadb
from app.rag.embedder import embed_text, embed_all_chunks

_client     = None
_collection = None


def initialize_vector_store():
    """
    Initialize ChromaDB with persistent local storage.

    PersistentClient saves data to disk in vector_store/.
    Data survives between restarts — you only need to rebuild
    when documents change.

    hnsw:space = cosine means similarity is measured using
    cosine similarity — two vectors pointing in the same
    direction are considered similar regardless of length.
    """
    from app.flask_app.config import VECTOR_STORE_DIR, CHROMA_COLLECTION_NAME
    
    global _client, _collection
    _client     = chromadb.PersistentClient(path=VECTOR_STORE_DIR)
    _collection = _client.get_or_create_collection(
        name=CHROMA_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )
    return _collection


def get_collection():
    """
    Return the ChromaDB collection, initializing if needed.
    Call this at the start of any function that needs the store.
    """
    global _collection
    if _collection is None:
        initialize_vector_store()
    return _collection


def add_chunks_to_vector_store(chunks: list[dict]) -> None:
    """
    Insert embedded chunks into ChromaDB.

    ChromaDB requires four parallel lists in the same order:
    - ids:        unique string ID for each chunk
    - embeddings: the vector for each chunk
    - documents:  the text of each chunk
    - metadatas:  the metadata dict for each chunk
    """
    collection = get_collection()
    ids        = [c['chunk_id']  for c in chunks]
    embeddings = [c['embedding'] for c in chunks]
    documents  = [c['text']      for c in chunks]
    metadatas  = [c['metadata']  for c in chunks]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )
    print(f"Added {len(chunks)} chunks to vector store.")


def similarity_search(query: str,
                       top_k: int    = None,
                       filters: dict = None) -> list[dict]:
    """
    Embed the query and retrieve the top_k most similar chunks.

    How it works:
    1. The query is embedded into a vector
    2. ChromaDB computes cosine similarity between the query
       vector and every stored chunk vector
    3. The top_k most similar chunks are returned

    filters: optional ChromaDB 'where' clause for metadata filtering.
    Example: {"stability": "campaign_specific"}
             {"institution": "naval_academy"}

    ChromaDB returns distances (lower = more similar).
    We convert to similarity score: similarity = 1 - distance
    """
    from app.flask_app.config import TOP_K_RETRIEVAL
    
    if top_k is None:
        top_k = TOP_K_RETRIEVAL
    
    collection      = get_collection()
    query_embedding = embed_text(query)
    where           = filters if filters else None

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=where,
        include=['documents', 'metadatas', 'distances']
    )

    chunks = []
    for i in range(len(results['ids'][0])):
        chunks.append({
            'chunk_id':         results['ids'][0][i],
            'text':             results['documents'][0][i],
            'metadata':         results['metadatas'][0][i],
            'similarity_score': 1 - results['distances'][0][i]
        })

    return chunks


def rebuild_vector_store() -> None:
    """
    Delete and rebuild the entire vector store from scratch.

    When to use this:
    - When you update or add documents to the corpus
    - When you change chunk size or overlap parameters
    - When you change the embedding model

    Never run this while users are querying the system.
    """
    from app.flask_app.config import VECTOR_STORE_DIR, CHROMA_COLLECTION_NAME
    
    global _collection, _client
    _client = chromadb.PersistentClient(path=VECTOR_STORE_DIR)
    try:
        _client.delete_collection(CHROMA_COLLECTION_NAME)
        print("Deleted existing collection.")
    except Exception:
        pass
    initialize_vector_store()
    chunks = embed_all_chunks()
    add_chunks_to_vector_store(chunks)
    print("Vector store rebuilt successfully.")