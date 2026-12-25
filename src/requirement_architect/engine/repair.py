"""Repair loop — uses LLM to fix validation errors in blueprints."""

from __future__ import annotations

import json

from ..prompts import load_prompt
from ..schema import SystemBlueprint
from .llm_backend import LLMBackend
from .validator import BlueprintValidator


class RepairError(Exception):
    """Raised when repair loop exhausts max attempts."""


def repair_blueprint(
    blueprint_dict: dict,
    errors: list[str],
    backend: LLMBackend,
    validator: BlueprintValidator,
    max_rounds: int = 2,
    prompt_version: str = "v1",
) -> SystemBlueprint:
    """Attempt to repair a blueprint by feeding errors back to LLM.

    Args:
        blueprint_dict: Current blueprint as dict.
        errors: List of validation error messages.
        backend: LLM backend for repair calls.
        validator: Validator instance.
        max_rounds: Maximum repair attempts.
        prompt_version: Prompt template version.

    Returns:
        Validated SystemBlueprint.

    Raises:
        RepairError: If repair fails after max_rounds.
    """
    repair_prompt_template = load_prompt("repair", version=prompt_version)
    current = blueprint_dict
    current_errors = errors

    for round_num in range(max_rounds):
        prompt = repair_prompt_template.format(
            blueprint_json=json.dumps(current, indent=2, ensure_ascii=False),
            errors="\n".join(f"- {e}" for e in current_errors),
        )

        try:
            raw = backend.complete(
                system_prompt="You are a blueprint repair agent. Fix validation errors and return corrected JSON.",
                user_prompt=prompt,
            )
            repaired = json.loads(raw)
        except (json.JSONDecodeError, RuntimeError) as e:
            continue  # Try again next round

        # Strip internal _source markers before validation
        _strip_internal_keys(repaired)

        try:
            bp = SystemBlueprint.model_validate(repaired)
        except Exception:
            continue

        new_errors = validator.validate(bp)
        if not new_errors:
            return bp

        current = repaired
        current_errors = new_errors

    remaining = current_errors if current_errors else errors
    raise RepairError(
        f"Repair failed after {max_rounds} rounds. Remaining errors:\n"
        + "\n".join(f"  - {e}" for e in remaining)
    )


def _strip_internal_keys(data: dict) -> None:
    """Remove internal keys (prefixed with _) from blueprint dict, in-place."""
    for key in list(data.keys()):
        if key.startswith("_"):
            del data[key]
    for value in data.values():
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    for k in list(item.keys()):
                        if k.startswith("_"):
                            del item[k]
