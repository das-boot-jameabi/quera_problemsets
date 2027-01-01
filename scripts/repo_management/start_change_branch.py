#!/usr/bin/env python3
"""Start a change: create a category branch from master.

Usage:
    python scripts/repo_management/start_change_branch.py solve p280
    python scripts/repo_management/start_change_branch.py tests p280
    python scripts/repo_management/start_change_branch.py add p3537
    python scripts/repo_management/start_change_branch.py scripts reorganize-folders
    python scripts/repo_management/start_change_branch.py docs agents-git-section

Branch names: solve/p<N>, tests/p<N>, add/p<N>, scripts/<topic>, docs/<topic>.

What it does:
    1. Refuses if the working tree has uncommitted changes.
    2. Switches to master and, when a remote exists, fast-forwards it.
    3. Creates the new branch from master and switches to it.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from repo_lib import branches, gitutil  # noqa: E402

MAIN = "master"
# Git hooks that refuse commits/pushes on master; enabled for every repo started here
HOOKS_DIR = "scripts/repo_management/git_hooks"


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Create a change branch from master")
    parser.add_argument("category", choices=sorted(branches.NAME_RULES))
    parser.add_argument("name", help="problem (p280 or 280) or topic (reorganize-folders)")
    parser.add_argument(
        "--carry", action="store_true",
        help="carry uncommitted changes onto the new branch instead of refusing",
    )
    args = parser.parse_args(argv)

    try:
        if not gitutil.is_repo(root):
            raise gitutil.GitError(f"not a git repository: {root}")
        branch = branches.make_name(args.category, args.name)

        if gitutil.get_changes(root) and not args.carry:
            raise gitutil.GitError(
                "working tree has uncommitted changes; commit or finish them first "
                "(python scripts/repo_management/commit_changes.py), or pass --carry"
            )
        if gitutil.branch_exists(branch, root):
            raise gitutil.GitError(f"branch {branch} already exists")

        gitutil.checkout(MAIN, root)
        remotes = gitutil.remotes(root)
        if remotes:
            remote = "origin" if "origin" in remotes else remotes[0]
            gitutil.run_git(["pull", "--ff-only", remote, MAIN], root=root)
        gitutil.create_branch(branch, root)
        gitutil.run_git(["config", "core.hooksPath", HOOKS_DIR], root=root)
        print(f"Created branch {branch} from {MAIN}.")
        print("Make the change, then run commit_changes.py to commit it.")
        return 0
    except (gitutil.GitError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
