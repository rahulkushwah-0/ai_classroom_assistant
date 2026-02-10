from __future__ import annotations

import threading
from typing import Protocol

import pyttsx3


class Speaker(Protocol):
    def __call__(self, text: str) -> None:  # pragma: no cover - protocol
        ...


_engine = pyttsx3.init(driverName="sapi5")
_engine.setProperty("rate", 150)
_engine.setProperty("volume", 1.0)
_engine.setProperty("voice", _engine.getProperty("voices")[0].id)

_lock = threading.Lock()


def speak(text: str) -> None:
    """Thread-safe text-to-speech output."""

    if not text:
        return

    with _lock:
        print("🧑‍🏫 AI:", text)
        _engine.say(text)
        _engine.runAndWait()

