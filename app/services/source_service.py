# app/services/source_service.py
# Formats chunk metadata into clean source references for the UI.
# Deduplicates sources — if two chunks come from the same section,
# we only show that source once.

def format_sources_for_response(chunks: list[dict]) -> list[dict]:
    seen    = set()
    sources = []
    for chunk in chunks:
        meta    = chunk.get('metadata', {})
        doc_id  = meta.get('doc_id', '')
        section = meta.get('section_title', '')
        key     = (doc_id, section)
        if key not in seen:
            seen.add(key)
            sources.append({
                "title":       meta.get('doc_title', 'غير معروف'),
                "institution": meta.get('institution', ''),
                "year":        meta.get('year', ''),
                "section":     section,
                "doc_id":      doc_id
            })
    return sources