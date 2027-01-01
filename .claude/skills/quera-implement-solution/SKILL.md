---
name: quera-implement-solution
description: "Implement the solution for a problem in its existing template file (p<N>/<lang>/main.<ext>). Only use when the user explicitly asks to solve/implement the problem."
---

# quera-implement-solution

Only run when the user explicitly asks («حلش کن»، «راه‌حل بده»، «پیاده‌سازی کن»).
Until then the code file stays the empty template.

- Write the code in the existing template file
  `p<N>/<lang>/main.<ext>` (do not create new files or change the folder
  structure).
- Language folders are listed in `quera-template-langs`.
- After implementing, run the tests with `quera-run-tests` and keep fixing
  until all pass.
- Do not paste the code in the reply; report the file path and test result.
