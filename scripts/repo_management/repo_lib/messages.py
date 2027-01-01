"""Commit message helpers: auto-subject and attribution trailer."""
from __future__ import annotations

import os
import re
from pathlib import Path

from . import changes as changes_mod
from . import gitutil

# Every agent sets AGENT_MODEL (see AGENTS.md), e.g. "Claude Sonnet 5.5".
MODEL_ENV = "AGENT_MODEL"
TRAILER_RE = re.compile(r"^Co-Authored-By:", re.MULTILINE | re.IGNORECASE)


def trailer() -> str:
    """Co-Authored-By line for the model named in AGENT_MODEL; fails when unset."""
    name = os.environ.get(MODEL_ENV, "").strip()
    if not name:
        raise ValueError(
            f"{MODEL_ENV} is not set; set it to your model name (e.g. 'Claude Sonnet 5.5') "
            "in .claude/settings.json env, or pass --no-trailer"
        )
    return f"Co-Authored-By: {name} <noreply@anthropic.com>"

MAX_SUBJECT = 72


def auto_subject(problem_groups: dict[str, list], others: list, root=None) -> str:
    """Build a subject such as ``p3429: add problem`` from the changed files."""
    if root is None:
        root = gitutil.ROOT
    parts: list[str] = []
    for name in problem_groups:
        if gitutil.in_head(name, root=root):
            parts.append(f"{name}: update")
        else:
            parts.append(f"{name}: add problem")
    labels: list[str] = []
    for change in others:
        label = changes_mod.other_label(change.path)
        if label not in labels:
            labels.append(label)
    for label in labels:
        parts.append(f"{label}: update")
    if not parts:
        return "chore: update"
    subject = "; ".join(parts)
    if len(subject) > MAX_SUBJECT:
        names = ", ".join(problem_groups)
        if names and len(labels) == 0:
            subject = f"chore: update multiple problems ({names})"
        elif names:
            subject = f"chore: update {names} and other files"
        else:
            subject = f"chore: update {', '.join(labels)}"
    return subject


def _problem_line(name: str, files: list, root) -> str:
    """One English description line for a problem's changed files."""
    is_new = all(not gitutil.in_head(c.path, root=root) for c in files)
    solutions: list[str] = []
    tests: set[str] = set()
    readme = False
    others: list[str] = []
    for change in files:
        path = change.path.replace("\\", "/")
        if changes_mod.IMPLEMENTATION_RE.match(path):
            solutions.append(path.split("/", 1)[1])
        elif changes_mod.TEST_RE.match(path):
            tests.add(Path(path).stem)
        elif path == f"{name}/README.md":
            readme = True
        else:
            others.append(path.split("/", 1)[1] if "/" in path else path)
    parts: list[str] = []
    if solutions:
        parts.append(", ".join(sorted(set(solutions))))
    if tests:
        parts.append(f"{len(tests)} test(s)")
    if readme:
        parts.append("README")
    parts.extend(sorted(set(others)))
    verb = "add problem" if is_new else "update"
    detail = f" ({'; '.join(parts)})" if parts else ""
    return f"- {name}: {verb}{detail}"


def _other_lines(others: list) -> list[str]:
    """One English description line per non-problem label."""
    grouped: dict[str, list[str]] = {}
    for change in others:
        label = changes_mod.other_label(change.path)
        grouped.setdefault(label, []).append(change.path.replace("\\", "/"))
    lines: list[str] = []
    for label in sorted(grouped):
        shown: list[str] = []
        for path in grouped[label]:
            first, _, rest = path.partition("/")
            shown.append(rest if first == label and rest else path)
        lines.append(f"- {label}: update {', '.join(shown)}")
    return lines


def auto_body(problem_groups: dict[str, list], others: list, root=None) -> str:
    """Build a short English description body for a commit."""
    if root is None:
        root = gitutil.ROOT
    lines = [_problem_line(name, files, root) for name, files in problem_groups.items()]
    lines += _other_lines(others)
    return "\n".join(lines)


def finalize_message(subject: str, body: str | None = None, add_trailer: bool = True) -> str:
    """Combine subject/body and append the attribution trailer once."""
    message = subject.strip()
    if not message:
        raise ValueError("commit message subject is empty")
    if body and body.strip():
        message += "\n\n" + body.strip()
    if add_trailer and not TRAILER_RE.search(message):
        message += "\n\n" + trailer()
    return message


def validate_subject(subject: str) -> str | None:
    """Return a warning string for style issues, or None."""
    first_line = subject.strip().splitlines()[0] if subject.strip() else ""
    if len(first_line) > MAX_SUBJECT:
        return f"subject is {len(first_line)} chars (recommended <= {MAX_SUBJECT})"
    return None
