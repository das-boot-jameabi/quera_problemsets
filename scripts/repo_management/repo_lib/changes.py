"""Classify changed files by Quera problem and decide whether tests are needed."""
from __future__ import annotations

import re
from pathlib import Path

PROBLEM_RE = re.compile(r"^p(\d+)/(.+)$")
IMPLEMENTATION_RE = re.compile(r"^p\d+/[A-Za-z0-9_+-]+/main\.[A-Za-z0-9]+$")
TEST_RE = re.compile(r"^p\d+/tests/")

# Top-level paths that have their own commit-message label
OTHER_LABELS = {
    "scripts": "scripts",
    "code_templates": "templates",
    ".claude": "chore",
    "AGENTS.md": "docs",
    "README.md": "docs",
    ".gitignore": "chore",
}


def natural_key(text: str):
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", text)]


def normalize_problem(target: str) -> str:
    """Accept ``3429``, ``p3429`` or ``p3429/`` and return ``p3429``."""
    text = target.strip().replace("\\", "/").rstrip("/")
    if "/" in text:
        text = text.rsplit("/", 1)[1]
    if not text.lower().startswith("p"):
        text = "p" + text
    if not re.fullmatch(r"p\d+", text.lower()):
        raise ValueError(f"not a problem name: {target!r} (expected e.g. p3429 or 3429)")
    return text.lower()


def problem_of(path: str) -> str | None:
    match = PROBLEM_RE.match(path.replace("\\", "/"))
    return f"p{match.group(1)}" if match else None


def group_changes(changes) -> tuple[dict[str, list], list]:
    """Split changes into {problem_name: [Change]} (naturally sorted) and others."""
    problems: dict[str, list] = {}
    others: list = []
    for change in changes:
        problem = problem_of(change.path)
        if problem:
            problems.setdefault(problem, []).append(change)
        else:
            others.append(change)
    ordered = {name: problems[name] for name in sorted(problems, key=natural_key)}
    return ordered, others


def select_problems(changes, wanted: list[str]) -> tuple[dict[str, list], list]:
    """Keep only changes belonging to the wanted problems."""
    groups, _ = group_changes(changes)
    selected: dict[str, list] = {}
    for target in wanted:
        name = normalize_problem(target)
        if name not in groups:
            available = ", ".join(groups) or "none"
            raise ValueError(f"no changes found for {name} (changed problems: {available})")
        selected[name] = groups[name]
    ordered = {name: selected[name] for name in sorted(selected, key=natural_key)}
    return ordered, []


def needs_tests(changes) -> bool:
    """Should the test runner be run for a problem with these changes?"""
    return any(
        IMPLEMENTATION_RE.match(c.path) or TEST_RE.match(c.path)
        for c in changes
    )


TEMPLATES_DIR = Path(__file__).resolve().parents[3] / "code_templates"


def has_implementation(problem_dir: Path, templates_dir: Path = TEMPLATES_DIR) -> bool:
    """Is there a <lang>/main.<ext> that differs from its blank template?

    An untouched template copy is not an implementation, so a skeleton commit
    (add/pN) does not run the tests.
    """
    if not problem_dir.is_dir():
        return False
    for entry in problem_dir.iterdir():
        if not entry.is_dir():
            continue
        for main in entry.glob("main.*"):
            if not main.is_file():
                continue
            template = templates_dir / entry.name / main.name
            if not template.is_file() or main.read_bytes() != template.read_bytes():
                return True
    return False


def other_label(path: str) -> str:
    """Commit-message label for a non-problem file."""
    first = path.replace("\\", "/").split("/", 1)[0]
    return OTHER_LABELS.get(first, first if "/" in path else "docs")
