import json
import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class LLMClient:
    def __init__(self, provider=None):
        self.provider = provider or getattr(settings, 'AI_LLM_PROVIDER', 'gemini')
        self.timeout = int(getattr(settings, 'AI_LLM_TIMEOUT', 15))

    def ask(self, prompt: str, system_prompt: str | None = None) -> str:
        if self.provider == 'gemini':
            return self._ask_gemini(prompt, system_prompt)
        if self.provider == 'groq':
            return self._ask_groq(prompt, system_prompt)
        if self.provider == 'cerebras':
            return self._ask_cerebras(prompt, system_prompt)
        logger.warning(f"Provider IA inconnu: {self.provider}")
        return ""

    def _ask_gemini(self, prompt: str, system_prompt: str | None = None) -> str:
        api_key = getattr(settings, 'GEMINI_API_KEY', None)
        model = getattr(settings, 'GEMINI_MODEL', 'gemini-2.0-flash')
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY non configurée")
        messages = []
        if system_prompt:
            messages.append({'role': 'user', 'parts': [{'text': system_prompt}]})
        messages.append({'role': 'user', 'parts': [{'text': prompt}]})
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        response = requests.post(url, json={'contents': messages}, timeout=self.timeout)
        if response.status_code >= 400:
            raise RuntimeError(f"Erreur Gemini API {response.status_code}")
        data = response.json()
        return data['candidates'][0]['content']['parts'][0]['text'].strip()

    def _ask_groq(self, prompt: str, system_prompt: str | None = None) -> str:
        api_key = getattr(settings, 'GROQ_API_KEY', None)
        model = getattr(settings, 'GROQ_MODEL', 'llama-3.1-8b-instant')
        if not api_key:
            raise RuntimeError("GROQ_API_KEY non configurée")
        messages = []
        if system_prompt:
            messages.append({'role': 'system', 'content': system_prompt})
        messages.append({'role': 'user', 'content': prompt})
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
            json={'model': model, 'messages': messages, 'temperature': 0.2},
            timeout=self.timeout,
        )
        if response.status_code >= 400:
            raise RuntimeError(f"Erreur Groq API {response.status_code}")
        return response.json()['choices'][0]['message']['content'].strip()

    def _ask_cerebras(self, prompt: str, system_prompt: str | None = None) -> str:
        api_key = getattr(settings, 'CEREBRAS_API_KEY', None)
        model = getattr(settings, 'CEREBRAS_MODEL', 'gpt-oss-120b')
        if not api_key:
            raise RuntimeError("CEREBRAS_API_KEY non configurée")
        messages = []
        if system_prompt:
            messages.append({'role': 'system', 'content': system_prompt})
        messages.append({'role': 'user', 'content': prompt})
        response = requests.post(
            'https://api.cerebras.ai/v1/chat/completions',
            headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
            json={'model': model, 'messages': messages, 'temperature': 0.2},
            timeout=self.timeout,
        )
        if response.status_code >= 400:
            raise RuntimeError(f"Erreur Cerebras API {response.status_code}")
        return response.json()['choices'][0]['message']['content'].strip()


def ask_llm(prompt: str, system_prompt: str | None = None) -> str:
    preferred = getattr(settings, 'AI_LLM_PROVIDER', 'groq')
    providers = [preferred] + [p for p in ['gemini', 'groq', 'cerebras'] if p != preferred]
    for provider in providers:
        try:
            return LLMClient(provider).ask(prompt, system_prompt)
        except Exception as e:
            logger.warning(f"Provider IA {provider} indisponible, tentative suivante: {e}")
    logger.warning("Tous les providers IA sont indisponibles, fallback local")
    return ""


def symptom_advice_prompt(symptoms_text: str, predictions: list[dict], urgency: str) -> str:
    top = predictions[:3] if predictions else []
    return json.dumps({
        'symptoms': symptoms_text,
        'urgency': urgency,
        'top_predictions': top,
    }, ensure_ascii=False)


def symptom_advice_system() -> str:
    return (
        "Tu es un assistant médical francophone de CamerDoc. "
        "Réponds uniquement en français, en 4 à 6 phrases courtes. "
        "Ne donne jamais de diagnostic définitif. "
        "Rappelle que l'analyse est indicative et qu'un professionnel de santé doit être consulté. "
        "Structure la réponse avec : 1) interprétation prudente, 2) signes d'alerte, 3) conduite à tenir."
    )


def image_advice_prompt(analysis_type: str, result: dict) -> str:
    return json.dumps({
        'analysis_type': analysis_type,
        'result': result,
    }, ensure_ascii=False)


def image_advice_system() -> str:
    return (
        "Tu es un assistant médical francophone de CamerDoc. "
        "Explique le résultat d'une analyse d'image de manière simple et prudente. "
        "Réponds en français, en 4 à 6 phrases. "
        "Ne remplace pas un médecin. Recommande une consultation si le résultat est anormal ou incertain."
    )
