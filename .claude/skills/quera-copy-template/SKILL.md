---
name: quera-copy-template
description: "Step 6 of Quera problem setup: copy the empty code template for each language into p<N>/<lang>/main.<ext> (copy_template.py). Default language is C++; supports --lang py,cxx,..."
---

# quera-copy-template

Copy the empty code template into the problem folder.

- Module: `scripts/problem_setup/steps/copy_template.py`
- Function: `ensure_template(problem_dir, lang, templates_dir) -> (dest, copied)`
- Templates live in `code_templates/<lang>/main.<ext>`; see `code_templates/README.md`.
- Languages: `cxx` (default, `main.cpp`), `c`, `py`, `ts`, `go`, `rs`, `java`, `js`
  (aliases like `cpp`, `python`, `rust` are accepted).
- Existing files are never overwritten.
- If a language has no template yet, a minimal skeleton is created in
  `code_templates/` first so future problems reuse it.
- The copied file is only a skeleton; do not implement the solution unless the
  user explicitly asks (`quera-solution-policy`).
