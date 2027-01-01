---
name: git-status-and-history
description: "Inspect repository state and recent commits before starting work: show_repo_status.py and show_commit_history.py. Report unexpected changes to the user without touching them."
---

# git-status-and-history

Before starting work on a new problem:

```bash
python scripts/repo_management/show_repo_status.py
python scripts/repo_management/show_commit_history.py -n 5
```

- `show_repo_status.py` — current branch, HEAD, and changes grouped by problem.
- `show_commit_history.py [p3429] [-n 5] [--stat]` — recent commits, optionally
  for one problem.
- If there is an unexpected change you did not create, do not touch it; tell
  the user.
