"""Tests for LLM backend abstraction."""

import json

import pytest

from requirement_architect.engine.llm_backend import MockBackend


class TestMockBackend:
    def test_returns_queued_responses(self):
        backend = MockBackend([{"a": 1}, {"b": 2}])
        r1 = json.loads(backend.complete("sys", "user1"))
        r2 = json.loads(backend.complete("sys", "user2"))
        assert r1 == {"a": 1}
        assert r2 == {"b": 2}

    def test_raises_when_empty(self):
        backend = MockBackend()
        with pytest.raises(RuntimeError, match="no more responses"):
            backend.complete("sys", "user")

    def test_tracks_call_count(self):
        backend = MockBackend([{"a": 1}])
        assert backend.call_count == 0
        backend.complete("sys", "user")
        assert backend.call_count == 1

    def test_tracks_call_history(self):
        backend = MockBackend([{"a": 1}])
        backend.complete("system prompt", "user prompt")
        assert backend.call_history[0] == ("system prompt", "user prompt")

    def test_add_response(self):
        backend = MockBackend()
        backend.add_response({"x": 1})
        result = json.loads(backend.complete("sys", "user"))
        assert result == {"x": 1}
