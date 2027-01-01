---
name: quera-extract-readme
description: "Step 3 of Quera problem setup: convert the Quera problem page HTML into the project's README.md markdown format (extract_readme.py). Use to turn fetched HTML into the verbatim problem statement."
---

# quera-extract-readme

Convert the problem page HTML into `README.md` content matching `p3537/README.md`.

- Module: `scripts/problem_setup/steps/extract_readme.py`
- Function: `html_to_readme(html, number, url) -> str`
- Statement comes from the element with `aria-hidden="true"` containing the
  time/memory limits; title is the page `<h1>`.
- Conversion is verbatim: paragraphs, headings, lists, code blocks, images,
  math (`\(..\)` -> `$..$`, `\[..\]` -> `$$..$$`), tables, links.
- Statement text is copied exactly from Quera: never rewrite or summarize.
- Rules/details live in `extract_readme.py`.
