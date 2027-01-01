---
name: quera-confirm-acceptance
description: "Decide whether to commit after a Quera upload: only an ACCEPTED (score 100) result allows committing; otherwise report the verdict and stop."
---

# quera-confirm-acceptance

After `quera-upload-submission`:
- Exit code 0 / `RESULT: ACCEPTED (score 100)`: the solution is accepted.
  Continue with the git skills: `git-start-change-branch` (if not on one),
  `git-commit-changes`, `git-finish-branch`.
- Exit code 1 / `RESULT: REJECTED`: report the verdict to the user and do NOT
  commit. Fix the code and re-run `quera-run-tests`, then ask the user before
  uploading again.
- Exit code 2 / PENDING or UNKNOWN: report that the judge did not finish (or
  the page could not be read); do NOT commit.
