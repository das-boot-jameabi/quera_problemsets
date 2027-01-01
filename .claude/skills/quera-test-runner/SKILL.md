---
name: quera-test-runner
description: "How to run the problem tests: run_problem_tests.py options (--lang, --timeout, --strict, --verbose) and exit codes 0 passed, 1 failed test, 2 setup error."
---

# quera-test-runner

```bash
python scripts/problem_testing/run_problem_tests.py p<N>
```

Options: `--lang cxx`, `--timeout 5`, `--strict`, `--verbose`.

Exit codes: `0` all passed, `1` failing test, `2` setup error.

All languages in the problem folder are compiled/run in a temporary directory.
Use the `quera-run-tests` skill for the action.
