---
name: git-finish-branch
description: "Push the current change branch to GitHub and open a pull request (finish_change_branch.py). Never runs on master; without --sync only pushes."
---

# git-finish-branch

```bash
python scripts/repo_management/finish_change_branch.py
```

- Refuses on `master` or with uncommitted changes.
- Pushes the current branch to `origin` and prints the pull-request link.
- PR description must end with:
  `🤖 Generated with [Claude Code](https://claude.com/claude-code)`
- Do not use `gh` directly; this script is the only allowed way to push/PR.
- After the PR is merged, run `git-sync-after-merge`.
