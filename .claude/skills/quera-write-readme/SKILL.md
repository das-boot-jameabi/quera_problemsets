---
name: quera-write-readme
description: "Step 5 of Quera problem setup: write p<N>/README.md from the extracted markdown (write_readme.py). Never overwrites an existing README."
---

# quera-write-readme

Write `p<N>/README.md`.

- Module: `scripts/problem_setup/steps/write_readme.py`
- Function: `write_readme(problem_dir, content) -> (path, written)`
- Writes UTF-8 with LF line endings; returns `written=False` if the file
  already exists (existing README is never overwritten).
- README content is the verbatim Quera statement; see `quera-readme-rules`.
