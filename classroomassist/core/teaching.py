from __future__ import annotations

import time
from pathlib import Path
from typing import Callable


def teach_chapter(
    chapter_path: Path,
    speak: Callable[[str], None],
    duration_minutes: int = 35,
) -> None:
    """
    Core teaching loop over a chapter file.

    This function is pure domain logic and delegates all audio output
    to the injected ``speak`` callable.
    """

    speak("Teaching chapter now")

    try:
        text = chapter_path.read_text(encoding="utf-8").strip()
    except Exception:
        speak("Error reading chapter file")
        return

    if not text:
        speak("Chapter file is empty")
        return

    chunks = text.split("\n")
    if len(chunks) < 3:
        chunks = [text[i : i + 400] for i in range(0, len(text), 400)]

    start_time = time.time()
    max_time = duration_minutes * 60

    for chunk in chunks:
        if time.time() - start_time > max_time:
            break

        chunk = chunk.strip()
        if not chunk:
            continue

        speak(chunk)
        time.sleep(0.8)

    speak("Teaching session completed")

