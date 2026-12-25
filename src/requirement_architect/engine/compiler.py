"""Three-stage compilation pipeline: Decompose → Assemble → Validate+Repair."""

from __future__ import annotations

import json
from typing import Any

from ..prompts import load_prompt
from ..schema import SystemBlueprint, SystemType
from ..patterns import get_pattern
from .assembler import assemble
from .llm_backend import LLMBackend, OpenAIBackend
from .repair import RepairError, repair_blueprint
from .validator import BlueprintValidator


class CompilationError(Exception):
    """Raised when the compilation pipeline fails."""


class RequirementCompiler:
    """Three-stage requirement-to-blueprint compiler.

    Stage 1 (Decompose): 4 focused LLM calls, each extracting specific fields.
    Stage 2 (Assemble): Merge results + supplement from pattern library.
    Stage 3 (Validate + Repair): Check cross-refs, fix errors via targeted LLM repair.
    """

    def __init__(
        self,
        backend: LLMBackend | None = None,
        model: str = "gpt-4o",
        prompt_version: str = "v1",
        max_repair_rounds: int = 2,
        # Legacy compat
        llm_client: Any = None,
    ):
        if backend is not None:
            self._backend = backend
        elif llm_client is not None:
            self._backend = OpenAIBackend(client=llm_client, model=model)
        else:
            self._backend = OpenAIBackend(model=model)

        self._prompt_version = prompt_version
        self._max_repair_rounds = max_repair_rounds
        self._validator = BlueprintValidator()

    def compile(self, requirement: str) -> SystemBlueprint:
        """Compile a natural language requirement into a SystemBlueprint.

        Pipeline: decompose → assemble → validate → repair (if needed).
        """
        if not requirement or not requirement.strip():
            raise CompilationError("Requirement must not be empty")

        # Stage 1: Decompose — 4 focused LLM calls
        stage_results = self._decompose(requirement)

        # Stage 2: Assemble — merge + pattern supplement
        system_type = self._extract_system_type(stage_results[0])
        merged = assemble(stage_results, system_type)

        # Strip internal keys before schema validation
        self._strip_internal_keys(merged)

        # Stage 3: Validate
        try:
            blueprint = SystemBlueprint.model_validate(merged)
        except Exception as e:
            raise CompilationError(f"Schema validation failed after assembly: {e}") from e

        errors = self._validator.validate(blueprint)
        if not errors:
            return blueprint

        # Stage 3b: Repair loop
        try:
            return repair_blueprint(
                blueprint_dict=merged,
                errors=errors,
                backend=self._backend,
                validator=self._validator,
                max_rounds=self._max_repair_rounds,
                prompt_version=self._prompt_version,
            )
        except RepairError as e:
            raise CompilationError(str(e)) from e

    def compile_to_dict(self, requirement: str) -> dict:
        """Compile and return as a plain dict."""
        return self.compile(requirement).model_dump(mode="json")

    def compile_to_json(self, requirement: str, indent: int = 2) -> str:
        """Compile and return as a JSON string."""
        return json.dumps(self.compile_to_dict(requirement), indent=indent, ensure_ascii=False)

    # --- Stage 1: Decompose ---

    def _decompose(self, requirement: str) -> list[dict]:
        """Run 4 focused LLM calls to extract blueprint fields incrementally."""
        # Step 1: Classify + actors
        step1 = self._call_step("classify", requirement)

        system_type = step1.get("system_type", "api_service")
        business_goal = step1.get("business_goal", "")
        actors_json = json.dumps(step1.get("actors", []), ensure_ascii=False)

        # Step 2: Extract entities + constraints
        step2_prompt = load_prompt("extract_entities", self._prompt_version)
        step2_user = step2_prompt.format(
            system_type=system_type,
            business_goal=business_goal,
        ) + f"\n\nRequirement:\n{requirement}"
        step2 = self._call_raw(step2_user, "extract_entities")

        entities_json = json.dumps(step2.get("core_entities", []), ensure_ascii=False)

        # Step 3: Design modules + flows
        pattern = get_pattern(SystemType(system_type)) if system_type in [e.value for e in SystemType] else {}
        pattern_modules_json = json.dumps(
            pattern.get("suggested_modules", []), indent=2, ensure_ascii=False
        )

        step3_prompt = load_prompt("design_modules", self._prompt_version)
        step3_user = step3_prompt.format(
            system_type=system_type,
            business_goal=business_goal,
            actors=actors_json,
            core_entities=entities_json,
            pattern_modules=pattern_modules_json,
        ) + f"\n\nRequirement:\n{requirement}"
        step3 = self._call_raw(step3_user, "design_modules")

        modules_json = json.dumps(step3.get("core_modules", []), ensure_ascii=False)
        constraints_json = json.dumps(step2.get("constraints", []), ensure_ascii=False)

        # Step 4: Risks, APIs, tasks, questions
        pattern_risks_json = json.dumps(
            pattern.get("typical_risks", []), indent=2, ensure_ascii=False
        )

        step4_prompt = load_prompt("assess_risks", self._prompt_version)
        step4_user = step4_prompt.format(
            system_type=system_type,
            business_goal=business_goal,
            actors=actors_json,
            core_entities=entities_json,
            core_modules=modules_json,
            constraints=constraints_json,
            pattern_risks=pattern_risks_json,
        ) + f"\n\nRequirement:\n{requirement}"
        step4 = self._call_raw(step4_user, "assess_risks")

        return [step1, step2, step3, step4]

    def _call_step(self, step_name: str, requirement: str) -> dict:
        """Call LLM for a named step using its prompt template."""
        system_prompt = load_prompt(step_name, self._prompt_version)
        try:
            raw = self._backend.complete(system_prompt, requirement)
        except Exception as e:
            raise CompilationError(f"LLM call failed at step '{step_name}': {e}") from e
        return self._parse_json(raw, step_name)

    def _call_raw(self, user_prompt: str, step_name: str) -> dict:
        """Call LLM with a pre-formatted user prompt."""
        system_prompt = f"You are a system architect performing the '{step_name}' step. Output ONLY valid JSON."
        try:
            raw = self._backend.complete(system_prompt, user_prompt)
        except Exception as e:
            raise CompilationError(f"LLM call failed at step '{step_name}': {e}") from e
        return self._parse_json(raw, step_name)

    # --- Helpers ---

    @staticmethod
    def _parse_json(raw: str, step_name: str) -> dict:
        try:
            return json.loads(raw)
        except json.JSONDecodeError as e:
            raise CompilationError(f"Step '{step_name}' returned invalid JSON: {e}") from e

    @staticmethod
    def _extract_system_type(step1: dict) -> SystemType:
        raw = step1.get("system_type", "api_service")
        try:
            return SystemType(raw)
        except ValueError:
            return SystemType.API_SERVICE

    @staticmethod
    def _strip_internal_keys(data: dict) -> None:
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
