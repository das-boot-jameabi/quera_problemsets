---
name: git-branch-rules
description: "Git branch rules: every change is on its own category branch (solve/, tests/, add/, scripts/, docs/); never commit on master; never use git/gh directly, only the scripts in scripts/repo_management/."
---

# git-branch-rules

- Every change is made on its own branch whose name starts with its category:
  `solve/p<N>`, `tests/p<N>`, `add/p<N>`, `scripts/<topic>`, `docs/<topic>`.
- Never commit on `master`.
- Do not use `git` or `gh` directly; `.claude/settings.json` and
  `agent_bash_guard.py` enforce this. Use the scripts in
  `scripts/repo_management/`:
  - `start_change_branch.py` (`git-start-change-branch`)
  - `show_repo_status.py` (`git-status-and-history`)
  - `commit_changes.py` (`git-commit-changes`)
  - `finish_change_branch.py` (`git-finish-branch`, `git-sync-after-merge`)
  - `show_commit_history.py` (`git-status-and-history`)
  - `undo_last_commit.py` (`git-undo-last-commit`)
- Script output and errors are English.
