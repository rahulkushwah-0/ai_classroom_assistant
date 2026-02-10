from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from classroomassit.config.settings import ClassroomSettings, get_settings
from classroomassit.core.session import run_session
from classroomassit.core.subject_guard import is_allowed as is_subject_allowed
from classroomassit.core.teaching import teach_chapter
from classroomassit.infrastructure.llm.client import ask_llm
from classroomassit.infrastructure.persistence.vector_store import search


SpeechIn = Callable[[], str]
SpeechOut = Callable[[str], None]


@dataclass
class ClassroomService:
    """
    High-level application service orchestrating a classroom session.
    """

    settings: ClassroomSettings
    listen: SpeechIn
    speak: SpeechOut

    def choose_class(self) -> str:
        base_path = self.settings.resolve_training_data_dir()
        classes = [
            d.name
            for d in base_path.iterdir()
            if d.is_dir()
        ]
        if not classes:
            self.speak("No classes found in training data.")
            raise FileNotFoundError("No classes found")

        self.speak("Available classes are:")
        for cls in classes:
            self.speak(cls.replace("_", " "))

        while True:
            self.speak("Say class name")
            spoken = self.listen().replace(" ", "_").lower()
            matches = [c for c in classes if c.lower() == spoken]
            if matches:
                return matches[0]
            self.speak("Class not found. Try again.")

    def choose_subject(self, selected_class: str) -> str:
        class_path = self.settings.resolve_training_data_dir() / selected_class
        subjects = [
            d.name
            for d in class_path.iterdir()
            if d.is_dir()
        ]
        if not subjects:
            self.speak(f"No subjects found in {selected_class}.")
            raise FileNotFoundError("No subjects found")

        self.speak("Available subjects are:")
        for sub in subjects:
            self.speak(sub)

        while True:
            self.speak("Say subject name")
            spoken = self.listen().strip().lower()
            subject_map = {s.lower(): s for s in subjects}
            if spoken in subject_map:
                return subject_map[spoken]
            self.speak("Subject not found. Try again.")

    def choose_chapter(self, selected_class: str, selected_subject: str) -> Path:
        base = (
            self.settings.resolve_training_data_dir()
            / selected_class
            / selected_subject
            / "books"
        )
        if not base.exists():
            self.speak("Book folder not found")
            raise FileNotFoundError(str(base))

        files = [f for f in base.iterdir() if f.suffix == ".txt"]
        if not files:
            self.speak("No chapters found")
            raise FileNotFoundError("No chapters found")

        self.speak("Available chapters are:")
        chapter_map: dict[str, Path] = {}
        for f in files:
            name = f.stem
            self.speak(name)
            chapter_map[name.replace(" ", "").lower()] = f

        while True:
            self.speak("Say chapter name")
            spoken = self.listen().replace(" ", "").lower()
            if spoken in chapter_map:
                return chapter_map[spoken]
            self.speak("Chapter not found. Try again.")

    def qa(self, subject_hint: Optional[str] = None) -> bool:
        q = self.listen()
        if not q:
            return True

        if "end" in q or "stop" in q:
            self.speak("Question session ended")
            return False

        if not is_subject_allowed(q):
            self.speak("Please ask a question related to the subject")
            return True

        # Use FAISS directly to build context.
        from classroomassit.infrastructure.embeddings.embedder import embed_texts

        q_vec = embed_texts([q])
        results = search(q_vec, k=3)
        context = "\n\n".join(r["text"] for r in results)

        answer = ask_llm(q, context)
        self.speak(answer)
        return True

    def run_interactive_session(self) -> None:
        self.speak("Say start class or exit system")
        while True:
            cmd = self.listen().strip().lower()

            if "exit" in cmd:
                self.speak("System shutting down")
                break

            if "start" in cmd:
                selected_class = self.choose_class()
                selected_subject = self.choose_subject(selected_class)
                chapter_path = self.choose_chapter(selected_class, selected_subject)

                self.speak(f"Starting {selected_class} - {selected_subject} class")

                run_session(
                    teach_fn=lambda: teach_chapter(chapter_path, self.speak),
                    qa_fn=lambda: self.qa(selected_subject),
                    speak=self.speak,
                )
                self.speak("Say start class or exit system")


def create_default_service(
    listen: SpeechIn,
    speak: SpeechOut,
    settings: ClassroomSettings | None = None,
) -> ClassroomService:
    return ClassroomService(settings=settings or get_settings(), listen=listen, speak=speak)

