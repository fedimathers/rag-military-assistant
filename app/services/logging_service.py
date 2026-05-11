# app/services/logging_service.py
# Records every interaction permanently.
# Essential for traceability and Chapter 7 evaluation.

import os
import uuid
from app.flask_app.config import LOGS_DIR
from app.utils.file_utils import write_json_file, ensure_directory
from app.utils.date_utils import current_timestamp

def _question_log_path(question_id: str) -> str:
    return os.path.join(LOGS_DIR, "questions", f"{question_id}.json")

def _answer_log_path(answer_id: str) -> str:
    return os.path.join(LOGS_DIR, "answers", f"{answer_id}.json")

def _source_log_path(answer_id: str) -> str:
    return os.path.join(LOGS_DIR, "sources", f"{answer_id}.json")

def log_question(question: str) -> str:
    ensure_directory(os.path.join(LOGS_DIR, "questions"))
    question_id = str(uuid.uuid4())
    write_json_file(_question_log_path(question_id), {
        "question_id": question_id,
        "question":    question,
        "timestamp":   current_timestamp()
    })
    return question_id

def log_answer(question_id: str, answer: str, status: str) -> str:
    ensure_directory(os.path.join(LOGS_DIR, "answers"))
    answer_id = str(uuid.uuid4())
    write_json_file(_answer_log_path(answer_id), {
        "answer_id":   answer_id,
        "question_id": question_id,
        "answer":      answer,
        "status":      status,
        "timestamp":   current_timestamp()
    })
    return answer_id

def log_answer_sources(answer_id: str, chunks: list[dict]) -> None:
    ensure_directory(os.path.join(LOGS_DIR, "sources"))
    sources = [{
        "chunk_id":         c['chunk_id'],
        "doc_id":           c['metadata'].get('doc_id'),
        "doc_title":        c['metadata'].get('doc_title'),
        "section_title":    c['metadata'].get('section_title'),
        "similarity_score": c['similarity_score'],
        "stability":        c['metadata'].get('stability')
    } for c in chunks]
    write_json_file(_source_log_path(answer_id), {
        "answer_id": answer_id,
        "timestamp": current_timestamp(),
        "sources":   sources
    })