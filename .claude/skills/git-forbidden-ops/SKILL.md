---
name: git-forbidden-ops
description: "Forbidden git operations: never use --force, reset --hard, or rebase on shared history."
---

# git-forbidden-ops

- Never use `--force`.
- Never use `reset --hard`.
- Never `rebase` shared history.
- Direct `git`/`gh` use is disallowed for agents; use the repo scripts
  (`git-branch-rules`).
