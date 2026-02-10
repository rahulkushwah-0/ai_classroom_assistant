from __future__ import annotations

from typing import List

import numpy as np

from classroomassist.infrastructure.embeddings.embedder import embed_texts
from classroomassist.infrastructure.persistence.vector_store import search


SIMILARITY_THRESHOLD: float = 0.30


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    return float(np.dot(a, b))


def is_allowed(question: str, k: int = 3) -> bool:
    """
    Check whether a question is semantically close to trained content.

    The function uses the shared embedding model and FAISS index provided
    by the infrastructure layer but exposes a simple boolean decision
    to callers in the application layer.
    """

    if not question.strip():
        return False

    q_vec: np.ndarray = embed_texts([question])[0]
    results: List[dict] = search(np.array([q_vec], dtype="float32"), k=k)

    if not results:
        return False

    for r in results:
        chunk_text: str = r["text"]
        chunk_vec = embed_texts([chunk_text])[0]
        sim = _cosine_similarity(q_vec, chunk_vec)

        if sim >= SIMILARITY_THRESHOLD:
            return True

    return False

