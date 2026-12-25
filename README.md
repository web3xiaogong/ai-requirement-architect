# Requirement Architect

A **Requirement-to-Blueprint Compiler** written in Python that converts natural language product ideas into structured, validated system blueprints.

## Features

- Structured blueprint schema powered by Pydantic (`src/requirement_architect/schema/blueprint.py`)
- Multi-stage compiler pipeline: classify → extract entities → design modules → assess risks → assemble → validate → repair
- Versioned prompt templates (`src/requirement_architect/prompts/v1/`)
- Reusable architecture pattern library & evaluation suite (`docs/`, `tests/eval/`)
- Rich CLI interface (`req-architect`)

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
export OPENAI_API_KEY="your-api-key"
req-architect --help
```

## Testing

```bash
pytest
```

## Documentation

- `docs/product_scope.md`
- `docs/system_types.md`
- `docs/output_schema.md`
- `docs/pattern_library.md`
- `docs/evaluation_spec.md`

## License

MIT
