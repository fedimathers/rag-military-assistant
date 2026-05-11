# app/utils/file_utils.py
# This file contains small helper functions for reading and writing files.
# Instead of writing open(path, 'r', encoding='utf-8') everywhere in your code,
# you call read_text_file(path). Cleaner, consistent, and less error-prone.
# All functions use UTF-8 encoding to handle Arabic characters correctly.

import os
import json


def ensure_directory(path: str) -> None:
    """
    Create a directory if it does not already exist.

    Used before writing any output file to make sure the destination
    folder exists. If the folder already exists, nothing happens.

    Example: ensure_directory("data/extracted_text")
    """
    os.makedirs(path, exist_ok=True)


def read_text_file(path: str) -> str:
    """
    Read a plain text file and return its full content as a string.

    Always uses UTF-8 encoding to correctly handle Arabic characters.

    Example: text = read_text_file("data/extracted_text/military_academy.txt")
    """
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def write_text_file(path: str, content: str) -> None:
    """
    Write a string to a plain text file.

    Always uses UTF-8 encoding to correctly handle Arabic characters.
    Creates or overwrites the file at the given path.

    Example: write_text_file("data/cleaned_text/military_academy.txt", text)
    """
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def read_json_file(path: str) -> dict:
    """
    Read a JSON file and return its content as a Python dictionary.

    Used primarily for loading document metadata files.

    Example: metadata = read_json_file("data/metadata/military_academy.json")
    """
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def write_json_file(path: str, data: dict) -> None:
    """
    Write a Python dictionary to a JSON file.

    ensure_ascii=False preserves Arabic characters as-is instead of
    converting them to escaped unicode sequences like \u0643.
    indent=2 makes the output file human-readable.

    Used for saving metadata files and log entries.

    Example: write_json_file("data/logs/questions/abc123.json", log_entry)
    """
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)