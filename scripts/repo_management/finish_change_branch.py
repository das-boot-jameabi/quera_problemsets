#!/usr/bin/env python3
"""Finish a change: push its branch and open a pull request; sync after merge.

Usage:
    python scripts/repo_management/finish_change_branch.py          # push, print PR link
    python scripts/repo_management/finish_change_branch.py --sync   # after merging the PR
    python scripts/repo_management/finish_change_branch.py --branch scripts/foo  # another local branch

What it does:
    Default: refuses on master or with uncommitted changes, pushes the
    current branch to origin and prints the pull-request link.
    --branch: push (or --sync) that existing local change branch instead of
              the current one; after a push the repo returns to the branch
              it started on.
    --sync:  fetches origin, checks the branch is merged into origin/master,
             switches to master, fast-forwards it and deletes the local branch.

Note: --sync detects merges by ancestry, so the PR must be merged with a
merge commit or a rebase (not "squash and merge") for the check to pass.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from repo_lib import branches, gitutil  # noqa: E402

MAIN = "master"
REMOTE = "origin"


def pull_request_url(remote_url: str, branch: str) -> str | None:
    """Build a GitHub 'open pull request' link from an origin URL."""
    match = re.search(r"github\.com[:/]([^/]+)/([^/\s]+?)(?:\.git)?/?$", remote_url.strip())
    if not match:
        return None
    owner, repo = match.group(1), match.group(2)
    return f"https://github.com/{owner}/{repo}/compare/{branch}?expand=1"


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Push a change branch and open its pull request")
    parser.add_argument("--sync", action="store_true",
                        help="after the PR is merged: update master and delete the local branch")
    parser.add_argument("--branch", metavar="NAME",
                        help="finish this existing local change branch instead of the current one")
    args = parser.parse_args(argv)

    try:
        if not gitutil.is_repo(root):
            raise gitutil.GitError(f"not a git repository: {root}")
        original = gitutil.current_branch(root)
        branch = args.branch or original
        if branches.is_master(branch):
            raise ValueError("you are on master; finish runs from a change branch")
        if branches.category_of(branch) is None:
            raise ValueError(f"branch {branch!r} does not follow a category name")
        if args.branch and not gitutil.branch_exists(branch, root):
            raise gitutil.GitError(f"branch {branch} does not exist")
        if gitutil.get_changes(root):
            raise gitutil.GitError("uncommitted changes; commit them first (commit_changes.py)")
        if REMOTE not in gitutil.remotes(root):
            raise gitutil.GitError(f"no {REMOTE!r} remote configured")

        switched = branch != original
        if switched:
            gitutil.checkout(branch, root)

        if not args.sync:
            try:
                gitutil.run_git(["push", "-u", REMOTE, branch], root=root)
            finally:
                if switched:
                    gitutil.checkout(original, root)
            print(f"Pushed {branch} to {REMOTE}.")
            url = pull_request_url(gitutil.remote_url(REMOTE, root) or "", branch)
            if url:
                print(f"Open a pull request: {url}")
            sync_cmd = "python scripts/repo_management/finish_change_branch.py --sync"
            if args.branch:
                sync_cmd += f" --branch {branch}"
            print(f"After it is merged on GitHub, run: {sync_cmd}")
            return 0

        try:
            gitutil.run_git(["fetch", REMOTE, MAIN], root=root)
            if not gitutil.is_ancestor(branch, f"{REMOTE}/{MAIN}", root=root):
                raise gitutil.GitError(
                    f"{branch} is not merged into {REMOTE}/{MAIN} yet "
                    "(merge the pull request on GitHub with a merge commit or rebase)"
                )
            gitutil.checkout(MAIN, root)
            gitutil.run_git(["pull", "--ff-only", REMOTE, MAIN], root=root)
            gitutil.delete_branch(branch, root)
        except gitutil.GitError:
            if switched and gitutil.current_branch(root) == branch:
                gitutil.checkout(original, root)
            raise
        print(f"Synced {MAIN} and deleted local branch {branch}.")
        return 0
    except (gitutil.GitError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
