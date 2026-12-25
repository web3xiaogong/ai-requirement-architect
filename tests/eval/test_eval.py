"""Tests for the evaluation runner itself."""

from requirement_architect.schema import SystemBlueprint
from tests.eval.eval_runner import evaluate_blueprint, evaluate_completeness, evaluate_structural
from tests.fixtures.sample_requirements import VALID_BLUEPRINT_DICT


class TestEvalRunner:
    def _make_blueprint(self) -> SystemBlueprint:
        return SystemBlueprint.model_validate(VALID_BLUEPRINT_DICT)

    def test_structural_score_perfect(self):
        bp = self._make_blueprint()
        score, details, errors = evaluate_structural(bp)
        assert score == 1.0
        assert all(details.values())
        assert errors == []

    def test_completeness_score_reasonable(self):
        bp = self._make_blueprint()
        score = evaluate_completeness(bp)
        assert score > 0.5

    def test_full_evaluation(self):
        bp = self._make_blueprint()
        result = evaluate_blueprint("test_golden", bp)
        assert result.structural_score == 1.0
        assert result.completeness_score > 0.5
        assert result.overall_score >= 0.7
        assert result.passed is True

    def test_eval_result_name(self):
        bp = self._make_blueprint()
        result = evaluate_blueprint("my_test_case", bp)
        assert result.name == "my_test_case"
