from __future__ import annotations

import os
from typing import Any, Dict, Literal, Optional

import requests

from classroomassist.config.settings import get_settings
from classroomassist.infrastructure.llm.ollama_check import is_ollama_running


OLLAMA_MODEL = "llama3"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()


def _ollama_url() -> str:
    # Settings may be extended later to support custom URLs.
    return "http://localhost:11434/api/generate"


def ollama_llm(question: str, context: str) -> str:
    """
    Query Ollama server with the given question and context.
    """

    if not is_ollama_running():
        return "Ollama server is not running. Please start it with 'ollama serve'."

    payload: Dict[str, Any] = {
        "model": OLLAMA_MODEL,
        "prompt": f"""
You are an AI teacher.
Answer ONLY from the textbook context.
If the answer is not in the context, say "Not in this chapter."

CONTEXT:
{context}

QUESTION:
{question}
""",
        "stream": False,
    }

    try:
        response = requests.post(_ollama_url(), json=payload, timeout=120)
        response.raise_for_status()
        return response.json().get("response", "").strip()
    except requests.HTTPError as e:
        return f"Ollama HTTP error: {e}"
    except requests.ConnectionError:
        return "Cannot connect to Ollama server."
    except requests.Timeout:
        return "Ollama server request timed out."
    except Exception as e:  # pragma: no cover - defensive
        return f"Ollama unknown error: {e}"


def online_llm(question: str, context: str) -> str:
    """
    Fallback to OpenAI GPT if API key exists.
    """

    import openai

    if not OPENAI_API_KEY:
        return "OpenAI API key not found."

    openai.api_key = OPENAI_API_KEY

    try:
        res = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": context},
                {"role": "user", "content": question},
            ],
            temperature=0.2,
        )
        return res.choices[0].message.content.strip()
    except Exception as e:  # pragma: no cover - network error
        return f"OpenAI error: {e}"


LLMMode = Literal["ollama", "online", "hybrid"]


def _get_mode(default: LLMMode = "hybrid") -> LLMMode:
    settings = get_settings()
    mode = getattr(settings, "llm_mode", default)
    if mode not in ("ollama", "online", "hybrid"):
        return default
    return mode  # type: ignore[return-value]


def ask_llm(
    question: str,
    context: str,
    mode: Optional[LLMMode] = None,
) -> str:
    """
    LLM access with selectable mode:

    - "ollama": offline Ollama only
    - "online": OpenAI API only
    - "hybrid": Ollama first, then OpenAI fallback
    """

    effective_mode: LLMMode = mode or _get_mode()

    if effective_mode == "ollama":
        return ollama_llm(question, context)

    if effective_mode == "online":
        return online_llm(question, context)

    # hybrid
    answer = ollama_llm(question, context)
    if "Not in this chapter." in answer or "error" in answer.lower():
        if OPENAI_API_KEY:
            answer = online_llm(question, context)
    return answer

