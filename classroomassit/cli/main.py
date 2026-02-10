from __future__ import annotations

import argparse
from typing import NoReturn

from classroomassit.application.admin_service import run_admin_menu
from classroomassit.application.classroom_service import create_default_service
from classroomassit.application.training_service import train_faiss
from classroomassit.infrastructure.speech.stt import listen
from classroomassit.infrastructure.speech.tts import speak


def _cmd_run() -> None:
    service = create_default_service(listen=listen, speak=speak)
    service.run_interactive_session()


def _cmd_train() -> None:
    train_faiss()


def _cmd_admin() -> None:
    run_admin_menu()


def main(argv: list[str] | None = None) -> NoReturn:
    parser = argparse.ArgumentParser(prog="classroomassit")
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

