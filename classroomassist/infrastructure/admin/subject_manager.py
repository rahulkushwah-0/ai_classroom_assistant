from __future__ import annotations

from typing import Iterable

from classroomassist.infrastructure.admin.class_manager import _load_raw, _save_raw


def add_subject(cls: str, subject: str) -> None:
    data = _load_raw()
    data.setdefault(cls, {})[subject] = data.get(cls, {}).get(subject, [])
    _save_raw(data)
    print("Subject added")


def list_subjects(cls: str) -> Iterable[str]:
    data = _load_raw()
    return data.get(cls, {}).keys()

