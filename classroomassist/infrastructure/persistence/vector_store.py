from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Tuple

import faiss
import numpy as np

from classroomassist.config.settings import get_settings


_index = None
_metadata: List[Dict[str, Any]] | None = None


def _paths() -> Tuple[Path, Path]:
    settings = get_settings()
    data_dir = settings.resolve_data_dir()
    index_path = data_dir / "faiss.index"
    meta_path = data_dir / "metadata.json"
    return index_path, meta_path


def save_faiss(embeddings: np.ndarray, metadatas: List[Dict[str, Any]]) -> None:
    if len(embeddings) != len(metadatas):
        raise ValueError("Embeddings and metadata size mismatch")

    index_path, meta_path = _paths()
    os.makedirs(index_path.parent, exist_ok=True)

    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    faiss.write_index(index, str(index_path))

    with meta_path.open("w", encoding="utf-8") as f:
        json.dump(metadatas, f, ensure_ascii=False, indent=2)

    print(f"✅ FAISS saved ({index.ntotal} vectors)")


def _load_faiss() -> Tuple[faiss.Index, List[Dict[str, Any]]]:
    global _index, _metadata

    if _index is not None and _metadata is not None:
        return _index, _metadata

    index_path, meta_path = _paths()

    if not index_path.exists() or not meta_path.exists():
        raise FileNotFoundError("❌ FAISS not trained")

    _index = faiss.read_index(str(index_path))

    with meta_path.open("r", encoding="utf-8") as f:
        _metadata = json.load(f)

    return _index, _metadata


def search(query_vec: np.ndarray, k: int = 3) -> List[Dict[str, Any]]:
    index, metadata = _load_faiss()

    query_vec = np.array(query_vec, dtype="float32")
    if query_vec.ndim == 1:
        query_vec = query_vec.reshape(1, -1)

    k = min(k, index.ntotal)
    D, I = index.search(query_vec, k)

    results: List[Dict[str, Any]] = []
    for idx in I[0]:
        results.append(metadata[idx])

    return results

