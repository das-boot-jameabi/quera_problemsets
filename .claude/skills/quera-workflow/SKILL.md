---
name: quera-workflow
description: "End-to-end workflow from a Quera link (or no link) to a committed/pushed solution on GitHub: pick problem, create skeleton, branch, implement, test, upload to Quera, commit and open PR."
---

# quera-workflow

1. **Pick the problem** — if the user gave a link or number, use it.
   Otherwise run `quera-pick-problem` (user logs in; bank filtered to
   most-solved unsolved problem; first row).
2. **Create the skeleton** — `quera-create-problem` (steps 1-9; see
   `quera-parse-url` ... `quera-open-vscode`).
3. **Commit the skeleton** — `git-status-and-history` →
   `git-start-change-branch add p<N>` → `git-commit-changes -m "p<N>: add problem"`
   → `git-finish-branch`.
4. **Solve** (only when the user explicitly asks) —
   `git-start-change-branch solve p<N>` → `quera-implement-solution` →
   `quera-run-tests` until all pass (add edge cases via `quera-add-edge-tests`).
5. **Commit and push** — `git-commit-changes -m "p<N>: implement solution"` →
   `git-finish-branch` (PR ends with the Claude Code attribution line).
6. **Upload to Quera** (user's confirmation) — `quera-upload-submission`
   (the user logs in in the opened window) → `quera-confirm-acceptance`.
7. **Result** —
   - ACCEPTED: the user merges the PR, then `git-sync-after-merge`.
   - REJECTED: fix the code, `quera-run-tests`, repeat step 5; do not upload
     again without the user's confirmation.

Rules: `git-branch-rules`, `git-commit-message-rules`, `git-forbidden-ops`,
`quera-solution-policy`, `graphify-usage`.
