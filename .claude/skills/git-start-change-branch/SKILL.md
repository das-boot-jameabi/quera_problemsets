---
name: git-start-change-branch
description: "Create a category branch from master (start_change_branch.py) before changing files: solve/p<N>, tests/p<N>, add/p<N>, scripts/<topic>, docs/<topic>. Never commit on master."
---

# git-start-change-branch

```bash
python scripts/repo_management/start_change_branch.py <category> <name>
```

Categories:
| category | branch | example |
|---|---|---|
| `solve` | `solve/p<N>` | `solve p280` |
| `tests` | `tests/p<N>` | `tests p280` |
| `add` | `add/p<N>` | `add p3537` |
| `scripts` | `scripts/<topic>` | `scripts reorganize-folders` |
| `docs` | `docs/<topic>` | `docs agents-git-section` |

- Refuses when the working tree has uncommitted changes; commit or finish them
  first. Do not move files out of the repo to work around it.
- Creates the branch from `master` (fast-forwarding `origin/master` when a
  remote exists) and switches to it.
- Do not use `git` directly; see `git-branch-rules`.
