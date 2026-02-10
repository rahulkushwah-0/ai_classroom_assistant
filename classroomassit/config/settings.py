from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from functools import lru_cache


@dataclass
class ClassroomSettings:
    """
    Configuration for paths and runtime behaviour.

    Values are intentionally simple and file-system based so that the
    framework is not tightly coupled to environment variables or a
    specific deployment layout.
    """

    base_dir: Path = Path.cwd()
    training_data_dir: Path = Path("training_data")
    data_dir: Path = Path("data")
    # LLM mode: "ollama" for offline, "online" for OpenAI, "hybrid" for
    # ollama-first-then-online fallback.
    llm_mode: str = "hybrid"

    def resolve_training_data_dir(self) -> Path:
        return (self.base_dir / self.training_data_dir).resolve()

    def resolve_data_dir(self) -> Path:
        return (self.base_dir / self.data_dir).resolve()


@lru_cache(maxsize=1)
def get_settings() -> ClassroomSettings:
    """
    Return singleton settings instance.

    Callers can override values by creating their own `ClassroomSettings`
    and passing it directly to application services instead of using this
    helper.
    """

    return ClassroomSettings()

