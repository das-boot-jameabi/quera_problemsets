#!/usr/bin/env python3
"""Harnessed commit: test touched problems, stage, and commit.

Usage:
    python scripts/repo_management/commit_changes.py
    python scripts/repo_management/commit_changes.py -m "p3429: implement solution"
    python scripts/repo_management/commit_changes.py -m "p3429: fix edge case" -d "Handle empty input without crashing."
    python scripts/repo_management/commit_changes.py --problem p3429 -m "p3429: fix edge case"
    python scripts/repo_management/commit_changes.py --problem p3429 --no-test
    python scripts/repo_management/commit_changes.py --dry-run
    python scripts/repo_management/commit_changes.py --push

What it does:
    1. Reads all worktree changes (staged, unstaged, untracked).
       Refuses to run on master, and refuses files that the current
       branch's category does not allow (see repo_lib/branches.py).
    2. Optionally restricts them to the given --problem folders.
    3. Runs scripts/problem_testing/run_problem_tests.py for every touched problem whose solution or tests
       changed; aborts (exit 1) if any test fails, unless --no-test.
    4. Builds the commit message: subject (-m or automatic) plus a short
       English description body (-d, a multi-line -m, or automatic).
    5. Stages ONLY the selected files and commits with the attribution trailer.
    6. With --push, pushes the current branch (skipped when no remote exists).

Exit codes: 0 = committed (or nothing to commit), 1 = tests failed / error.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from repo_lib import branches  # noqa: E402
from repo_lib import changes as changes_mod  # noqa: E402
from repo_lib import gitutil, messages  # noqa: E402

RESULT_RE = re.compile(r"Result:\s*(\d+)/(\d+)\s+tests passed")


def run_problem_tests(problem_dir: Path, root: Path) -> tuple[int, str]:
    """Run scripts/problem_testing/run_problem_tests.py for one problem; return (returncode, combined output)."""
    test_script = root / "scripts" / "problem_testing" / "run_problem_tests.py"
    if not test_script.is_file():
        test_script = SCRIPTS_DIR.parent / "problem_testing" / "run_problem_tests.py"
    proc = subprocess.run(
        [sys.executable, str(test_script), str(problem_dir)],
        cwd=str(root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def parse_result(output: str) -> tuple[int, int] | None:
    matches = RESULT_RE.findall(output)
    if not matches:
        return None
    passed, total = matches[-1]
    return int(passed), int(total)


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Test, stage and commit changes (the recommended way to commit)",
    )
    parser.add_argument("-m", "--message", help="commit subject (default: generated)")
    parser.add_argument(
        "-d", "--description",
        help="short English commit description/body (default: generated from the changes)",
    )
    parser.add_argument(
        "-p", "--problem", action="append", default=None,
        help="only commit changes for this problem (e.g. p3429 or 3429); repeatable",
    )
    parser.add_argument("--no-test", action="store_true", help="do not run tests first")
    parser.add_argument("--dry-run", action="store_true",
                        help="show what would be committed without changing anything")
    parser.add_argument("--push", action="store_true",
                        help="push the current branch after committing")
    parser.add_argument("--no-trailer", action="store_true",
                        help="do not append the Co-Authored-By trailer")
    args = parser.parse_args(argv)

    try:
        if not gitutil.is_repo(root):
            raise gitutil.GitError(f"not a git repository: {root}")

        all_changes = gitutil.get_changes(root)
        if not all_changes:
            print("Nothing to commit. Working tree is clean.")
            return 0

        if args.problem:
            selected_problems, selected_others = changes_mod.select_problems(
                all_changes, args.problem,
            )
        else:
            selected_problems, selected_others = changes_mod.group_changes(all_changes)

        selected = [c for files in selected_problems.values() for c in files]
        selected += selected_others
        selected.sort(key=lambda c: changes_mod.natural_key(c.path))

        # Every change must be on its own category branch, never on master
        branch = gitutil.current_branch(root)
        if branches.is_master(branch):
            raise ValueError(
                f"refusing to commit on {branch}; start a change branch first, e.g. "
                "python scripts/repo_management/start_change_branch.py solve p280"
            )
        scope = branches.scope_errors(branch, [c.path for c in selected])
        if scope:
            raise ValueError(
                "; ".join(scope) + " (move these files to a branch of the right category)"
            )

        # Build the commit message (subject + short English description body)
        if args.message:
            raw_message = args.message.strip()
            subject_part, _, inline_body = raw_message.partition("\n")
            subject = subject_part.strip()
            inline_body = inline_body.strip()
        else:
            subject = messages.auto_subject(selected_problems, selected_others, root=root)
            inline_body = ""
        if args.description is not None:
            body = args.description.strip()
        elif inline_body:
            body = inline_body
        else:
            body = messages.auto_body(selected_problems, selected_others, root=root)
        warning = messages.validate_subject(subject)
        if warning:
            print(f"  note: {warning}")

        print("Changes to commit:")
        for change in selected:
            print(f"  {change.code}  {change.path}")

        # Test plan for touched problems
        test_plan: list[tuple[str, list, str]] = []
        for name, files in selected_problems.items():
            problem_dir = root / name
            if not changes_mod.needs_tests(files):
                test_plan.append((name, files, "skip-docs"))
            elif not changes_mod.has_implementation(problem_dir):
                test_plan.append((name, files, "skip-no-impl"))
            else:
                test_plan.append((name, files, "run"))

        if args.dry_run:
            print("\nDry run — nothing staged or committed.")
            print(f"  subject: {subject}")
            if body:
                print("  description:")
                for line in body.splitlines():
                    print(f"    {line}")
            for name, _, mode in test_plan:
                label = {
                    "run": "tests would run",
                    "skip-docs": "tests not needed (README/docs only)",
                    "skip-no-impl": "tests skipped (no implementation yet)",
                }[mode]
                print(f"  {name}: {label}")
            if args.no_test:
                print("  tests disabled (--no-test)")
            return 0

        gitutil.check_identity(root)

        # Run tests before touching the index
        if not args.no_test:
            for name, _, mode in test_plan:
                if mode != "run":
                    continue
                problem_dir = root / name
                print(f"\nTesting {name} ...")
                returncode, output = run_problem_tests(problem_dir, root)
                if returncode != 0:
                    print(output.rstrip())
                    print(f"\nABORTED: tests failed for {name}; nothing was committed.")
                    print("Fix the code (or pass --no-test to skip tests).")
                    return 1
                result = parse_result(output)
                summary = f" ({result[0]}/{result[1]} passed)" if result else ""
                print(f"  {name}: tests passed{summary}")

        # Stage only the selected paths and commit
        gitutil.stage([c.path for c in selected], root=root)
        message = messages.finalize_message(
            subject, body=body, add_trailer=not args.no_trailer,
        )
        commit_hash = gitutil.commit(message, root=root)
        first_line = message.splitlines()[0]
        print(f"\nCommitted {commit_hash}: {first_line}")

        if args.push:
            print(f"  {gitutil.push_branch(root)}")
        return 0
    except (gitutil.GitError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
