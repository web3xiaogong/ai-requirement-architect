"""Tests for the assembler module."""

from requirement_architect.engine.assembler import assemble, _has_similar
from requirement_architect.schema import SystemType


class TestAssemble:
    def test_merge_stages(self):
        stages = [
            {"system_type": "bot_service", "business_goal": "test"},
            {"core_entities": [{"name": "Token"}], "constraints": [{"desc": "c1"}]},
            {"core_modules": [{"name": "Mod A"}]},
        ]
        result = assemble(stages, SystemType.BOT_SERVICE)
        assert result["system_type"] == "bot_service"
        assert len(result["core_entities"]) >= 1
        assert len(result["core_modules"]) >= 1

    def test_pattern_supplements_missing_modules(self):
        """Pattern modules should be added if nothing similar exists."""
        stages = [
            {"system_type": "bot_service", "business_goal": "test"},
            {"core_entities": [], "constraints": []},
            {"core_modules": [{"name": "My Custom Module", "responsibility": "custom"}]},
            {},
        ]
        result = assemble(stages, SystemType.BOT_SERVICE)
        module_names = [m["name"] for m in result["core_modules"]]
        # Pattern has "Message Handler", "Command Router", etc.
        # "My Custom Module" should still be there
        assert "My Custom Module" in module_names
        # At least some pattern modules added
        assert len(module_names) > 1

    def test_pattern_does_not_duplicate_similar(self):
        """If LLM already produced 'Message Handler', pattern shouldn't add it again."""
        stages = [
            {"system_type": "bot_service", "business_goal": "test"},
            {"core_entities": [], "constraints": []},
            {"core_modules": [{"name": "Message Handler", "responsibility": "handle msgs"}]},
            {},
        ]
        result = assemble(stages, SystemType.BOT_SERVICE)
        handler_count = sum(
            1 for m in result["core_modules"]
            if "message handler" in m["name"].lower()
        )
        assert handler_count == 1

    def test_unknown_system_type_no_pattern(self):
        """Assemble should work even with no matching pattern."""
        stages = [
            {"system_type": "api_service", "field_a": "value"},
        ]
        # Use a valid type but doesn't matter for this test
        result = assemble(stages, SystemType.API_SERVICE)
        assert result["system_type"] == "api_service"


class TestHasSimilar:
    def test_exact_match(self):
        assert _has_similar("auth", {"auth", "db"}) is True

    def test_case_insensitive(self):
        assert _has_similar("Auth Module", {"auth module", "db"}) is True

    def test_word_overlap(self):
        assert _has_similar("Message Handler", {"message handler service"}) is True

    def test_no_match(self):
        assert _has_similar("Database", {"auth", "message handler"}) is False
