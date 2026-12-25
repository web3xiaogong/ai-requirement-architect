"""Tests for the repair module."""

import pytest

from requirement_architect.engine.llm_backend import MockBackend
from requirement_architect.engine.repair import RepairError, repair_blueprint
from requirement_architect.engine.validator import BlueprintValidator
from requirement_architect.schema import SystemBlueprint
from tests.fixtures.sample_requirements import (
    INVALID_CROSSREF_BLUEPRINT_DICT,
    VALID_BLUEPRINT_DICT,
)


@pytest.fixture
def validator():
    return BlueprintValidator()


class TestRepairBlueprint:
    def test_repair_fixes_crossref(self, validator):
        """Repair should fix invalid cross-references when LLM returns correct data."""
        backend = MockBackend([VALID_BLUEPRINT_DICT])
        result = repair_blueprint(
            blueprint_dict=INVALID_CROSSREF_BLUEPRINT_DICT,
            errors=["data_flow source 'NonExistent Module' not found"],
            backend=backend,
            validator=validator,
        )
        assert isinstance(result, SystemBlueprint)
        assert backend.call_count == 1

    def test_repair_fails_after_max_rounds(self, validator):
        """Repair should raise after exhausting max_rounds if LLM keeps returning bad data."""
        bad_response = {**INVALID_CROSSREF_BLUEPRINT_DICT}
        backend = MockBackend([bad_response, bad_response])
        with pytest.raises(RepairError, match="Repair failed"):
            repair_blueprint(
                blueprint_dict=INVALID_CROSSREF_BLUEPRINT_DICT,
                errors=["data_flow source 'NonExistent Module' not found"],
                backend=backend,
                validator=validator,
                max_rounds=2,
            )

    def test_repair_prompt_contains_errors(self, validator):
        """Repair prompt sent to LLM should include the error messages."""
        backend = MockBackend([VALID_BLUEPRINT_DICT])
        repair_blueprint(
            blueprint_dict=INVALID_CROSSREF_BLUEPRINT_DICT,
            errors=["test error message"],
            backend=backend,
            validator=validator,
        )
        # Check the user prompt in the call history
        _, user_prompt = backend.call_history[0]
        assert "test error message" in user_prompt
