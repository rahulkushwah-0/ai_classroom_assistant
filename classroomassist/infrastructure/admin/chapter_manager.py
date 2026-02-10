from __future__ import annotations

from pathlib import Path

from classroomassist.config.settings import get_settings
from classroomassist.infrastructure.admin.class_manager import _load_raw, _save_raw


def add_chapter(cls: str, subject: str, chapter: str, content: str) -> None:
    settings = get_settings()
    base = settings.resolve_training_data_dir()
    path: Path = base / cls / subject / "books"
    path.mkdir(parents=True, exist_ok=True)

    file_path = path / f"{chapter}.txt"
    file_path.write_text(content, encoding="utf-8")

    data = _load_raw()
    data.setdefault(cls, {}).setdefault(subject, []).append(chapter)
    _save_raw(data)

    print("Chapter added")

