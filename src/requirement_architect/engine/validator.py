"""Blueprint validation rules beyond basic schema validation."""

from __future__ import annotations

from ..schema import SystemBlueprint


class BlueprintValidator:
    """Validates a SystemBlueprint for cross-reference integrity and logical consistency."""

    def validate(self, blueprint: SystemBlueprint) -> list[str]:
        """Run all validation checks. Returns list of error messages (empty = valid)."""
        errors: list[str] = []
        errors.extend(self._check_cross_references(blueprint))
        errors.extend(self._check_no_duplicate_names(blueprint))
        errors.extend(self._check_dev_task_dag(blueprint))
        return errors

    def _check_cross_references(self, bp: SystemBlueprint) -> list[str]:
        """Ensure names in data_flow and state_flow resolve to defined modules/entities/actors."""
        errors: list[str] = []

        module_names = {m.name for m in bp.core_modules}
        actor_names = {a.name for a in bp.actors}
        entity_names = {e.name for e in bp.core_entities}
        valid_sources_targets = module_names | actor_names

        for edge in bp.data_flow:
            if edge.source not in valid_sources_targets:
                errors.append(
                    f"data_flow source '{edge.source}' not found in modules or actors"
                )
            if edge.target not in valid_sources_targets:
                errors.append(
                    f"data_flow target '{edge.target}' not found in modules or actors"
                )

        for st in bp.state_flow:
            if st.entity not in entity_names:
                errors.append(
                    f"state_flow entity '{st.entity}' not found in core_entities"
                )

        for mod in bp.core_modules:
            for dep in mod.dependencies:
                if dep not in module_names:
                    errors.append(
                        f"module '{mod.name}' depends on '{dep}' which is not a defined module"
                    )

        return errors

    def _check_no_duplicate_names(self, bp: SystemBlueprint) -> list[str]:
        """Check for duplicate names within each field."""
        errors: list[str] = []
        checks = [
            ("actors", [a.name for a in bp.actors]),
            ("core_entities", [e.name for e in bp.core_entities]),
            ("core_modules", [m.name for m in bp.core_modules]),
            ("dev_tasks", [t.title for t in bp.dev_tasks]),
        ]
        for field_name, names in checks:
            seen: set[str] = set()
            for name in names:
                if name in seen:
                    errors.append(f"Duplicate name '{name}' in {field_name}")
                seen.add(name)
        return errors

    def _check_dev_task_dag(self, bp: SystemBlueprint) -> list[str]:
        """Ensure dev_tasks dependencies form a DAG (no cycles)."""
        errors: list[str] = []
        task_titles = {t.title for t in bp.dev_tasks}

        # Build adjacency list
        graph: dict[str, list[str]] = {t.title: [] for t in bp.dev_tasks}
        for task in bp.dev_tasks:
            for dep in task.dependencies:
                if dep not in task_titles:
                    errors.append(
                        f"dev_task '{task.title}' depends on '{dep}' which is not a defined task"
                    )
                else:
                    graph[dep].append(task.title)

        # Cycle detection via DFS
        WHITE, GRAY, BLACK = 0, 1, 2
        color: dict[str, int] = {t: WHITE for t in graph}

        def dfs(node: str) -> bool:
            color[node] = GRAY
            for neighbor in graph.get(node, []):
                if color[neighbor] == GRAY:
                    return True  # cycle found
                if color[neighbor] == WHITE and dfs(neighbor):
                    return True
            color[node] = BLACK
            return False

        for t in graph:
            if color[t] == WHITE:
                if dfs(t):
                    errors.append("dev_tasks dependencies contain a cycle")
                    break

        return errors
