from __future__ import annotations

import time
from typing import Callable


def run_session(
    teach_fn: Callable[[], None],
    qa_fn: Callable[[], bool],
    speak: Callable[[str], None],
    qa_duration_minutes: int = 10,
) -> None:
    """
    Orchestrate a single class session consisting of a teaching phase
    followed by an interactive Q&A phase.
    """

    speak("Teaching session started")
    teach_fn()

    speak("Question and answer session started")
    start = time.time()
    max_time = qa_duration_minutes * 60

    while time.time() - start < max_time:
        if not qa_fn():
            break

    speak("Class session completed")

