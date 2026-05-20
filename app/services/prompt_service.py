# app/services/prompt_service.py
# Builds the prompt sent to the LLM.
# The system prompt is the most important part — it tells the LLM
# exactly what it must do and what it must never do.

def build_system_prompt() -> str:
    return ""  # not used in few-shot approach
    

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
    context = build_context_block(chunks)
    return (
        f"فيما يلي مثال على كيفية الإجابة:\n\n"
        f"السياق: مدرسة الطيران تقع في برج العامري. تأسست سنة 1960.\n"
        f"السؤال: أين تقع مدرسة الطيران؟\n"
        f"الإجابة: تقع مدرسة الطيران في برج العامري.\n\n"
        f"السياق: لا توجد معلومات عن هذا الموضوع.\n"
        f"السؤال: ما هو عدد الأساتذة؟\n"
        f"الإجابة: لا تتوفر هذه المعلومة في الوثائق المتاحة.\n\n"
        f"الآن أجب على السؤال التالي بنفس الأسلوب — استخدم فقط ما هو موجود في السياق أدناه، بالعربية فقط.\n\n"
        f"السياق:\n{context}\n\n"
        f"السؤال: {question}\n"
        f"الإجابة:"
    )