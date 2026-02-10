from __future__ import annotations

import os
from typing import Any, Dict

import requests
import openai

from classroomassist.core.interfaces import LLMProvider
from classroomassist.config.settings import ClassroomSettings


class OllamaProvider(LLMProvider):
    def __init__(self, base_url: str = "http://localhost:11434/api/generate", model: str = "llama3"):
        self.base_url = base_url
        self.model = model

    def generate(self, prompt: str, context: str) -> str:
        # Construct the full prompt compatible with Ollama's expectation
        # typically similar to the "system + user" message format but in a single block for generate endpoint
        full_prompt = f"""
{prompt}

CONTEXT:
{context}
"""
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
        }

        try:
            response = requests.post(self.base_url, json=payload, timeout=120)
            response.raise_for_status()
            return response.json().get("response", "").strip()
        except Exception as e:
            # In a real app we might log this or re-raise strict custom exceptions
            return f"Error calling Ollama: {e}"


class OpenAIProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        self.api_key = api_key
        self.model = model
        openai.api_key = self.api_key

    def generate(self, prompt: str, context: str) -> str:
        try:
            res = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": prompt}, # System instruction is the prompt/persona
                    {"role": "user", "content": f"Context:\n{context}"}, # User provides the context/question wrapper
                ],
                temperature=0.2,
            )
            return res.choices[0].message.content.strip()
        except Exception as e:
            return f"Error calling OpenAI: {e}"


class HybridProvider(LLMProvider):
    """
    Tries Ollama first, falls back to OpenAI if Ollama fails or returns specific error markers.
    """
    def __init__(self, ollama: OllamaProvider, openai: OpenAIProvider):
        self.ollama = ollama
        self.openai = openai

    def generate(self, prompt: str, context: str) -> str:
        # Try Ollama
        result = self.ollama.generate(prompt, context)
        
        # Simple heuristic to determine failure/fallback need
        # In a real system, we'd check for connection exceptions explicitly vs model refusal
        if "Error calling Ollama" in result or "not in this chapter" in result.lower():
             # Fallback
             return self.openai.generate(prompt, context)
        
        return result


def create_llm_provider(settings: ClassroomSettings) -> LLMProvider:
    ollama = OllamaProvider()
    
    # Only create OpenAI provider if key is available, or require it?
    # For now, we allow it to be None if not using it, but Hybrid needs it.
    api_key = settings.openai_api_key or os.getenv("OPENAI_API_KEY", "")
    openai_p = OpenAIProvider(api_key=api_key) if api_key else None

    if settings.llm_mode == "ollama":
        return ollama
    elif settings.llm_mode == "online":
         if not openai_p:
             raise ValueError("OpenAI API key missing for online mode")
         return openai_p
    else:
        # Hybrid default
        if not openai_p:
            # Fallback to just Ollama if no key, but ideally should warn
            return ollama
        return HybridProvider(ollama, openai_p)
