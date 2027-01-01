---
name: quera-multi-problem
description: "Solve several Quera problems in a row (user says 2, 3, N problems, or 'چند تا'): one branch and one PR per problem, each problem uploaded and verified before the next, no merging by the agent. Use instead of repeating quera-workflow by hand."
---

# quera-multi-problem

Use when the user asks for more than one problem. Count = N (ask nothing; if the
user gave no number, N = 1 and use `quera-workflow`).

The user merges the PRs later, one by one, in their own time. The agent never
waits for a merge and never asks the user to merge between problems.

## Loop (repeat N times)

For each problem, starting from a clean `master`:

1. **Get the number**
   - The user gave numbers/links: use them in order.
   - Otherwise run `quera-pick-problem` (one number per run). Never reuse a
     number from an earlier run.
2. **Go to master**: `git-status-and-history`. The tree must be clean and on
   `master`. If you are on another branch after a finished problem, switch with
   `start_change_branch.py` (it always branches from `master`).
3. **Branch**: `git-start-change-branch add p<N>` (new problem) or
   `solve p<N>` (skeleton already on master).
4. **Skeleton**: `quera-create-problem` (skip if `p<N>/` already exists).
5. **Solve** (`quera-implement-solution`) → `quera-run-tests` until all pass;
   add `quera-add-edge-tests` if useful.
6. **Upload**: `quera-upload-submission` → `quera-confirm-acceptance`.
   - ACCEPTED: go on to step 7.
   - REJECTED / error: fix and re-test; a new upload needs the user's OK. If
     it still fails, stop the whole run and report (see Stop rules).
7. **Commit and push**: `git-commit-changes -p p<N> -m "p<N>: ..."` then
   `git-finish-branch` (push only; the script prints the PR link).
8. Record `p<N>`, branch, PR link, upload result. Next problem.

## Stop rules

- Upload rejected and not fixed: stop, report which problems are done.
- Login not completed (upload/picker `ERROR`): stop and tell the user.
- A problem whose skeleton is already on master (`p282`-style) is solved on
  `solve/p<N>`, never on a new `add/` branch.
- Do not run `--sync`, and do not start two problems at once; never leave an
  uncommitted problem folder before the next branch (the tree must be clean).

## Final report

One table: problem, branch, PR link, result. End with: "Merge the PRs in
GitHub in any order, then run `python scripts/repo_management/finish_change_branch.py --sync`
once per merged branch (`--branch NAME`)."

Rules: `git-branch-rules`, `git-commit-message-rules`, `git-forbidden-ops`,
`quera-solution-policy`.
