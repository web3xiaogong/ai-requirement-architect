"""CLI entry point for Requirement Architect."""

from __future__ import annotations

import json
import sys

import click
from rich.console import Console
from rich.syntax import Syntax

from .engine.compiler import CompilationError, RequirementCompiler

console = Console()


@click.group()
@click.version_option(package_name="requirement-architect")
def main() -> None:
    """AI Requirement Architect — Requirement-to-Blueprint Compiler."""


@main.command()
@click.argument("requirement", required=False)
@click.option("--file", "-f", type=click.Path(exists=True), help="Read requirement from file")
@click.option("--model", "-m", default="gpt-4o", help="LLM model to use")
@click.option("--backend", "-b", type=click.Choice(["openai", "anthropic"]), default="openai", help="LLM backend")
@click.option("--output", "-o", type=click.Path(), help="Write output to file")
@click.option("--pretty/--compact", default=True, help="Pretty-print JSON output")
def compile(
    requirement: str | None,
    file: str | None,
    model: str,
    backend: str,
    output: str | None,
    pretty: bool,
) -> None:
    """Compile a natural language requirement into a system blueprint."""
    # Resolve input
    if file:
        with open(file, "r", encoding="utf-8") as f:
            text = f.read()
    elif requirement:
        text = requirement
    else:
        # Read from stdin
        if sys.stdin.isatty():
            console.print("[yellow]Enter requirement (Ctrl+D to finish):[/yellow]")
        text = sys.stdin.read()

    if not text.strip():
        console.print("[red]Error: empty requirement[/red]")
        raise SystemExit(1)

    console.print(f"[dim]Compiling with {backend}/{model} (3-stage pipeline)...[/dim]")

    try:
        from .engine.llm_backend import OpenAIBackend, AnthropicBackend
        llm_backend = AnthropicBackend(model=model) if backend == "anthropic" else OpenAIBackend(model=model)
        compiler = RequirementCompiler(backend=llm_backend)
        indent = 2 if pretty else None
        result = compiler.compile_to_json(text, indent=indent) if pretty else json.dumps(
            compiler.compile_to_dict(text), ensure_ascii=False
        )
    except CompilationError as e:
        console.print(f"[red]Compilation failed:[/red] {e}")
        raise SystemExit(1)

    if output:
        with open(output, "w", encoding="utf-8") as f:
            f.write(result)
        console.print(f"[green]Blueprint written to {output}[/green]")
    else:
        syntax = Syntax(result, "json", theme="monokai")
        console.print(syntax)


@main.command()
@click.argument("file", type=click.Path(exists=True))
def validate(file: str) -> None:
    """Validate an existing blueprint JSON file."""
    from .engine.validator import BlueprintValidator
    from .schema import SystemBlueprint

    with open(file, "r", encoding="utf-8") as f:
        data = json.load(f)

    try:
        blueprint = SystemBlueprint.model_validate(data)
    except Exception as e:
        console.print(f"[red]Schema validation failed:[/red] {e}")
        raise SystemExit(1)

    validator = BlueprintValidator()
    errors = validator.validate(blueprint)

    if errors:
        console.print("[red]Validation errors:[/red]")
        for err in errors:
            console.print(f"  [red]•[/red] {err}")
        raise SystemExit(1)
    else:
        console.print("[green]Blueprint is valid.[/green]")


if __name__ == "__main__":
    main()
