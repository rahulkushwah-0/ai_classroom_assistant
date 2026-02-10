from __future__ import annotations

from pathlib import Path
from typing import Dict, List


def load_txt_files(base_path: Path) -> List[Dict[str, str]]:
    docs: List[Dict[str, str]] = []
    for path in base_path.rglob("*.txt"):
        docs.append({"text": path.read_text(encoding="utf-8"), "source": str(path)})
    return docs

