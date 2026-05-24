#!/usr/bin/env python3
"""Lightweight tests for response-quality helper logic."""

from app.flask_app.schemas import validate_ask_payload
from app.services.answer_status_service import is_out_of_scope
from app.utils.text_utils import contains_any, token_overlap_score


def test_validate_ask_payload():
    question, error = validate_ask_payload({"question": "  أين توجد مدرسة الطيران؟  "})
    assert error is None
    assert question == "أين توجد مدرسة الطيران؟"


def test_validate_ask_payload_rejects_empty_question():
    question, error = validate_ask_payload({"question": "   "})
    assert question is None
    assert error == "Question cannot be empty"


def test_contains_any_normalizes_arabic_alef():
    assert contains_any("الأكاديمية العسكرية", ["الاكاديمية"])


def test_token_overlap_score():
    assert token_overlap_score("شروط الأكاديمية البحرية", "شروط الانتداب في الاكاديمية البحرية") > 0


def test_out_of_scope_normalizes_question():
    assert is_out_of_scope("هل توجد معلومات عن الأسلحة؟")
