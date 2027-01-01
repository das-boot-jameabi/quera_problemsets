---
name: git-sync-after-merge
description: "After a PR is merged, sync master and delete the merged local branch (finish_change_branch.py --sync)."
---

# git-sync-after-merge

```bash
python scripts/repo_management/finish_change_branch.py --sync
```

- Fetches `origin`, checks the branch is merged into `origin/master`, switches
  to `master`, fast-forwards it and deletes the local branch.
- Fails if the branch is not merged; the PR must be merged with a merge commit
  or rebase (not squash) for the check to pass.
- Never runs on `master`.
