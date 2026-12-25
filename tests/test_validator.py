"""Tests for BlueprintValidator."""

import pytest

from requirement_architect.schema import SystemBlueprint
from requirement_architect.engine.validator import BlueprintValidator
from tests.fixtures.sample_requirements import (
    VALID_BLUEPRINT_DICT,
    INVALID_CROSSREF_BLUEPRINT_DICT,
    CYCLIC_TASKS_BLUEPRINT_DICT,
)


@pytest.fixture
def validator():
    return BlueprintValidator()


class TestBlueprintValidator:
    def test_valid_blueprint_passes(self, validator):
        bp = SystemBlueprint.model_validate(VALID_BLUEPRINT_DICT)
        errors = validator.validate(bp)
        assert errors == []

    def test_invalid_crossref_detected(self, validator):
        bp = SystemBlueprint.model_validate(INVALID_CROSSREF_BLUEPRINT_DICT)
        errors = validator.validate(bp)
        assert any("NonExistent Module" in e for e in errors)

    def test_cyclic_dependencies_detected(self, validator):
        bp = SystemBlueprint.model_validate(CYCLIC_TASKS_BLUEPRINT_DICT)
        errors = validator.validate(bp)
        assert any("cycle" in e for e in errors)

    def test_duplicate_module_names(self, validator):
        dup_modules = VALID_BLUEPRINT_DICT.copy()
        dup_modules["core_modules"] = [
            VALID_BLUEPRINT_DICT["core_modules"][0],
            VALID_BLUEPRINT_DICT["core_modules"][0],  # duplicate
            VALID_BLUEPRINT_DICT["core_modules"][1],
        ]
        bp = SystemBlueprint.model_validate(dup_modules)
        errors = validator.validate(bp)
        assert any("Duplicate" in e for e in errors)

    def test_module_dependency_on_nonexistent(self, validator):
        bad_dep = VALID_BLUEPRINT_DICT.copy()
        bad_dep["core_modules"] = [
            {
                "name": "Mod A",
                "responsibility": "Test",
                "inputs": [],
                "outputs": [],
                "dependencies": ["Ghost Module"],
            },
        ]
        # Need to also fix data_flow references
        bad_dep["data_flow"] = [
            {
                "source": "Trader",
                "target": "Mod A",
                "data_type": "test",
                "description": "test",
            },
        ]
        bp = SystemBlueprint.model_validate(bad_dep)
        errors = validator.validate(bp)
        assert any("Ghost Module" in e for e in errors)
