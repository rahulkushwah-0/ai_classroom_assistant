from __future__ import annotations

import requests


def is_ollama_running(timeout: float = 2.0) -> bool:
    """
    Check if Ollama server is running.
    """

    try:
        response = requests.get("http://localhost:11434", timeout=timeout)
        return response.status_code in (200, 404)
    except requests.RequestException:
        return False

