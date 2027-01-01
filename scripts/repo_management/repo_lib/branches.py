"""Branch naming and scope rules.

Every change lives on a branch whose name starts with its category:

    solve/p<N>     implementation files of one problem (p<N>/<lang>/...)
    tests/p<N>     test files of one problem (p<N>/tests/...)
    add/p<N>       new problem skeleton: anything under p<N>/
    scripts/<topic>  repo tooling: scripts/ and .claude/
    docs/<topic>     Markdown documentation outside problem folders and scripts/

A branch may only change files that its category allows. Commits on master
are never allowed.
"""
from __future__ import annotations

import re

from . import changes as changes_mod

MASTER_BRANCHES = {"master", "main"}
PROBLEM_CATEGORIES = ("solve", "tests", "add")
TOPIC_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")

NAME_RULES = {
    "solve": re.compile(r"^solve/p\d+$"),
    "tests": re.compile(r"^tests/p\d+$"),
    "add": re.compile(r"^add/p\d+$"),
    "scripts": re.compile(r"^scripts/[a-z0-9][a-z0-9-]*$"),
    "docs": re.compile(r"^docs/[a-z0-9][a-z0-9-]*$"),
}


def is_master(branch: str) -> bool:
    return branch in MASTER_BRANCHES


def category_of(branch: str) -> str | None:
    """Return the category of a branch name, or None if the name is not allowed."""
    for category, rule in NAME_RULES.items():
        if rule.match(branch):
            return category
    return None


def make_name(category: str, name: str) -> str:
    """Build a valid branch name from a category and a problem or topic name."""
    if category not in NAME_RULES:
        raise ValueError(f"unknown category {category!r} (use: {', '.join(NAME_RULES)})")
    if category in PROBLEM_CATEGORIES:
        branch = f"{category}/{changes_mod.normalize_problem(name)}"
    else:
        if not TOPIC_RE.match(name):
            raise ValueError(
                f"topic {name!r} must use lowercase letters, digits and dashes "
                "(e.g. reorganize-folders)"
            )
        branch = f"{category}/{name}"
    if category_of(branch) is None:  # pragma: no cover - defensive
        raise ValueError(f"invalid branch name {branch!r}")
    return branch


def _path_allowed(category: str, branch: str, path: str) -> bool:
    path = path.replace("\\", "/")
    problem = changes_mod.problem_of(path)
    if category in PROBLEM_CATEGORIES:
        if problem != branch.split("/", 1)[1]:
            return False
        inside_problem = path.split("/", 1)[1]  # e.g. "cxx/main.cpp" or "tests/1.in"
        if category == "tests":
            return inside_problem.startswith("tests/")
        if category == "solve":
            return not inside_problem.startswith("tests/")
        return True  # add: the whole problem folder
    if category == "scripts":
        # Repo tooling: the scripts folder and the agent settings that enforce it
        return path.startswith("scripts/") or path.startswith(".claude/")
    if category == "docs":
        return problem is None and not path.startswith("scripts/") and path.endswith(".md")
    return False


def scope_errors(branch: str, paths: list[str]) -> list[str]:
    """Return a list of problems that stop ``paths`` from being committed on ``branch``."""
    category = category_of(branch)
    if category is None:
        return [
            f"branch {branch!r} does not follow a category name "
            "(solve/pN, tests/pN, add/pN, scripts/<topic>, docs/<topic>)"
        ]
    bad = [p for p in paths if not _path_allowed(category, branch, p)]
    if not bad:
        return []
    return [f"branch {branch!r} ({category}) must not change: {', '.join(bad)}"]
