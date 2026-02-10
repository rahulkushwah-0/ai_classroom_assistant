from __future__ import annotations

from fastapi import FastAPI

from classroomassist.application.training_service import train_faiss


def create_app() -> FastAPI:
    """
    Web application factory for FastAPI integration.

    Routes are intentionally thin and delegate to application services.
    """

    app = FastAPI(title="classroomassist", version="0.1.0")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/train")
    def train() -> dict[str, str]:
        train_faiss()
        return {"status": "training_started"}

    return app

