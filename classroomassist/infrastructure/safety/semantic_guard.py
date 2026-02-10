from __future__ import annotations

from typing import List

import numpy as np

from classroomassist.core.interfaces import SafetyGuard
from classroomassist.infrastructure.embeddings.embedder import embed_texts
from classroomassist.infrastructure.persistence.vector_store import search


class SemanticSafetyGuard(SafetyGuard):
    def __init__(self, similarity_threshold: float = 0.30):
        self.similarity_threshold = similarity_threshold

    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(a / norm_a, b / norm_b))

    def validate_input(self, text: str) -> bool:
        """
        Check if the input text is semantically relevant to the known context (vector store).
        """
        if not text.strip():
            return False

        q_vec = embed_texts([text])[0]
        # Query for top 3 similar chunks
        results: List[dict] = search(np.array([q_vec], dtype="float32"), k=3)

        if not results:
            return False

        for r in results:
            chunk_text: str = r["text"]
            chunk_vec = embed_texts([chunk_text])[0]
            sim = self._cosine_similarity(q_vec, chunk_vec)

            if sim >= self.similarity_threshold:
                return True

        return False

    def validate_output(self, text: str) -> bool:
        """
        Passthrough for now, but could be used to check for blocked words or PII.
        """
        return True
