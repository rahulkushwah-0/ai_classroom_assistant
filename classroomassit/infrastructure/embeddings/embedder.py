from __future__ import annotations

from typing import Iterable, List

from sentence_transformers import SentenceTransformer


_model = SentenceTransformer("all-MiniLM-L6-v2")


def embed_texts(texts: Iterable[str]) -> List[list[float]]:
    """Encode texts using the shared SentenceTransformer model."""

    return _model.encode(list(texts))

