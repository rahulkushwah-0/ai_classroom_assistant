from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class ClassroomSettings(BaseSettings):
    """
    Configuration for paths and runtime behaviour.
    """

    base_dir: Path = Path.cwd()
    training_data_dir: Path = Path("training_data")
    data_dir: Path = Path("data")
    # LLM mode: "ollama" for offline, "online" for OpenAI, "hybrid" for
    # ollama-first-then-online fallback.
    llm_mode: str = "hybrid"
    openai_api_key: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    def resolve_training_data_dir(self) -> Path:
        return (self.base_dir / self.training_data_dir).resolve()

    def resolve_data_dir(self) -> Path:
        return (self.base_dir / self.data_dir).resolve()


@lru_cache(maxsize=1)
def get_settings() -> ClassroomSettings:
    """
    Return singleton settings instance.
    """
    return ClassroomSettings()

