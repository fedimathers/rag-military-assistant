"""Small request/response helpers for Flask endpoints."""

from typing import Any


def validate_ask_payload(payload: dict[str, Any] | None) -> tuple[str | None, str | None]:
    """
    Validate the /ask JSON body.

    Returns:
        (question, None) when valid.
        (None, error_message) when invalid.
    """
    if not isinstance(payload, dict):
        return None, "Request body must be a JSON object"

    question = payload.get("question")
    if not isinstance(question, str):
        return None, "Request body must contain a string 'question' field"

    question = question.strip()
    if not question:
        return None, "Question cannot be empty"

    return question, None


def error_payload(message: str) -> dict[str, str]:
    """Build a consistent API error payload."""
    return {"error": message}
