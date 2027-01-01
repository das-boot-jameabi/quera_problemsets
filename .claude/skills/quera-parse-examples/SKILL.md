---
name: quera-parse-examples
description: "Step 7 of Quera problem setup: extract sample input/output pairs from README.md (parse_examples.py). Handles headings like 'ورودی نمونه ۱' and unnumbered samples mapped to test 1."
---

# quera-parse-examples

Extract sample tests from the README markdown.

- Module: `scripts/problem_setup/steps/parse_examples.py`
- Function: `parse_examples(readme_text) -> list[(name, input, output)]`
- Reads `### ورودی نمونه <n>` / `### خروجی نمونه <n>` followed by fenced code
  blocks; Persian digits are normalized to ASCII.
- An unnumbered sample becomes test name `1`.
- If no samples are found the orchestrator prints a warning; report it to the
  user instead of inventing tests.
