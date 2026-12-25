# Output Schema Specification

## Overview

The `SystemBlueprint` is the core output of the Requirement Architect engine. Every compilation produces exactly one `SystemBlueprint` JSON object.

## Top-Level Schema

```json
{
  "system_type": "string (enum)",
  "business_goal": "string",
  "actors": [Actor],
  "constraints": [Constraint],
  "core_entities": [Entity],
  "core_modules": [Module],
  "data_flow": [DataFlowEdge],
  "state_flow": [StateTransition],
  "risk_points": [RiskPoint],
  "api_drafts": [ApiEndpoint],
  "dev_tasks": [DevTask],
  "open_questions": [OpenQuestion]
}
```

## Field Definitions

### 1. system_type
- **Type**: `string` (enum from `SystemType`)
- **Description**: High-level classification of the system being described
- **Examples**: `"web_app"`, `"data_pipeline"`, `"defi_protocol"`, `"automation_workflow"`, `"api_service"`

### 2. business_goal
- **Type**: `string`
- **Description**: One-sentence summary of the core business objective
- **Validation**: Must be non-empty, max 500 characters

### 3. actors
- **Type**: `list[Actor]`
- **Actor fields**:
  - `name: str` — Actor identifier
  - `type: "user" | "system" | "external_service"`
  - `description: str` — Role description
  - `interactions: list[str]` — Key interactions with the system

### 4. constraints
- **Type**: `list[Constraint]`
- **Constraint fields**:
  - `category: "technical" | "business" | "regulatory" | "performance" | "security"`
  - `description: str`
  - `priority: "must" | "should" | "nice_to_have"`

### 5. core_entities
- **Type**: `list[Entity]`
- **Entity fields**:
  - `name: str`
  - `description: str`
  - `attributes: list[str]` — Key attributes
  - `relationships: list[EntityRelation]` — Relations to other entities

### 6. core_modules
- **Type**: `list[Module]`
- **Module fields**:
  - `name: str`
  - `responsibility: str`
  - `inputs: list[str]`
  - `outputs: list[str]`
  - `dependencies: list[str]` — Names of other modules this depends on

### 7. data_flow
- **Type**: `list[DataFlowEdge]`
- **DataFlowEdge fields**:
  - `source: str` — Module or actor name
  - `target: str` — Module or actor name
  - `data_type: str` — What data flows
  - `description: str`

### 8. state_flow
- **Type**: `list[StateTransition]`
- **StateTransition fields**:
  - `entity: str` — Which entity's state
  - `from_state: str`
  - `to_state: str`
  - `trigger: str` — What causes the transition
  - `description: str`

### 9. risk_points
- **Type**: `list[RiskPoint]`
- **RiskPoint fields**:
  - `area: str` — Which module or aspect
  - `description: str`
  - `severity: "low" | "medium" | "high" | "critical"`
  - `mitigation: str` — Suggested mitigation

### 10. api_drafts
- **Type**: `list[ApiEndpoint]`
- **ApiEndpoint fields**:
  - `method: "GET" | "POST" | "PUT" | "DELETE" | "PATCH"`
  - `path: str`
  - `summary: str`
  - `request_body: str | None` — Brief description
  - `response: str` — Brief description

### 11. dev_tasks
- **Type**: `list[DevTask]`
- **DevTask fields**:
  - `title: str`
  - `module: str` — Related module name
  - `priority: "p0" | "p1" | "p2" | "p3"`
  - `estimated_complexity: "trivial" | "small" | "medium" | "large" | "epic"`
  - `description: str`
  - `dependencies: list[str]` — Other task titles this depends on

### 12. open_questions
- **Type**: `list[OpenQuestion]`
- **OpenQuestion fields**:
  - `question: str`
  - `context: str` — Why this question matters
  - `impact: str` — What decisions are blocked
  - `suggested_default: str | None` — Reasonable default if no answer

## Validation Rules

1. All `list` fields must contain at least 1 item
2. All cross-references (module names in data_flow, entity names in state_flow) must resolve to defined items
3. `system_type` must be a recognized enum value
4. No duplicate names within the same field
5. `dev_tasks` dependencies must form a DAG (no cycles)
