---
name: quera-add-edge-tests
description: "Add edge-case tests to p<N>/tests/<k>.in and .out with a precisely computed expected output (boundary min/max values, empty input, duplicates)."
---

# quera-add-edge-tests

Adding a few edge-case tests (minimum/maximum allowed values, etc.) with an
exactly computed expected output is encouraged.

- Files: `p<N>/tests/<k>.in` and `p<N>/tests/<k>.out`, next free number `k`.
- Never overwrite existing test files.
- Compute the expected output exactly (by hand or a small throwaway script);
  never guess.
- Re-run `quera-run-tests` after adding tests.
