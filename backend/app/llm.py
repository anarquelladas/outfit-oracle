"""Proveedores de IA intercambiables: Gemini (capa gratuita) o Claude (de pago, por API)."""
import httpx
from anthropic import Anthropic, AnthropicError
from fastapi import HTTPException

from .config import settings


class LLMError(Exception):
    pass


def _gemini(system: str, text: str, image_b64: str | None) -> str:
    parts: list[dict] = []
    if image_b64:
        parts.append({"inlineData": {"mimeType": "image/webp", "data": image_b64}})
    parts.append({"text": text})
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"parts": parts}],
        "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 600},
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent"
    try:
        r = httpx.post(url, json=body, headers={"x-goog-api-key": settings.gemini_api_key}, timeout=30)
        r.raise_for_status()
        return "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"])
    except (httpx.HTTPError, KeyError, IndexError) as e:
        raise LLMError(e.__class__.__name__)


def _claude(system: str, text: str, image_b64: str | None) -> str:
    content: list[dict] = []
    if image_b64:
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/webp", "data": image_b64}})
    content.append({"type": "text", "text": text})
    try:
        msg = Anthropic(api_key=settings.anthropic_api_key).messages.create(
            model=settings.ai_model, max_tokens=600, system=system, messages=[{"role": "user", "content": content}]
        )
    except AnthropicError as e:
        raise LLMError(e.__class__.__name__)
    return "".join(b.text for b in msg.content if b.type == "text")


def complete(system: str, text: str, image_b64: str | None = None) -> str:
    """Devuelve el texto del modelo. Elige proveedor por AI_PROVIDER, o el que tenga clave."""
    provider = settings.ai_provider
    if provider == "auto":
        provider = "gemini" if settings.gemini_api_key else "claude" if settings.anthropic_api_key else ""
    if provider == "gemini" and settings.gemini_api_key:
        fn = _gemini
    elif provider == "claude" and settings.anthropic_api_key:
        fn = _claude
    else:
        raise HTTPException(503, "AI is not configured (set GEMINI_API_KEY or ANTHROPIC_API_KEY)")
    try:
        return fn(system, text, image_b64)
    except LLMError as e:
        raise HTTPException(502, f"AI request failed: {e}")
