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
from app.utils.constants                import STATUS_FAILED

NO_EVIDENCE_ANSWER = "معلومة غير متوفرة في الوثائق"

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

    # DIAGNOSTIC DEBUG OUTPUT — Shows what chunks were retrieved
    print(f"\n{'='*80}", flush=True)
    print(f"🔍 QUESTION: {question}", flush=True)
    print(f"{'='*80}", flush=True)
    print(f"📊 RETRIEVED {len(chunks)} CHUNKS FOR ANALYSIS:", flush=True)
    print(f"{'-'*80}", flush=True)
    for i, c in enumerate(chunks, 1):
        meta = c.get('metadata', {})
        print(f"\n[CHUNK {i}]", flush=True)
        print(f"  Score (relevance): {c['similarity_score']:.1%}", flush=True)
        print(f"  Institution: {meta.get('institution', 'N/A')}", flush=True)
        print(f"  Stability: {meta.get('stability', 'N/A')}", flush=True)
        print(f"  Document: {meta.get('doc_title', 'N/A')}", flush=True)
        print(f"  Section: {meta.get('section_title', 'N/A')}", flush=True)
        print(f"  Text Preview: {c['text'][:250]}...", flush=True)
    print(f"{'-'*80}", flush=True)
    
    status = classify_answer(question, "", chunks)
    if status == STATUS_FAILED:
        answer = NO_EVIDENCE_ANSWER
    else:
        prompt = build_user_prompt(question, chunks)
        answer = generate_answer(prompt)
        status = classify_answer(question, answer, chunks)

    sources     = format_sources_for_response(chunks)
    answer_id   = log_answer(question_id, answer, status)
    log_answer_sources(answer_id, chunks)
    
    # Debug output for answer generation
    print(f"\n📝 GENERATED ANSWER STATUS: {status}", flush=True)
    print(f"📊 ANSWER LENGTH: {len(answer)} characters", flush=True)
    print(f"🔗 SOURCES FOUND: {len(sources)}", flush=True)
    print(f"{'='*80}\n", flush=True)
    
    return {
        "answer":      answer,
        "status":      status,
        "sources":     sources,
        "question_id": question_id
    }
