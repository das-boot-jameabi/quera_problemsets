---
name: quera-write-tests
description: "Step 8 of Quera problem setup: write sample tests into p<N>/tests/<name>.in and .out (write_tests.py). Existing test files are never overwritten."
---

# quera-write-tests

Write the extracted samples as test files.

- Module: `scripts/problem_setup/steps/write_tests.py`
- Function: `write_tests(problem_dir, examples) -> (written, skipped)`
- Files: `p<N>/tests/<name>.in` and `p<N>/tests/<name>.out`, UTF-8.
- Sample number in README = test number; unnumbered sample = `1`.
- Existing files are kept, only missing ones are added.
- Extra edge-case tests are encouraged (`quera-edge-tests`).
