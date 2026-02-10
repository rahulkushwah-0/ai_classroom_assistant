from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import yaml
from jinja2 import Template

from classroomassist.core.interfaces import PromptManager
from classroomassist.config.settings import get_settings


class FilePromptManager(PromptManager):
    def __init__(self, templates_path: Path | None = None):
        if templates_path is None:
            # Default to adjacent templates.yaml
            templates_path = Path(__file__).parent / "templates.yaml"
        
        self.templates_path = templates_path
        self._templates: Dict[str, str] = {}
        self._load_templates()

    def _load_templates(self) -> None:
        if not self.templates_path.exists():
            raise FileNotFoundError(f"Prompt templates not found at {self.templates_path}")
        
        with open(self.templates_path, "r", encoding="utf-8") as f:
            self._templates = yaml.safe_load(f)

    def get_prompt(self, name: str, **kwargs: Any) -> str:
        template_str = self._templates.get(name)
        if not template_str:
            raise KeyError(f"Prompt template '{name}' not found.")
        
        template = Template(template_str)
        return template.render(**kwargs)
