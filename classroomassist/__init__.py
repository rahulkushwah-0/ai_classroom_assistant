"""
Public package interface for classroomassist.

This module exposes the stable, high-level APIs that users are expected
to import from, while hiding internal implementation details.
"""

from .config.settings import ClassroomSettings, get_settings
from .web.app import create_app

__all__ = [
    "ClassroomSettings",
    "get_settings",
    "create_app",
]

