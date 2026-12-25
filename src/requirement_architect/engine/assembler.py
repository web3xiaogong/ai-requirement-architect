"""Assembler — merges multi-step LLM outputs and supplements from pattern library."""

from __future__ import annotations

from typing import Any

from ..patterns import get_pattern
from ..schema import SystemType


def assemble(stage_results: list[dict], system_type: SystemType) -> dict:
    """Merge results from decompose stages and supplement with pattern defaults.

    Args:
        stage_results: List of dicts from each compilation stage.
        system_type: Detected system type for pattern lookup.

    Returns:
        Merged blueprint dict ready for validation.
    """
    merged = _merge_stages(stage_results)
    merged = _supplement_from_pattern(merged, system_type)
    return merged


def _merge_stages(stage_results: list[dict]) -> dict:
    """Merge multiple stage result dicts into one. Later stages override earlier ones."""
    merged: dict[str, Any] = {}
    for result in stage_results:
        for key, value in result.items():
            if key.startswith("_"):
                continue
            if key in merged and isinstance(merged[key], list) and isinstance(value, list):
                # For list fields, later stage replaces (not appends)
                # because each stage owns its specific fields
                merged[key] = value
            else:
                merged[key] = value
    return merged


def _supplement_from_pattern(blueprint: dict, system_type: SystemType) -> dict:
    """Fill gaps using pattern library. Pattern items only added if nothing similar exists."""
    pattern = get_pattern(system_type)
    if not pattern:
        return blueprint

    # Supplement modules
    existing_modules = {m.get("name", "").lower() for m in blueprint.get("core_modules", [])}
    for suggested in pattern.get("suggested_modules", []):
        if not _has_similar(suggested["name"], existing_modules):
            blueprint.setdefault("core_modules", []).append({
                "name": suggested["name"],
                "responsibility": suggested["responsibility"],
                "inputs": [],
                "outputs": [],
                "dependencies": [],
                "_source": "pattern",
            })

    # Supplement entities
    existing_entities = {e.get("name", "").lower() for e in blueprint.get("core_entities", [])}
    for entity_name in pattern.get("common_entities", []):
        if not _has_similar(entity_name, existing_entities):
            blueprint.setdefault("core_entities", []).append({
                "name": entity_name,
                "description": f"Standard {entity_name} entity for {system_type.value} systems",
                "attributes": [],
                "relationships": [],
                "_source": "pattern",
            })

    # Supplement risks
    existing_risk_areas = {r.get("area", "").lower() for r in blueprint.get("risk_points", [])}
    for risk in pattern.get("typical_risks", []):
        if not _has_similar(risk["area"], existing_risk_areas):
            blueprint.setdefault("risk_points", []).append({
                **risk,
                "mitigation": risk.get("mitigation", ""),
                "_source": "pattern",
            })

    return blueprint


def _has_similar(name: str, existing: set[str], threshold: float = 0.6) -> bool:
    """Check if a name has a similar match in the existing set.

    Uses simple word overlap ratio for fuzzy matching.
    """
    name_lower = name.lower()
    if name_lower in existing:
        return True

    name_words = set(name_lower.split())
    for ex in existing:
        ex_words = set(ex.split())
        if not name_words or not ex_words:
            continue
        overlap = len(name_words & ex_words)
        total = max(len(name_words), len(ex_words))
        if overlap / total >= threshold:
            return True
    return False
