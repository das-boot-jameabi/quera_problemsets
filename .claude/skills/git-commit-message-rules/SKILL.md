---
name: git-commit-message-rules
description: "Commit message rules: short English subject with a prefix (p<N>: ..., scripts: ..., docs: ...), short English body."
---

# git-commit-message-rules

Short, English, with a prefix:
- `p3429: implement solution`
- `p3429: fix edge case for empty input`
- `p3429: add edge-case tests`
- `p3537: add problem` (when creating the skeleton with `create_problem.py`)
- `scripts: update test runner`

Body/description is English and brief; if `-d` is omitted,
`commit_changes.py` generates it. `commit_changes.py` appends the
`Co-Authored-By` trailer (unless `--no-trailer`).
