---
name: quera-create-dirs
description: "Step 4 of Quera problem setup: create the p<N>/ and p<N>/tests/ folders (create_dirs.py). Never deletes or overwrites anything."
---

# quera-create-dirs

Create the problem folder structure.

- Module: `scripts/problem_setup/steps/create_dirs.py`
- Function: `ensure_problem_dirs(problem_dir) -> list[Path]`
- Creates `p<N>/` and `p<N>/tests/` if missing; existing folders are kept.
- Layout: `p<N>/README.md`, `p<N>/tests/<k>.in`, `p<N>/tests/<k>.out`,
  `p<N>/<lang>/main.<ext>`.
