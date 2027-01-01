---
name: quera-open-vscode
description: "Step 9 of Quera problem setup: open the problem folder in VS Code (open_vscode.py). Mandatory; failure makes create_problem.py exit 1. There is no flag to skip it."
---

# quera-open-vscode

Open `p<N>/` in VS Code.

- Module: `scripts/problem_setup/steps/open_vscode.py`
- Function: `open_in_vscode(path, timeout=15.0) -> bool`
- Runs `code <path>`; on Windows also checks the standard VS Code install
  locations when `code` is not on PATH.
- There is no option to skip this step. If it fails, `create_problem.py` exits
  with code 1 and prints an error: report it to the user and tell them to fix
  the `code` CLI and open the folder manually.
