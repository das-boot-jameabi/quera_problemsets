---
name: quera-pick-problem
description: "Pick the next unsolved Quera problem when the user did not give a link or number: runs pick_problem.py, which opens the filtered problemset (partial and no-try, most solutions), skips problems that already have work in the repo, and prints PICKED: p<N>. Also used repeatedly when the user asks for several problems."
---

# quera-pick-problem

Use when the user did not give a link or problem number, or asks for several
problems. Each run picks ONE problem. The script does the browsing; the agent
only runs it and reads the result.

```bash
python scripts/problem_pick/pick_problem.py
```

Output and exit codes:
- `PICKED: p<N>` (exit 0): use `p<N>` as the problem number and continue with
  `quera-create-problem` (then solve, test, upload, commit).
- `RESULT: NONE` (exit 1): every loaded row is already taken; report it and
  stop. Do not pick manually.
- `ERROR: ...` (exit 2): report the message. Common causes: login not completed
  in time (the user must log in in the opened window), or the page layout
  changed (the script refuses to guess a row).
- `LOGIN REQUIRED: ...` appears while the browser is open: tell the user to log
  in in that window. The script waits and continues by itself. Never ask for or
  store a username or password.

Rules:
- Never browse the problemset manually or click filters; the script opens the
  exact URL with the filters already in it.
- A problem is "taken" when its `p<N>/` folder is on master, or a branch
  `add/p<N>`, `solve/p<N>` or `tests/p<N>` exists locally or on origin, even
  when that branch is not merged yet.
- For several problems, run the script again after each finished problem. The
  list changes, so never reuse an earlier number.
- To preview free problems without picking: `python scripts/problem_pick/pick_problem.py --list 5`.
