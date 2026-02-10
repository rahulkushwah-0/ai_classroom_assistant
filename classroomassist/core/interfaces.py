from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict


class LLMProvider(ABC):
    """
    Abstract interface for LLM backends.
    """

    @abstractmethod
    def generate(self, prompt: str, context: str) -> str:
        """
        Generate a response from the LLM based on the prompt and context.
        """
        pass


class PromptManager(ABC):
    """
    Abstract interface for managing prompts.
    """

    @abstractmethod
    def get_prompt(self, name: str, **kwargs: Any) -> str:
        """
        Retrieve and render a prompt template by name.
        """
        pass


class SafetyGuard(ABC):
    """
    Abstract interface for input/output safety validation.
    """

    @abstractmethod
    def validate_input(self, text: str) -> bool:
        """
        Check if the input text is safe to process.
        """
        pass

    @abstractmethod
    def validate_output(self, text: str) -> bool:
        """
        Check if the output text is safe to display/speak.
        """
        pass
