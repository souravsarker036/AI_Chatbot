import httpx

from app.config import get_openrouter_settings

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


class LLMError(Exception):
    """AI service er kono somossa hole eta ashe."""


def generate_answer(messages, api_key=None, model=None, post=httpx.post) -> str:
    """OpenRouter ke message pathay, AI er uttor text hishebe ferot dey."""
    settings = get_openrouter_settings()
    api_key = api_key or settings["api_key"]
    model = model or settings["model"]

    if not api_key:
        raise LLMError("OPENROUTER_API_KEY is not set in backend/.env")

    try:
        response = post(
            OPENROUTER_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            json={"model": model, "messages": messages},
            timeout=60,
        )
    except httpx.HTTPError as exc:
        raise LLMError("Could not reach the AI service") from exc

    if response.status_code != 200:
        raise LLMError(f"AI service returned error {response.status_code}")

    try:
        content = response.json()["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise LLMError("Unexpected response from the AI service") from exc

    if not content or not content.strip():
        raise LLMError("The AI service returned an empty answer")
    return content.strip()