---
name: git-commit-changes
description: "Test, stage and commit changes on the current category branch (commit_changes.py). Refuses on master and for files outside the branch category; aborts if tests fail."
---

# git-commit-changes

```bash
python scripts/repo_management/commit_changes.py -m "p280: implement solution"
python scripts/repo_management/commit_changes.py -m "p280: ..." -d "Short English description."
python scripts/repo_management/commit_changes.py -p p3539 -m "p3539: add problem"
python scripts/repo_management/commit_changes.py --dry-run
```

- Refuses on `master`; start a branch first (`git-start-change-branch`).
- Rejects files that do not match the branch category (e.g. `scripts/` changes
  on `solve/p280`).
- Runs the problem tests when code or tests changed; a failing test aborts the
  commit. `--no-test` skips (avoid unless asked).
- `-p p<N>` commits only that problem's files.
- Stages only the selected files and adds the `Co-Authored-By` trailer
  (unless `--no-trailer`).
- Commit message rules: `git-commit-message-rules`.
- After a meaningful change, commit; when the work is done, run
  `git-finish-branch`.
