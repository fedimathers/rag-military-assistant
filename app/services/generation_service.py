# app/services/generation_service.py
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "qwen2.5:1.5b"

def generate_answer(prompt: str) -> str:
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False
    }
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        return response.json()["message"]["content"]
    except requests.exceptions.Timeout:
        return 'انتهت مهلة الاتصال بالنموذج. يرجى المحاولة مجدداً.'
    except requests.exceptions.RequestException as e:
        return f'خطأ في الاتصال بالنموذج: {str(e)}'
    except (KeyError, IndexError):
        return 'لم يتمكن النظام من توليد إجابة.'