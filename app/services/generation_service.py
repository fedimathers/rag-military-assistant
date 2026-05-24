# app/services/generation_service.py
import requests

from app.flask_app.config import (
    OLLAMA_MODEL,
    OLLAMA_TEMPERATURE,
    OLLAMA_TIMEOUT_SECONDS,
    OLLAMA_URL,
)

# ============== ANSWER GENERATION ==============
# Sends the prompt to Ollama and gets back the LLM response
# The prompt includes all context chunks and detailed instructions

def generate_answer(prompt: str) -> str:
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {
            "temperature": OLLAMA_TEMPERATURE,
        },
    }
    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=OLLAMA_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        content = response.json()["message"]["content"].strip()
        return content or 'لم يتمكن النظام من توليد إجابة.'
    except requests.exceptions.Timeout:
        return 'انتهت مهلة الاتصال بالنموذج. يرجى المحاولة مجدداً.'
    except requests.exceptions.RequestException as e:
        return f'خطأ في الاتصال بالنموذج: {str(e)}'
    except (KeyError, IndexError):
        return 'لم يتمكن النظام من توليد إجابة.'
