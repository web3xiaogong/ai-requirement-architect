"""Tests for schema validation."""

import pytest
from pydantic import ValidationError

from requirement_architect.schema import SystemBlueprint
from tests.fixtures.sample_requirements import VALID_BLUEPRINT_DICT


class TestSystemBlueprintSchema:
    def test_valid_blueprint_parses(self):
        bp = SystemBlueprint.model_validate(VALID_BLUEPRINT_DICT)
        assert bp.system_type.value == "bot_service"
        assert len(bp.actors) == 2
        assert len(bp.core_modules) == 3

    def test_serialization_roundtrip(self):
        bp = SystemBlueprint.model_validate(VALID_BLUEPRINT_DICT)
        data = bp.model_dump(mode="json")
        bp2 = SystemBlueprint.model_validate(data)
        assert bp == bp2

    def test_empty_business_goal_rejected(self):
        invalid = {**VALID_BLUEPRINT_DICT, "business_goal": "   "}
        with pytest.raises(ValidationError, match="business_goal"):
            SystemBlueprint.model_validate(invalid)

    def test_empty_actors_rejected(self):
        invalid = {**VALID_BLUEPRINT_DICT, "actors": []}
        with pytest.raises(ValidationError):
            SystemBlueprint.model_validate(invalid)

    def test_invalid_system_type_rejected(self):
        invalid = {**VALID_BLUEPRINT_DICT, "system_type": "not_a_type"}
        with pytest.raises(ValidationError):
            SystemBlueprint.model_validate(invalid)

    def test_all_12_fields_present(self):
        bp = SystemBlueprint.model_validate(VALID_BLUEPRINT_DICT)
        expected_fields = {
            "system_type", "business_goal", "actors", "constraints",
            "core_entities", "core_modules", "data_flow", "state_flow",
            "risk_points", "api_drafts", "dev_tasks", "open_questions",
        }
        assert set(bp.model_fields.keys()) == expected_fields

    def test_json_output_keys(self):
        bp = SystemBlueprint.model_validate(VALID_BLUEPRINT_DICT)
        data = bp.model_dump(mode="json")
        assert isinstance(data, dict)
        assert data["system_type"] == "bot_service"
        assert isinstance(data["actors"], list)
        assert isinstance(data["dev_tasks"], list)
