# app/services/generation_service.py
import requests
from app.flask_app.config import LLM_MODEL_NAME, HF_API_KEY

HF_API_URL = f"https://router.huggingface.co/hf-inference/models/{LLM_MODEL_NAME}/v1/chat/completions"

def generate_answer(prompt: str) -> str:
    headers = {
        "Authorization": f"Bearer {HF_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": LLM_MODEL_NAME,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 500,
        "temperature": 0.3,
        "stream": False
    }
    try:
        response = requests.post(
            HF_API_URL, headers=headers, json=payload, timeout=60
        )
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]
    except requests.exceptions.Timeout:
        return 'انتهت مهلة الاتصال بالنموذج. يرجى المحاولة مجدداً.'
    except requests.exceptions.RequestException as e:
        return f'خطأ في الاتصال بالنموذج: {str(e)}'
    except (KeyError, IndexError):
        return 'لم يتمكن النظام من توليد إجابة.'