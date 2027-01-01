---
name: quera-create-problem
description: "Run the full Quera problem setup for a link or number: runs steps 1-9 (parse URL, fetch page, extract README, create dirs, write README, copy template, parse examples, write tests, open VS Code). Use when the user sends a Quera problem link."
---

# quera-create-problem

Orchestrator for the 9 setup steps. When the user sends a problem link,
run it directly without asking further questions:

```bash
python scripts/problem_setup/create_problem.py "https://quera.org/problemset/<N>/"
```

Options:
- `--lang py` (or `c`, `cxx`, `ts`, `go`, `rs`, `js`, `java`); several:
  `--lang py,cxx`. Default is C++ (`cxx`).
- `--html <path>` to read a saved HTML page instead of downloading.

Steps run in order; each is its own module in `scripts/problem_setup/steps/`
(see the `quera-parse-url` ... `quera-open-vscode` skills):
1. parse_url, 2. fetch_page, 3. extract_readme, 4. create_dirs,
5. write_readme, 6. copy_template, 7. parse_examples, 8. write_tests,
9. open_vscode (mandatory; failure = exit 1).

Rules:
- No existing file or folder is overwritten; only missing parts are added.
- Output and comments of scripts are English.
- Do NOT implement the solution unless the user explicitly asks
  (`quera-solution-policy`).
- After success, the skeleton is on `master` as untracked files: start a
  branch with `git-start-change-branch add p<N>` and commit
  (`git-commit-changes`).
