#!/usr/bin/env python3
"""Show the repository state grouped by problem.

Usage:
    python scripts/repo_management/show_repo_status.py
"""
from __future__ import annotations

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

    try:
        if not gitutil.is_repo(root):
            print(f"ERROR: not a git repository: {root}", file=sys.stderr)
            return 1

        branch = gitutil.current_branch(root)
        commits = gitutil.count_commits(root)
        remotes = gitutil.remotes(root)
        upstream = gitutil.upstream(root)
        last = gitutil.last_commit_summary(root)

        print(f"Repository: {root}")
        print(f"Branch:     {branch}")
        print(f"Commits:    {commits}")
        print(f"Remote:     {', '.join(remotes) if remotes else 'none'}")
        if upstream:
            print(f"Upstream:   {upstream}")
        if last:
            print(f"HEAD:       {last}")

        all_changes = gitutil.get_changes(root)
        if not all_changes:
            print("\nWorking tree clean — nothing to commit.")
            return 0

        problem_groups, others = changes_mod.group_changes(all_changes)
        print(f"\nWorking tree: {len(all_changes)} changed file(s)")
        for name, files in problem_groups.items():
            problem_dir = root / name
            if not changes_mod.has_implementation(problem_dir):
                note = "no implementation yet"
            elif changes_mod.needs_tests(files):
                note = "tests will run on save"
            else:
                note = "no tests needed"
            is_new = not gitutil.in_head(name, root=root)
            new_tag = " [new problem]" if is_new else ""
            print(f"  {name}{new_tag}  ({note})")
            for change in files:
                print(f"    {change.code}  {change.path}")
        if others:
            print("  other files:")
            for change in others:
                print(f"    {change.code}  {change.path}")

        print("\nNext:")
        first_problem = next(iter(problem_groups), None)
        if first_problem:
            print(f"  python scripts/repo_management/commit_changes.py --problem {first_problem} -m \"{first_problem}: ...\"")
            total_in_first = len(problem_groups[first_problem])
            if total_in_first < len(all_changes):
                print("  python scripts/repo_management/commit_changes.py   # commit everything changed")
        else:
            print("  python scripts/repo_management/commit_changes.py -m \"scripts: ...\"")
        return 0
    except gitutil.GitError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
