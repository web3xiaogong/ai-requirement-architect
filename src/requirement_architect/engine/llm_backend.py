"""LLM backend abstraction — supports multiple providers."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from typing import Any


class LLMBackend(ABC):
    """Abstract LLM backend interface."""

    @abstractmethod
    def complete(self, system_prompt: str, user_prompt: str) -> str:
        """Send a completion request and return raw JSON string.

        Args:
            system_prompt: System-level instruction.
            user_prompt: User-level input.

        Returns:
            Raw response content string (expected to be valid JSON).
        """
        ...


class OpenAIBackend(LLMBackend):
    """OpenAI-compatible backend (works with OpenAI, Azure, local proxies)."""

    def __init__(self, client: Any = None, model: str = "gpt-4o"):
        self._client = client
        self._model = model

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        from openai import OpenAI
        self._client = OpenAI()
        return self._client

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        client = self._get_client()
        response = client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        if not content:
            raise RuntimeError("LLM returned empty response")
        return content


class AnthropicBackend(LLMBackend):
    """Anthropic Claude backend."""

    def __init__(self, client: Any = None, model: str = "claude-sonnet-4-20250514"):
        self._client = client
        self._model = model

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        from anthropic import Anthropic
        self._client = Anthropic()
        return self._client

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        client = self._get_client()
        # Ask Claude to output JSON by wrapping the instruction
        response = client.messages.create(
            model=self._model,
            max_tokens=4096,
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )
        content = response.content[0].text
        if not content:
            raise RuntimeError("LLM returned empty response")
        # Extract JSON if wrapped in markdown code block
        if "```json" in content:
            start = content.index("```json") + 7
            end = content.index("```", start)
            content = content[start:end].strip()
        elif "```" in content:
            start = content.index("```") + 3
            end = content.index("```", start)
            content = content[start:end].strip()
        return content


class MockBackend(LLMBackend):
    """Mock backend for testing — returns predetermined responses."""

    def __init__(self, responses: list[dict] | None = None):
        """
        Args:
            responses: List of dicts to return in sequence. Each complete()
                       call pops the first item. If empty, raises RuntimeError.
        """
        self._responses: list[dict] = list(responses or [])
        self._call_history: list[tuple[str, str]] = []

    def add_response(self, response: dict) -> None:
        self._responses.append(response)

    @property
    def call_count(self) -> int:
        return len(self._call_history)

    @property
    def call_history(self) -> list[tuple[str, str]]:
        return self._call_history

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        self._call_history.append((system_prompt, user_prompt))
        if not self._responses:
            raise RuntimeError("MockBackend: no more responses queued")
        return json.dumps(self._responses.pop(0), ensure_ascii=False)
