# app/utils/date_utils.py
# This file contains helper functions for working with dates and timestamps.
# Used primarily by the logging service to timestamp every interaction.

import re
from datetime import datetime


def current_timestamp() -> str:
    """
    Return the current date and time as a formatted string.

    Used for naming log files and adding timestamps to log entries.
    This allows you to know exactly when each question was asked
    and each answer was generated.

    Format: 2025-04-19T14:30:00
    """
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def detect_year_in_text(text: str) -> str | None:
    """
    Detect a four-digit year in a string.

    Used to identify which campaign year a document belongs to
    when the year appears in the document text or filename.

    Returns the first four-digit year found, or None if not found.

    Example: "دليل 2025-2026" → "2025"
    """
    match = re.search(r'\b(20\d{2})\b', text)
    return match.group(1) if match else None