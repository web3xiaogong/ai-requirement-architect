"""Tests for the three-stage RequirementCompiler (unit tests with MockBackend)."""

import json

import pytest

from requirement_architect.engine.compiler import CompilationError, RequirementCompiler
from requirement_architect.engine.llm_backend import MockBackend
from requirement_architect.schema import SystemBlueprint
from tests.fixtures.sample_requirements import VALID_BLUEPRINT_DICT


def _make_stage_responses() -> list[dict]:
    """Build the 4 mock responses matching the 4 decompose steps."""
    bp = VALID_BLUEPRINT_DICT
    return [
        # Step 1: classify
        {
            "system_type": bp["system_type"],
            "business_goal": bp["business_goal"],
            "actors": bp["actors"],
        },
        # Step 2: extract_entities
        {
            "core_entities": bp["core_entities"],
            "constraints": bp["constraints"],
        },
        # Step 3: design_modules
        {
            "core_modules": bp["core_modules"],
            "data_flow": bp["data_flow"],
            "state_flow": bp["state_flow"],
        },
        # Step 4: assess_risks
        {
            "risk_points": bp["risk_points"],
            "api_drafts": bp["api_drafts"],
            "dev_tasks": bp["dev_tasks"],
            "open_questions": bp["open_questions"],
        },
    ]


class TestRequirementCompiler:
    def test_compile_returns_blueprint(self):
        backend = MockBackend(_make_stage_responses())
        compiler = RequirementCompiler(backend=backend)
        result = compiler.compile("Build a Telegram trading bot")
        assert isinstance(result, SystemBlueprint)
        assert result.system_type.value == "bot_service"

    def test_four_llm_calls_made(self):
        backend = MockBackend(_make_stage_responses())
        compiler = RequirementCompiler(backend=backend)
        compiler.compile("Build a Telegram trading bot")
        assert backend.call_count == 4

    def test_compile_to_dict(self):
        backend = MockBackend(_make_stage_responses())
        compiler = RequirementCompiler(backend=backend)
        result = compiler.compile_to_dict("Build something")
        assert isinstance(result, dict)
        assert "system_type" in result

    def test_compile_to_json(self):
        backend = MockBackend(_make_stage_responses())
        compiler = RequirementCompiler(backend=backend)
        result = compiler.compile_to_json("Build something")
        parsed = json.loads(result)
        assert parsed["system_type"] == "bot_service"

    def test_empty_requirement_raises(self):
        compiler = RequirementCompiler(backend=MockBackend())
        with pytest.raises(CompilationError, match="empty"):
            compiler.compile("")

    def test_whitespace_requirement_raises(self):
        compiler = RequirementCompiler(backend=MockBackend())
        with pytest.raises(CompilationError, match="empty"):
            compiler.compile("   ")

    def test_llm_error_raises_compilation_error(self):
        backend = MockBackend()  # No responses queued → will raise
        compiler = RequirementCompiler(backend=backend)
        with pytest.raises(CompilationError):
            compiler.compile("Build something")

    def test_invalid_json_from_llm_raises(self):
        class BrokenBackend(MockBackend):
            def complete(self, system_prompt: str, user_prompt: str) -> str:
                self._call_history.append((system_prompt, user_prompt))
                return "not valid json {{{"

        compiler = RequirementCompiler(backend=BrokenBackend())
        with pytest.raises(CompilationError, match="invalid JSON"):
            compiler.compile("Build something")

    def test_repair_triggered_on_crossref_error(self):
        """If initial assembly has cross-ref errors, repair should be attempted."""
        stages = _make_stage_responses()
        # Break a data_flow reference
        stages[2]["data_flow"] = [
            {
                "source": "Nonexistent",
                "target": "Chain Monitor",
                "data_type": "events",
                "description": "broken ref",
            },
            stages[2]["data_flow"][1],
            stages[2]["data_flow"][2],
        ]
        # Add a repair response (the 5th call) that returns the valid blueprint
        repair_response = VALID_BLUEPRINT_DICT.copy()
        stages.append(repair_response)

        backend = MockBackend(stages)
        compiler = RequirementCompiler(backend=backend)
        result = compiler.compile("Build a Telegram trading bot")
        # Should have made 5 calls (4 decompose + 1 repair)
        assert backend.call_count == 5
        assert isinstance(result, SystemBlueprint)
