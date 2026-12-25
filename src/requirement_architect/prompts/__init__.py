"""Prompt management — versioned prompt templates for the compilation pipeline."""

from __future__ import annotations

from pathlib import Path

_PROMPTS_DIR = Path(__file__).parent
_DEFAULT_VERSION = "v1"


def load_prompt(name: str, version: str = _DEFAULT_VERSION) -> str:
    """Load a prompt template by name and version.

    Args:
        name: Prompt file name without extension (e.g., 'classify').
        version: Prompt version directory (default 'v1').

    Returns:
        Prompt text content.
    """
    path = _PROMPTS_DIR / version / f"{name}.txt"
    if not path.exists():
        raise FileNotFoundError(f"Prompt not found: {path}")
    return path.read_text(encoding="utf-8")
