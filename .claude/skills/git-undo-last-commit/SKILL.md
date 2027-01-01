---
name: git-undo-last-commit
description: "Undo the last commit while keeping all its changes in the working tree (undo_last_commit.py). Never deletes file contents and refuses pushed commits."
---

# git-undo-last-commit

```bash
python scripts/repo_management/undo_last_commit.py
python scripts/repo_management/undo_last_commit.py --dry-run
```

- Moves the branch pointer back one commit; file contents are kept.
- Refuses to undo a commit that is already pushed to its upstream branch.
- Never use `reset --hard` or rewrite shared history.
