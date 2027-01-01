---
name: quera-problem-layout
description: "Repository layout for Quera problems: p<N>/README.md, p<N>/tests/<k>.in/.out, p<N>/<lang>/main.<ext>; sample number equals test number, unnumbered sample is 1."
---

# quera-problem-layout

- Each problem lives in `p<number>/` (number from the end of the URL, e.g.
  `https://quera.org/problemset/3537/` -> `p3537/`).
- `p<N>/README.md` — statement copied verbatim from Quera (reference:
  `p3537/README.md`).
- `p<N>/tests/<k>.in` and `<k>.out` — tests. The sample number in the README
  is the test number; an unnumbered sample is test `1`.
- `p<N>/<lang>/main.<ext>` — solution file, copied from the empty template in
  `code_templates/`.
- `scripts/problem_setup/create_problem.py` builds the skeleton;
  `scripts/problem_testing/run_problem_tests.py` runs the tests.
