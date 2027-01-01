---
name: quera-template-langs
description: "Template languages and --lang options: default C++ (cxx); supported py, c, cxx, ts, go, rs, js, java; how to add a new language (copy_template.py and run_problem_tests.py)."
---

# quera-template-langs

- Default language is C++ (`cxx`).
- `--lang` values: `py`, `c`, `cxx`, `ts`, `go`, `rs`, `js`, `java`; several:
  `--lang py,cxx`.
- Empty templates live in `code_templates/` (guide: `code_templates/README.md`).
- To add a new language, update
  `scripts/problem_setup/steps/copy_template.py` and
  `scripts/problem_testing/run_problem_tests.py` (and `code_templates/`).
