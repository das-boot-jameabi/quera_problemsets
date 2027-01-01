#!/usr/bin/env python3
"""Show commit history, optionally for one problem.

Usage:
    python scripts/repo_management/show_commit_history.py
    python scripts/repo_management/show_commit_history.py p3429
    python scripts/repo_management/show_commit_history.py 3429 -n 5 --stat
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from repo_lib import changes as changes_mod  # noqa: E402
from repo_lib import gitutil  # noqa: E402


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Show recent commits")
    parser.add_argument("target", nargs="?",
                        help="problem (p3429 or 3429) or path to filter by")
    parser.add_argument("-n", "--limit", type=int, default=10,
                        help="number of commits (default: 10)")
    parser.add_argument("--stat", action="store_true", help="show changed files per commit")
    args = parser.parse_args(argv)

    try:
        if not gitutil.is_repo(root):
            raise gitutil.GitError(f"not a git repository: {root}")
        if not gitutil.has_head(root):
            print("No commits yet.")
            return 0

        log_args = ["log", "--oneline", f"-n{args.limit}"]
        if args.stat:
            log_args.append("--stat")
        if args.target:
            path_arg = args.target
            if "/" not in path_arg and "\\" not in path_arg:
                path_arg = changes_mod.normalize_problem(path_arg)
            log_args += ["--", path_arg]
        out, _ = gitutil.run_git(log_args, root=root)
        if not out.strip():
            print(f"No commits found for {args.target}.")
            return 0
        print(out.rstrip())
        return 0
    except (gitutil.GitError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
