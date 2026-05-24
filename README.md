# RAG Military Assistant

Arabic RAG assistant for Tunisian military higher-education recruitment
documents. The app exposes a Flask API and a Dash chat UI, retrieves relevant
Arabic document chunks from ChromaDB, and generates grounded Arabic answers
through a local Ollama model.

## Runtime

- API health check: `GET /health`
- Ask endpoint: `POST /ask` with JSON body `{"question": "..."}`
- Dashboard: `http://localhost:5000/dashboard/`

Start the app:

```powershell
python -m app.main
```

The default generation backend is Ollama:

```powershell
ollama pull qwen2.5:1.5b
ollama serve
```

## Configuration

Important environment variables:

- `EMBEDDING_MODEL_NAME`: path to the local SentenceTransformer model.
- `OLLAMA_URL`: default `http://localhost:11434/api/chat`.
- `OLLAMA_MODEL`: default `qwen2.5:1.5b`.
- `OLLAMA_TEMPERATURE`: default `0.1`.
- `OLLAMA_TIMEOUT_SECONDS`: default `120`.
- `FLASK_HOST`: default `0.0.0.0`.
- `FLASK_PORT`: default `5000`.
- `FLASK_DEBUG`: default `false`.

The default embedding model path is relative to this project:

```text
models/multilingual-MiniLM
```

## Data Pipeline

The ingestion stages are:

1. Raw DOCX files in `data/raw_documents/`.
2. Extracted text in `data/extracted_text/`.
3. Cleaned Arabic text in `data/cleaned_text/`.
4. Chunked JSONL files in `data/chunks/`.
5. Metadata in `data/metadata/`.
6. Persistent ChromaDB index in `vector_store/`.

Useful functions:

- `app.rag.extractor.process_all_raw_documents`
- `app.rag.cleaner.process_all_extracted_texts`
- `app.rag.chunker.process_all_cleaned_documents`
- `app.rag.vector_store.rebuild_vector_store`

After changing raw documents, cleaning rules, chunking rules, metadata, or the
embedding model, rebuild the vector store.

## Response Quality Checks

Run the evaluation script after changing retrieval, chunking, prompts, or model
settings:

```powershell
python evaluation/run_evaluation.py
```

The current evaluation set is intentionally small and should be expanded with
real user questions, expected source documents, and expected statuses.

## Known Limitations

- Answer quality depends heavily on the local Ollama model.
- The evaluation set is a starting point, not a complete benchmark.
- The system should not answer outside the supplied public recruitment corpus.
- If the DOCX source files change, table extraction and chunk quality should be
  manually inspected before rebuilding ChromaDB.
