---
name: quera-upload-submission
description: "Upload p<N>/<lang>/main.<ext> to quera.org, let the user log in manually, and wait for the judge result (upload_submission.py). Use when the user asks to upload/submit the solution to Quera."
---

# quera-upload-submission

```bash
python scripts/problem_upload/upload_submission.py p<N> --lang cxx
```

The script (`scripts/problem_upload/upload_submission.py`):
1. Opens `https://quera.org/problemset/<N>/` in a headed Chrome/Edge window.
2. If not logged in, prints `LOGIN REQUIRED` and waits for the user to log in
   in the opened window (`--login-timeout`, default 300 s). It never asks for
   or stores credentials.
3. Selects the language label (C++ for `cxx`, ...), attaches the source file
   with `setFiles`, clicks «ارسال پاسخ».
4. Polls the «ارسال‌ها» tab until the judge returns a score or `--timeout`
   (default 180 s).

Options: `--lang`, `--timeout`, `--login-timeout`, `--browser chrome|msedge`.

Exit codes / output:
- `0` `RESULT: ACCEPTED (score 100)` — accepted.
- `1` `RESULT: REJECTED (...)` — not accepted.
- `2` `RESULT: PENDING/UNKNOWN` or `ERROR: ...`.

Requires `python -m pip install playwright` (uses the installed Chrome/Edge,
no browser download). If Playwright is missing, tell the user to install it;
do not ask for their password. After the run, go to `quera-confirm-acceptance`.
