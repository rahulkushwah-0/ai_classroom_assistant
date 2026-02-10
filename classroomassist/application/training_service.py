from __future__ import annotations

from typing import List, Dict

import numpy as np

from classroomassist.config.settings import ClassroomSettings, get_settings
from classroomassist.infrastructure.embeddings.embedder import embed_texts
from classroomassist.infrastructure.persistence.text_loader import load_txt_files
from classroomassist.infrastructure.persistence.vector_store import save_faiss


def train_faiss(settings: ClassroomSettings | None = None) -> None:
    """
    Train the FAISS index from textbook data under ``training_data_dir``.
    """

    settings = settings or get_settings()
    base_path = settings.resolve_training_data_dir()

    docs: List[Dict[str, str]] = load_txt_files(base_path)
    if not docs:
        print("❌ No training data found")
        return

    all_chunks: list[str] = []
    metadatas: list[dict] = []

    for doc in docs:
        text = doc["text"]
        # Simple fixed-size chunks; could be made configurable.
        chunk_size = 500
        overlap = 50
        start = 0
        while start < len(text):
            end = start + chunk_size
            ch = text[start:end]
            all_chunks.append(ch)
            metadatas.append(
                {
                    "text": ch,
                    "source": doc["source"],
                    "class_path": str(base_path),
                }
            )
            start += chunk_size - overlap

    if not all_chunks:
        print("❌ No text chunks generated")
        return

    embeddings = embed_texts(all_chunks)
    embeddings_arr = np.array(embeddings, dtype="float32")
    save_faiss(embeddings_arr, metadatas)

    print("✅ FAISS training completed")

