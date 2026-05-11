# app/services/prompt_service.py
# Builds the prompt sent to the LLM.
# The system prompt is the most important part — it tells the LLM
# exactly what it must do and what it must never do.

def build_system_prompt() -> str:
    return (
        "أنت مساعد معلومات رسمي مخصص للإجابة على الأسئلة المتعلقة "
        "بمؤسسات التعليم العالي العسكري في تونس.\n\n"
        "القواعد الإلزامية:\n"
        "1. أجب فقط بناءً على المقاطع الرسمية المسترجعة الواردة أدناه.\n"
        "2. لا تخترع أي معلومة غير موجودة في السياق المقدم.\n"
        "3. إذا كانت المعلومات المتاحة غير كافية، صرّح بذلك بوضوح.\n"
        "4. لا تُجب على أسئلة تتعلق بمعلومات سرية أو داخلية.\n"
        "5. عند الإجابة على أسئلة تتعلق بشروط القبول أو الإجراءات، "
        "وضّح أن هذه المعلومات خاصة بالسنة الجامعية 2025-2026.\n"
        "6. اجعل إجابتك واضحة ومفهومة للمستخدم العادي.\n"
    )

def build_context_block(chunks: list[dict]) -> str:
    if not chunks:
        return "لا توجد معلومات كافية في قاعدة البيانات للإجابة على هذا السؤال."
    parts = []
    for i, chunk in enumerate(chunks, 1):
        meta  = chunk.get('metadata', {})
        label = f"[مصدر {i}: {meta.get('doc_title', 'غير معروف')} — {meta.get('section_title', '')}]"
        parts.append(f"{label}\n{chunk['text']}")
    return '\n\n'.join(parts)

def build_user_prompt(question: str, chunks: list[dict]) -> str:
    system  = build_system_prompt()
    context = build_context_block(chunks)
    return (
        f"{system}\n\n"
        f"السياق الرسمي المسترجع:\n{context}\n\n"
        f"السؤال:\n{question}\n\n"
        f"الإجابة:"
    )