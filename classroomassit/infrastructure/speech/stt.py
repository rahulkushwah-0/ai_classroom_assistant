from __future__ import annotations

import time
from typing import Optional

import speech_recognition as sr


_recognizer = sr.Recognizer()


def listen(timeout: int = 5, phrase_time_limit: int = 6) -> Optional[str]:
    """
    Listen from the default microphone and return lower-cased text.

    This is a thin wrapper over the SpeechRecognition library and is
    intentionally resilient to transient errors.
    """

    while True:
        try:
            with sr.Microphone() as source:
                print("🎤 Listening...")
                _recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = _recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit,
                )

            text = _recognizer.recognize_google(audio)
            print("🗣 Heard:", text)
            return text.lower()

        except sr.WaitTimeoutError:
            print("⏳ No speech detected, retrying...")
            continue
        except sr.UnknownValueError:
            print("❌ Could not understand, retrying...")
            continue
        except sr.RequestError as e:
            print("❌ Speech service error:", e)
            time.sleep(2)
            continue

