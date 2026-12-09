"""Optional OpenAI-compatible chat-completions provider.

No provider is required for the free template-based studio. Configure a compatible
endpoint and model to enable AI-assisted drafts. Secrets remain server-side.
"""
import os

import httpx


class AIProviderNotConfigured(RuntimeError):
    pass


class AIProviderError(RuntimeError):
    pass


def provider_status() -> dict:
    base_url = os.getenv("AI_BASE_URL", "").strip()
    model = os.getenv("AI_MODEL", "").strip()
    configured = bool(base_url and model)
    return {
        "configured": configured,
        "provider_type": "openai_compatible" if configured else None,
        "model": model if configured else None,
        "api_key_configured": bool(os.getenv("AI_API_KEY", "").strip()),
        "notice": (
            "AI provider is configured. Verify provider availability and billing separately."
            if configured else
            "No external AI provider configured. Template-based tools remain available."
        ),
    }


async def generate_text(system_prompt: str, user_prompt: str) -> str:
    status = provider_status()
    if not status["configured"]:
        raise AIProviderNotConfigured(
            "Set AI_BASE_URL and AI_MODEL in server environment to enable AI drafts."
        )

    base_url = os.getenv("AI_BASE_URL", "").strip().rstrip("/")
    model = os.getenv("AI_MODEL", "").strip()
    api_key = os.getenv("AI_API_KEY", "").strip()
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.7,
    }
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(45.0, connect=10.0)) as client:
            response = await client.post(
                f"{base_url}/chat/completions", json=payload, headers=headers
            )
            response.raise_for_status()
            data = response.json()
        text = data["choices"][0]["message"]["content"]
        if not isinstance(text, str) or not text.strip():
            raise AIProviderError("The AI provider returned an empty response.")
        return text.strip()
    except AIProviderError:
        raise
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError):
        raise AIProviderError(
            "The AI provider request failed. Check the endpoint, model, credentials, and provider logs."
        ) from None
