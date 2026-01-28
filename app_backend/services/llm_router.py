import os
import requests
from dataclasses import dataclass
from typing import Optional


class LLMError(RuntimeError):
    pass


@dataclass
class LLMReply:
    text: str
    provider: str  # "gemini" | "lmstudio" | "fallback"


class GeminiProvider:
    """
    Gemini Developer API via REST.
    Docs: https://ai.google.dev/gemini-api
    """
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash"):
        self.api_key = api_key
        self.model = model

    def generate(self, system: str, user: str, timeout: int = 30) -> LLMReply:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [
                {"role": "user", "parts": [{"text": f"{system}\n\n{user}"}]}
            ]
        }

        r = requests.post(url, params={"key": self.api_key}, headers=headers, json=payload, timeout=timeout)

        # 429 / quota / rate limit
        if r.status_code == 429:
            raise LLMError("Gemini rate limit/quota (429).")

        if r.status_code >= 400:
            raise LLMError(f"Gemini error {r.status_code}: {r.text[:500]}")

        data = r.json()
        try:
            text = data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            raise LLMError(f"Gemini unexpected response: {str(data)[:500]}")

        return LLMReply(text=text, provider="gemini")


class LMStudioProvider:
    """
    LM Studio OpenAI-compatible /v1/chat/completions
    Docs: https://lmstudio.ai/docs/developer/openai-compat
    """
    def __init__(self, base_url: str = "http://localhost:1234/v1", model: Optional[str] = None):
        self.base_url = base_url.rstrip("/")
        self.model = model or os.getenv("LMSTUDIO_MODEL", "local-model")

    def generate(self, system: str, user: str, timeout: int = 30) -> LLMReply:
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.4,
        }
        # LM Studio aceita qualquer api_key, mas não exige
        headers = {"Content-Type": "application/json", "Authorization": "Bearer lm-studio"}

        r = requests.post(url, headers=headers, json=payload, timeout=timeout)
        if r.status_code >= 400:
            raise LLMError(f"LM Studio error {r.status_code}: {r.text[:500]}")

        data = r.json()
        try:
            text = data["choices"][0]["message"]["content"]
        except Exception:
            raise LLMError(f"LM Studio unexpected response: {str(data)[:500]}")

        return LLMReply(text=text, provider="lmstudio")


class LLMRouter:
    def __init__(self):
        gemini_key = os.getenv("GEMINI_API_KEY")
        self.gemini = GeminiProvider(gemini_key) if gemini_key else None
        self.lmstudio = LMStudioProvider(base_url=os.getenv("LMSTUDIO_BASE_URL", "http://localhost:1234/v1"))

    def generate(self, system: str, user: str) -> LLMReply:
        # 1) Gemini (free tier API)
        if self.gemini:
            try:
                return self.gemini.generate(system, user)
            except LLMError:
                # cai pro local
                pass

        # 2) LM Studio local
        try:
            return self.lmstudio.generate(system, user)
        except LLMError:
            # 3) Fallback sem IA
            return LLMReply(
                text="(Modo sem IA) No momento não consegui acessar um modelo. Vamos continuar seguindo o SABiOx com o tutor padrão.",
                provider="fallback",
            )
