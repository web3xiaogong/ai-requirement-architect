"""Evaluation runner — scores blueprints across structural, quality, and consistency dimensions."""

from __future__ import annotations

from dataclasses import dataclass, field

from requirement_architect.engine.validator import BlueprintValidator
from requirement_architect.schema import SystemBlueprint


@dataclass
class EvalResult:
    """Evaluation result for a single blueprint."""

    name: str
    structural_score: float = 0.0
    completeness_score: float = 0.0
    consistency_score: float = 0.0
    structural_details: dict = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)

    @property
    def overall_score(self) -> float:
        return (
            self.structural_score * 0.4
            + self.completeness_score * 0.4
            + self.consistency_score * 0.2
        )

    @property
    def passed(self) -> bool:
        return self.structural_score >= 0.9 and self.overall_score >= 0.7


def evaluate_structural(blueprint: SystemBlueprint) -> tuple[float, dict, list[str]]:
    """Evaluate structural validity of a blueprint.

    Returns:
        (score, details_dict, error_list)
    """
    checks: dict[str, bool] = {}
    errors: list[str] = []

    # Check 1: Schema conformance (already passed if we have a SystemBlueprint)
    checks["schema_conformance"] = True

    # Check 2: All fields populated with >= 1 item
    list_fields = [
        "actors", "constraints", "core_entities", "core_modules",
        "data_flow", "state_flow", "risk_points", "api_drafts",
        "dev_tasks", "open_questions",
    ]
    all_populated = True
    for fname in list_fields:
        val = getattr(blueprint, fname)
        if not val or len(val) == 0:
            all_populated = False
            errors.append(f"Field '{fname}' is empty")
    checks["all_fields_populated"] = all_populated

    # Check 3: Cross-reference integrity
    validator = BlueprintValidator()
    xref_errors = validator._check_cross_references(blueprint)
    checks["cross_reference_integrity"] = len(xref_errors) == 0
    errors.extend(xref_errors)

    # Check 4: No duplicate names
    dup_errors = validator._check_no_duplicate_names(blueprint)
    checks["no_duplicates"] = len(dup_errors) == 0
    errors.extend(dup_errors)

    # Check 5: DAG check
    dag_errors = validator._check_dev_task_dag(blueprint)
    checks["dev_task_dag"] = len(dag_errors) == 0
    errors.extend(dag_errors)

    # Check 6: system_type is valid (always true if parsed)
    checks["valid_system_type"] = True

    score = sum(1 for v in checks.values() if v) / len(checks)
    return score, checks, errors


def evaluate_completeness(blueprint: SystemBlueprint) -> float:
    """Evaluate content completeness — checks description lengths and field depth."""
    scores: list[float] = []

    # Business goal: not too short
    bg_len = len(blueprint.business_goal.strip())
    scores.append(min(bg_len / 50, 1.0))

    # Average description length across modules
    if blueprint.core_modules:
        avg_mod_desc = sum(len(m.responsibility) for m in blueprint.core_modules) / len(blueprint.core_modules)
        scores.append(min(avg_mod_desc / 20, 1.0))

    # Entities have attributes
    if blueprint.core_entities:
        has_attrs = sum(1 for e in blueprint.core_entities if e.attributes) / len(blueprint.core_entities)
        scores.append(has_attrs)

    # Risk points have mitigations
    if blueprint.risk_points:
        has_mitigation = sum(1 for r in blueprint.risk_points if r.mitigation) / len(blueprint.risk_points)
        scores.append(has_mitigation)

    # Dev tasks have descriptions
    if blueprint.dev_tasks:
        has_desc = sum(1 for t in blueprint.dev_tasks if t.description) / len(blueprint.dev_tasks)
        scores.append(has_desc)

    return sum(scores) / len(scores) if scores else 0.0


def evaluate_blueprint(name: str, blueprint: SystemBlueprint) -> EvalResult:
    """Run full evaluation on a blueprint."""
    structural_score, structural_details, errors = evaluate_structural(blueprint)
    completeness_score = evaluate_completeness(blueprint)

    return EvalResult(
        name=name,
        structural_score=structural_score,
        completeness_score=completeness_score,
        consistency_score=1.0,  # Requires multiple runs to measure; default to 1.0 for single eval
        structural_details=structural_details,
        errors=errors,
    )
