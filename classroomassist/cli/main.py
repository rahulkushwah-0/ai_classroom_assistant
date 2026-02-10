from __future__ import annotations

import argparse
from typing import NoReturn

from classroomassist.application.admin_service import run_admin_menu
from classroomassist.application.classroom_service import ClassroomService
from classroomassist.application.training_service import train_faiss
from classroomassist.config.settings import get_settings
from classroomassist.infrastructure.llm.providers import create_llm_provider
from classroomassist.infrastructure.prompts.manager import FilePromptManager
from classroomassist.infrastructure.safety.semantic_guard import SemanticSafetyGuard
from classroomassist.infrastructure.speech.stt import listen
from classroomassist.infrastructure.speech.tts import speak


def _cmd_run() -> None:
    settings = get_settings()
    llm_provider = create_llm_provider(settings)
    prompt_manager = FilePromptManager()
    safety_guard = SemanticSafetyGuard()

    service = ClassroomService(
        settings=settings,
        listen=listen,
        speak=speak,
        llm_provider=llm_provider,
        prompt_manager=prompt_manager,
        safety_guard=safety_guard,
    )
    service.run_interactive_session()


def _cmd_train() -> None:
    train_faiss()


def _cmd_admin() -> None:
    run_admin_menu()


def main(argv: list[str] | None = None) -> NoReturn:
    parser = argparse.ArgumentParser(prog="classroomassist")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("run", help="Run interactive classroom session")
    sub.add_parser("train", help="Train FAISS index from training data")
    sub.add_parser("admin", help="Run admin menu to manage classes/subjects/chapters")

    args = parser.parse_args(argv)

    if args.command == "run":
        _cmd_run()
    elif args.command == "train":
        _cmd_train()
    elif args.command == "admin":
        _cmd_admin()
    else:  # pragma: no cover - defensive
        parser.error(f"Unknown command: {args.command}")

