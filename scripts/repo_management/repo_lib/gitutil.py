"""Low-level git command helpers.

Every function takes an explicit ``root`` directory so the scripts can be
tested against temporary repositories.
"""
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


class GitError(RuntimeError):
    """A git command failed or git is unavailable."""


def run_git(args: list[str], root: Path = ROOT, check: bool = True) -> tuple[str, int]:
    """Run ``git <args>`` in ``root``; return (stdout, returncode)."""
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError as exc:
        raise GitError("git is not installed or not on PATH") from exc
    if check and proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        raise GitError(f"git {' '.join(args)} failed: {detail}")
    return proc.stdout, proc.returncode


def is_repo(root: Path = ROOT) -> bool:
    _, rc = run_git(["rev-parse", "--git-dir"], root=root, check=False)
    return rc == 0


@dataclass
class Change:
    """One entry of ``git status --porcelain``."""

    code: str  # two-character porcelain status, e.g. " M", "??"
    path: str  # posix-style path relative to the repo root

    @property
    def untracked(self) -> bool:
        return self.code == "??"

    @property
    def staged(self) -> bool:
        return not self.untracked and self.code[0] != " "

    @property
    def unstaged(self) -> bool:
        return not self.untracked and self.code[1] != " "

    @property
    def deleted(self) -> bool:
        return "D" in self.code


def get_changes(root: Path = ROOT) -> list[Change]:
    """All worktree changes (staged, unstaged and untracked), sorted by path."""
    out, _ = run_git(
        [
            "-c", "core.quotepath=false",
            "status", "--porcelain=v1", "--untracked-files=all",
        ],
        root=root,
    )
    changes: list[Change] = []
    for line in out.splitlines():
        if len(line) < 4:
            continue
        code = line[:2]
        path = line[3:]
        if " -> " in path:  # rename/copy entry: keep the new path
            path = path.split(" -> ", 1)[1]
        if path.startswith('"') and path.endswith('"'):
            path = path[1:-1]
        changes.append(Change(code=code, path=path))
    return changes


def has_head(root: Path = ROOT) -> bool:
    _, rc = run_git(["rev-parse", "--verify", "-q", "HEAD"], root=root, check=False)
    return rc == 0


def current_branch(root: Path = ROOT) -> str:
    out, rc = run_git(["symbolic-ref", "--short", "-q", "HEAD"], root=root, check=False)
    if rc == 0 and out.strip():
        return out.strip()
    out, _ = run_git(["rev-parse", "--short", "HEAD"], root=root, check=False)
    return out.strip() or "(no commits)"


def count_commits(root: Path = ROOT) -> int:
    if not has_head(root):
        return 0
    out, _ = run_git(["rev-list", "--count", "HEAD"], root=root, check=False)
    try:
        return int(out.strip())
    except ValueError:
        return 0


def in_head(path: str, root: Path = ROOT) -> bool:
    """Does ``path`` exist as a tree entry in HEAD?"""
    if not has_head(root):
        return False
    _, rc = run_git(["cat-file", "-e", f"HEAD:{path}"], root=root, check=False)
    return rc == 0


def remotes(root: Path = ROOT) -> list[str]:
    out, _ = run_git(["remote"], root=root, check=False)
    return [line.strip() for line in out.splitlines() if line.strip()]


def upstream(root: Path = ROOT) -> str | None:
    out, rc = run_git(
        ["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"],
        root=root, check=False,
    )
    return out.strip() if rc == 0 and out.strip() else None


def is_ancestor(rev: str, other: str, root: Path = ROOT) -> bool:
    _, rc = run_git(["merge-base", "--is-ancestor", rev, other], root=root, check=False)
    return rc == 0


def check_identity(root: Path = ROOT) -> None:
    """Raise GitError with a clear message if git user.name/user.email are unset."""
    missing = []
    for key in ("user.name", "user.email"):
        out, rc = run_git(["config", "--get", key], root=root, check=False)
        if rc != 0 or not out.strip():
            missing.append(key)
    if missing:
        raise GitError(
            "git identity is not configured (missing: " + ", ".join(missing) + "). "
            "Run: git config --global user.name \"...\" && "
            "git config --global user.email \"...\""
        )


def stage(paths: list[str], root: Path = ROOT) -> None:
    """Stage the given paths (including deletions); never stages anything else."""
    if not paths:
        return
    run_git(["add", "-A", "--", *paths], root=root)


def stage_all(root: Path = ROOT) -> None:
    run_git(["add", "-A"], root=root)


def commit(message: str, root: Path = ROOT) -> str:
    """Create a commit and return its abbreviated hash."""
    run_git(["commit", "-m", message], root=root)
    out, _ = run_git(["rev-parse", "--short", "HEAD"], root=root)
    return out.strip()


def last_commit_summary(root: Path = ROOT) -> str:
    if not has_head(root):
        return ""
    out, _ = run_git(["log", "-1", "--oneline"], root=root, check=False)
    return out.strip()


def push_branch(root: Path = ROOT) -> str:
    """Push the current branch; returns a human-readable result message."""
    remotes_list = remotes(root)
    if not remotes_list:
        return "no remote configured; push skipped"
    remote = "origin" if "origin" in remotes_list else remotes_list[0]
    branch = current_branch(root)
    if upstream(root):
        run_git(["push"], root=root)
    else:
        run_git(["push", "-u", remote, "HEAD"], root=root)
    return f"pushed {branch} to {remote}"


def branch_exists(branch: str, root: Path = ROOT) -> bool:
    _, rc = run_git(["rev-parse", "--verify", "-q", f"refs/heads/{branch}"], root=root, check=False)
    return rc == 0


def checkout(branch: str, root: Path = ROOT) -> None:
    run_git(["checkout", branch], root=root)


def create_branch(branch: str, root: Path = ROOT) -> None:
    run_git(["checkout", "-b", branch], root=root)


def delete_branch(branch: str, root: Path = ROOT) -> None:
    """Delete a local branch only if it is fully merged (git branch -d)."""
    run_git(["branch", "-d", branch], root=root)


def remote_url(name: str = "origin", root: Path = ROOT) -> str | None:
    out, rc = run_git(["remote", "get-url", name], root=root, check=False)
    return out.strip() if rc == 0 and out.strip() else None
