"""Step: write README samples into p<number>/tests/<name>.in and .out.

Existing test files are never overwritten; missing ones are added.
"""
from __future__ import annotations

from pathlib import Path


def write_tests(
    problem_dir: Path,
    examples: list[tuple[str, str, str]],
) -> tuple[list[str], list[str]]:
    """Write tests from (name, input, output) tuples; return (written, skipped)."""
    tests_dir = problem_dir / "tests"
    tests_dir.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    skipped: list[str] = []

    for name, input_text, output_text in examples:
        for suffix, content in ((".in", input_text), (".out", output_text)):
            path = tests_dir / f"{name}{suffix}"
            if path.exists():
                skipped.append(path.name)
                continue
            path.write_bytes(content.encode("utf-8"))
            written.append(path.name)

    return written, skipped
