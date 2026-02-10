from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from classroomassist.config.settings import ClassroomSettings, get_settings
from classroomassist.core.interfaces import LLMProvider, PromptManager, SafetyGuard
from classroomassist.core.session import run_session
from classroomassist.core.teaching import teach_chapter
from classroomassist.infrastructure.embeddings.embedder import embed_texts
from classroomassist.infrastructure.persistence.vector_store import search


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
    llm_provider: LLMProvider
    prompt_manager: PromptManager
    safety_guard: SafetyGuard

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

    def qa(self, subject_hint: str) -> bool:
        q = self.listen()
        if not q:
            return True

        if "end" in q or "stop" in q:
            self.speak("Question session ended")
            return False

        # Use injected SafetyGuard
        if not self.safety_guard.validate_input(q):
            self.speak("Please ask a question related to the subject")
            return True

        # Use FAISS directly to build context.
        # Ideally this should be abstracted behind a KnowledgeBase interface too,
        # but for this refactor we focus on LLM/Safety/Config.
        q_vec = embed_texts([q])
        results = search(q_vec, k=3)
        context = "\n\n".join(r["text"] for r in results)

        # Use Prompt Manager
        prompt = self.prompt_manager.get_prompt(
            "ai_teacher",
            context=context,
            question=q
        )

        # Use LLM Provider
        # Note: ai_teacher prompt template currently includes context and question,
        # so we might pass empty context to generate if the prompt is fully formed,
        # OR we rely on the provider to format it.
        # Our LLMProvider.generate(prompt, context) signature assumes context is separate.
        # Let's align: The PromptManager returns a "system prompt" or "instruction".
        # If the template includes the question, then 'generate' receives a full payload?
        #
        # Let's adjust usage:
        # LLMProvider.generate expects (prompt, context).
        # Our `ai_teacher` template has placeholders for {{context}} and {{question}}.
        # This implies the template IS the full prompt.
        #
        # To strictly follow the interface `generate(prompt, context)`:
        # We can pass the rendered template as `prompt` and empty string as `context`,
        # OR we change strictly how we use the template.
        #
        # Let's use the template to generate the CORE instruction + context, 
        # and pass that as 'prompt' to the provider.
        
        answer = self.llm_provider.generate(prompt=prompt, context="")
        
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

