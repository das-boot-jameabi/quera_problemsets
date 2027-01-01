"""Step: write p<number>/README.md only if it does not exist yet."""
from __future__ import annotations

from pathlib import Path


def write_readme(problem_dir: Path, content: str) -> tuple[Path, bool]:
    """Write README.md with LF line endings unless it already exists.

    Returns (path, written). Existing files are never overwritten.
    """
    path = problem_dir / "README.md"
    if path.exists():
        return path, False
    path.write_bytes(content.encode("utf-8"))
    return path, True
