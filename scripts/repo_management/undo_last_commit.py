#!/usr/bin/env python3
"""Undo the last commit while keeping all its changes in the working tree.

Usage:
    python scripts/repo_management/undo_last_commit.py
    python scripts/repo_management/undo_last_commit.py --dry-run

Safety:
    - Never deletes or resets file contents (only moves the branch pointer back).
    - Refuses to undo a commit that is already pushed to the upstream branch.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from repo_lib import gitutil  # noqa: E402


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Undo the last commit (keep changes)")
    parser.add_argument("--dry-run", action="store_true", help="only show what would be undone")
    args = parser.parse_args(argv)

    try:
        if not gitutil.is_repo(root):
            raise gitutil.GitError(f"not a git repository: {root}")
        if not gitutil.has_head(root):
            print("No commits to undo.")
            return 0

        summary = gitutil.last_commit_summary(root)
        upstream = gitutil.upstream(root)
        if upstream and gitutil.is_ancestor("HEAD", upstream, root=root):
            print(
                f"ERROR: commit {summary} is already pushed to {upstream}; "
                "undoing it would rewrite published history. "
                "Make a new commit fixing it instead.",
                file=sys.stderr,
            )
            return 1

        if args.dry_run:
            print(f"Would undo: {summary} (changes stay in the working tree)")
            return 0

        if gitutil.count_commits(root) == 1:
            gitutil.run_git(["update-ref", "-d", "HEAD"], root=root)
        else:
            gitutil.run_git(["reset", "--soft", "HEAD~1"], root=root)

        print(f"Undid commit: {summary}")
        print("All changes are still in the working tree (staged).")
        print("Use `python scripts/repo_management/commit_changes.py` to commit again.")
        return 0
    except gitutil.GitError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
