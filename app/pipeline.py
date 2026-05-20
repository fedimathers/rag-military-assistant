# app/pipeline.py
# The single orchestration function for the entire RAG pipeline.
# Both Flask and Dash call this one function — never duplicate this logic.

from app.services.retrieval_service     import retrieve_relevant_chunks
from app.services.prompt_service        import build_user_prompt
from app.services.generation_service    import generate_answer
from app.services.answer_status_service import classify_answer
from app.services.source_service        import format_sources_for_response
from app.services.logging_service       import (log_question, log_answer,
                                                 log_answer_sources)

def answer_question_pipeline(question: str) -> dict:
    """
    Single entry point for the entire RAG pipeline.
    Steps:
    1. Log the question
    2. Retrieve relevant chunks from ChromaDB
    3. Build prompt from question + chunks
    4. Send prompt to LLM and get answer
    5. Classify answer as complete / partial / failed
    6. Format source references
    7. Log answer and sources
    8. Return everything
    """
    question_id = log_question(question)
    # Step 2 — Retrieve
    chunks = retrieve_relevant_chunks(question)

    # TEMPORARY DIAGNOSTIC — remove after debugging
    print("\n--- RETRIEVED CHUNKS ---")
    for c in chunks:
        print(f"Score: {c['similarity_score']:.3f} | Institution: {c['metadata']['institution']} | Stability: {c['metadata']['stability']} | Section: {c['metadata']['section_title']}")
        print(f"Text preview: {c['text'][:150]}")
        print("---")
    prompt      = build_user_prompt(question, chunks)
    answer      = generate_answer(prompt)
    status      = classify_answer(question, answer, chunks)
    sources     = format_sources_for_response(chunks)
    answer_id   = log_answer(question_id, answer, status)
    log_answer_sources(answer_id, chunks)
    return {
        "answer":      answer,
        "status":      status,
        "sources":     sources,
        "question_id": question_id
    }