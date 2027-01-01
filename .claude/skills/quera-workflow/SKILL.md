---
name: quera-workflow
description: "End-to-end workflow from a Quera link (or no link) to a committed/pushed solution on GitHub: pick problem, create skeleton, branch, implement, test, upload to Quera, commit and open PR. Supports several problems in a row."
---

# quera-workflow

Workflow for ONE problem:

1. **Pick the problem** — if the user gave a link or number, use it.
   Otherwise run `quera-pick-problem` (user logs in; bank filtered to
   most-solved unsolved problem; first row).
2. **Create the skeleton** — `quera-create-problem` (steps 1-9; see
   `quera-parse-url` ... `quera-open-vscode`). Do this AFTER step 3.
3. **Start the problem branch BEFORE creating files** — `git-status-and-history`
   → `git-start-change-branch add p<N>`. Order matters: `start_change_branch`
   refuses a dirty working tree, so creating the skeleton first would block
   the branch. Run step 3 before step 2 (clean tree on `master` is enough).
   Then run step 2 on that branch.
4. **Solve** (only when the user explicitly asks) —
   `quera-implement-solution` → `quera-run-tests` until all pass
   (add edge cases via `quera-add-edge-tests`).
5. **Commit and push** — skeleton only: `git-commit-changes -p p<N> --no-test
   -m "p<N>: add problem"` (the empty template cannot pass tests, so `--no-test`
   is expected here); after the solution: `git-commit-changes -p p<N>
   -m "p<N>: add problem and implement solution"` (tests must pass). Then
   `git-finish-branch`
   (PR ends with the Claude Code attribution line).
6. **Upload to Quera** (user's confirmation) — `quera-upload-submission`
   (the user logs in in the opened window) → `quera-confirm-acceptance`.
7. **Result** —
   - ACCEPTED: the user merges the PR, then `git-sync-after-merge`.
   - REJECTED: fix the code, `quera-run-tests`, commit again on the same
     branch and push; do not upload again without the user's confirmation.

## چند مسئله (two or more problems)

When the user says "۲ تا" / "چند تا" / "solve N problems", use the skill
`quera-multi-problem` (it has the full loop). The notes below are its summary:

1. Repeat steps 1–7 once per problem, one branch and one PR per problem.
2. After each accepted upload, re-run `quera-pick-problem` to choose the next
   problem (the list changes; never reuse the previous number).
3. Keep skeleton and solution on the SAME branch (`add/p<N>`) unless the
   skeleton PR was already merged and synced (`git-sync-after-merge`), because
   `start_change_branch solve p<N>` branches from `master`, where the
   skeleton does not exist yet.
4. Finish the current problem up to the commit/PR before starting the next
   one (an uncommitted problem folder would be refused by
   `start_change_branch`).
5. Stop and report after each problem if the upload is rejected or the user
   must merge PRs; do not spend more attempts without the user.
6. At the end, list each problem with its branch/PR link and upload result.

Rules: `git-branch-rules`, `git-commit-message-rules`, `git-forbidden-ops`,
`quera-solution-policy`, `graphify-usage`.
