---
name: quera-pick-problem
description: "Pick the next unsolved Quera problem when the user did not give a link or number: ask the user to log in, open https://quera.org/problemset, filter to unsolved/unattempted, sort by most solved, and take the first problem."
---

# quera-pick-problem

Use only when the user did not give a link or problem number.

1. Open `https://quera.org/accounts/login` in the browser and ask the user to
   log in themselves. Never ask for or store a username or password. Wait for
   the user to confirm they are logged in.
2. Open `https://quera.org/problemset`.
3. Set the sort to «بیشترین حل» (most solved) and the status filter to
   «حل ناتمام» or «بدون تلاش» (unsolved / unattempted).
4. Pick the first problem in the list (the unsolved problem solved by the most
   programmers) and take its problem number from its URL.
5. Continue with the normal workflow using that number
   (`quera-create-problem`, then solve, test, upload, commit).

If the login or filters cannot be applied, stop and report; do not guess a
problem.
