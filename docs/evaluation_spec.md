# Evaluation Specification

## Overview

The evaluation framework measures how well the engine compiles requirements into blueprints. Three dimensions are assessed: **Structural Validity**, **Content Quality**, and **Consistency**.

## Dimension 1: Structural Validity

Automated checks that the output conforms to schema.

| Check | Rule | Pass Criteria |
|-------|------|---------------|
| Schema conformance | Output validates against Pydantic model | No validation errors |
| All fields present | All 12 top-level fields populated | Each list has >= 1 item |
| Cross-reference integrity | Names referenced in data_flow/state_flow exist in modules/entities | All references resolve |
| Enum validity | system_type and other enums use valid values | No unknown enum values |
| No duplicates | No duplicate names within the same field | All names unique per field |
| DAG check | dev_tasks dependencies form a DAG | No cycles detected |

## Dimension 2: Content Quality

Semi-automated + human review checks.

| Check | Method | Pass Criteria |
|-------|--------|---------------|
| Relevance | LLM-as-judge: "Does this blueprint match the input requirement?" | Score >= 4/5 |
| Completeness | LLM-as-judge: "Are any obvious aspects missing?" | Score >= 3/5 |
| Specificity | Automated: average description length > 20 chars | No generic placeholders |
| Actionability | Human review: "Can a dev team start work from this?" | Yes/No per field |
| Risk coverage | Automated: risk_points covers >= 50% of modules | Threshold met |

## Dimension 3: Consistency

Test with identical or similar inputs.

| Check | Method | Pass Criteria |
|-------|--------|---------------|
| Determinism | Same input 3x → compare structural shape | system_type, module count ±1, entity count ±1 |
| Robustness | Rephrase same requirement 3 ways → compare | system_type matches, >= 70% module name overlap |
| Edge handling | Empty, minimal, contradictory inputs | Graceful error or meaningful open_questions |

## Test Fixture Categories

### 1. Golden Examples (expect high scores)
Well-written, complete requirement descriptions with clear scope.

### 2. Minimal Inputs (expect reasonable defaults + open_questions)
Very short or vague descriptions.

### 3. Adversarial Inputs (expect graceful handling)
- Empty string
- Non-requirement text (e.g., a recipe)
- Contradictory requirements
- Extremely long input

### 4. Domain-Specific Inputs (per system_type)
At least one test case per registered system_type.

## Scoring

### Per-Blueprint Score
```
structural_score = passed_structural_checks / total_structural_checks  (0-1)
quality_score = average(relevance, completeness, specificity) / 5      (0-1)
consistency_score = (determinism + robustness) / 2                     (0-1)

overall = structural_score * 0.4 + quality_score * 0.4 + consistency_score * 0.2
```

### Passing Threshold
- **structural_score >= 0.9**: Required for any release
- **quality_score >= 0.6**: Target for v1
- **overall >= 0.7**: Target for v1

## Running Evaluations

```bash
# Run structural validation only
python -m requirement_architect.engine.validator --input blueprint.json

# Run full evaluation suite
python -m pytest tests/ -v

# Run specific test category
python -m pytest tests/ -k "golden" -v
```

## Continuous Improvement

- Every bug or missed pattern → add test fixture
- Track scores over time per git commit
- Pattern library updates must not regress existing scores
