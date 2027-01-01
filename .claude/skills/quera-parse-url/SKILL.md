---
name: quera-parse-url
description: "Step 1 of Quera problem setup: extract the problem number from a Quera URL or bare number (parse_url.py). Use when turning a link like https://quera.org/problemset/3537/ into p3537."
---

# quera-parse-url

Extract the problem number from a Quera link or a bare number.

- Module: `scripts/problem_setup/steps/parse_url.py`
- Functions: `parse_problem_number(target) -> int`, `problem_url(number) -> str`
- Accepts: `https://quera.org/problemset/3537/`, `3537`, `p3537`.
- Rejects: anything without a positive problem number (raises `ValueError`).
- Output: problem number; canonical URL `https://quera.org/problemset/<number>/`.
- Folder name: `p<number>/` at the repository root.

Normally run through `quera-create-problem`; use this skill alone only when
you already have a link and need the number or canonical URL.
