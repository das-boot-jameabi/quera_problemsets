---
name: quera-run-tests
description: "Run the local tests for a Quera problem (run_problem_tests.py) and interpret exit codes: 0 all passed, 1 failing test, 2 setup error. Use after implementing or changing a solution or tests."
---

# quera-run-tests

```bash
python scripts/problem_testing/run_problem_tests.py p<N>
```

Options: `--lang cxx`, `--timeout 5`, `--strict`, `--verbose`.

Exit codes:
- `0` — all tests passed.
- `1` — at least one test failed (fix the code, then re-run).
- `2` — setup error (missing tests, compiler, layout...).

Every language present in the problem folder is compiled and run in a
temporary directory; the problem folder is left untouched. See
`quera-test-runner` for details. Do not commit until all tests pass.
