"""Step: create the problem folder and its tests/ folder (never deletes anything)."""
from __future__ import annotations

from pathlib import Path


def ensure_problem_dirs(problem_dir: Path) -> list[Path]:
    """Create p<number>/ and p<number>/tests/ if missing; return created dirs."""
    created: list[Path] = []
    for directory in (problem_dir, problem_dir / "tests"):
        if not directory.exists():
            directory.mkdir(parents=True, exist_ok=True)
            created.append(directory)
    return created
