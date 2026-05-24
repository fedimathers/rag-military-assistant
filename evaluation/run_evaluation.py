#!/usr/bin/env python3
"""Run a small response-quality evaluation set.

This script calls the real RAG pipeline, so ChromaDB, the embedding model, and
Ollama should be available before running it.
"""

import json
import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
QUESTIONS_PATH = ROOT_DIR / "evaluation" / "test_questions.json"
sys.path.insert(0, str(ROOT_DIR))

from app.pipeline import answer_question_pipeline  # noqa: E402


def load_test_questions() -> list[dict]:
    with QUESTIONS_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def source_titles(result: dict) -> list[str]:
    return [source.get("title", "") for source in result.get("sources", [])]


def evaluate_case(case: dict) -> dict:
    result = answer_question_pipeline(case["question"])
    titles = source_titles(result)
    answer = result.get("answer", "")

    status_ok = result.get("status") == case.get("expected_status")
    sources_ok = all(
        expected in titles
        for expected in case.get("expected_source_docs", [])
    )
    terms_ok = all(
        term in answer
        for term in case.get("must_include_terms", [])
    )

    return {
        "id": case["id"],
        "status": result.get("status"),
        "expected_status": case.get("expected_status"),
        "status_ok": status_ok,
        "sources": titles,
        "sources_ok": sources_ok,
        "terms_ok": terms_ok,
        "passed": status_ok and sources_ok and terms_ok,
    }


def main() -> int:
    cases = load_test_questions()
    results = [evaluate_case(case) for case in cases]

    passed = sum(1 for result in results if result["passed"])
    total = len(results)

    print(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"\nPassed: {passed}/{total}")

    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
