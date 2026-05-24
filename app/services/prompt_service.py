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
        relevance = chunk.get('similarity_score', 0)
        stability = meta.get('stability', 'unknown')
        institution = meta.get('institution', 'unknown')
        label = f"[مصدر {i} - تطابق: {relevance:.1%} | {institution} | {meta.get('doc_title', 'غير معروف')} — {meta.get('section_title', '')}]"
        parts.append(f"{label}\n{chunk['text']}")
    return '\n\n'.join(parts)

def build_user_prompt(question: str, chunks: list[dict]) -> str:
    context = build_context_block(chunks)
    return (
        f"أنت مساعد معلومات دقيق وموثوق لمؤسسات التعليم العالي العسكري في تونس.\n"
        f"مهمتك توفير إجابات تعتمد **حصراً** على المعلومات المقدمة — لا تخترع أو تفترض معلومات.\n\n"
        f"التعليمات الصارمة:\n"
        f"⚠️ 1. استخدم **فقط** المعلومات الموثوقة المذكورة في السياق أدناه.\n"
        f"⚠️ 2. **ممنوع تماماً**: توليد أو افتراض معلومات إضافية لم تُذكر في السياق.\n"
        f"⚠️ 3. **ممنوع تماماً**: إضافة تفاصيل عن الهياكل الإدارية أو الرتب العسكرية إلا إن وردت حرفياً.\n"
        f"4. إذا كانت المعلومة غير موجودة في السياق، اكتب مباشرة: (معلومة غير متوفرة في الوثائق)\n"
        f"5. قدّم الحقائق فقط كما وردت — لا تعيد صياغة أو تفسير إضافي.\n"
        f"6. إذا كانت المعلومات جزئية، اذكر ذلك بوضوح: (معلومات جزئية متوفرة فقط)\n"
        f"7. نظّم الإجابة بالنقاط إن أمكن لوضوح أفضل.\n"
        f"8. اذكر رقم المصدر بين قوسين بعد كل معلومة مهمة، مثل: (مصدر 2).\n"
        f"9. إذا كان السياق يحتوي على مصادر متعارضة أو غير كافية، صرّح بذلك ولا ترجّح من خارج الوثائق.\n"
        f"10. اكتب بالعربية الفصحى فقط.\n\n"
        f"السياق (المصادر الموثوقة الوحيدة):\n{context}\n\n"
        f"السؤال من المستخدم: {question}\n\n"
        f"الإجابة (بناءً **حصراً** على السياق المقدم):"
    )
