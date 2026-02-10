from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any, List

from classroomassist.config.settings import get_settings


def _file() -> Path:
    settings = get_settings()
    return settings.resolve_data_dir() / "structure.json"


def _load_raw() -> Dict[str, Any]:
    path = _file()
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _save_raw(data: Dict[str, Any]) -> None:
    path = _file()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def add_class(name: str) -> None:
    data = _load_raw()
    data.setdefault(name, {})
    _save_raw(data)
    print("Class added")


def list_classes() -> List[str]:
    data = _load_raw()
    return list(data.keys())

