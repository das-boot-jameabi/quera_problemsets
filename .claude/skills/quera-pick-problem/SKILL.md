---
name: quera-pick-problem
description: "Pick the next unsolved Quera problem when the user did not give a link or number: ask the user to log in, open https://quera.org/problemset, filter to unsolved/unattempted, sort by most solved, and take the first problem. Also used repeatedly when the user asks for several problems."
---

# quera-pick-problem

Use when the user did not give a link or problem number, or asks for
"چند سوال" / several problems. It picks ONE problem per run; for several
problems run it again after each problem is finished (see
`quera-workflow` → "چند مسئله").

1. Open `https://quera.org/accounts/login` in the browser and ask the user to
   log in themselves. Never ask for or store a username or password. Wait for
   the user to confirm they are logged in. (A browser profile that is still
   logged in from a previous run needs no new login.)
2. Open `https://quera.org/problemset`.
3. Set the sort to «بیشترین حل» (most solved) and the status filter to
   «حل ناتمام» or «بدون تلاش» (unsolved / unattempted).
4. Pick the first problem in the list (the unsolved problem solved by the most
   programmers) and take its problem number from its URL.
5. Skip a row whose `p<N>/` folder already exists in the repository or that
   was already solved/attempted in this run; take the next row instead.
6. Report the chosen number to the user, then continue with the normal
   workflow using that number (`quera-create-problem`, then solve, test,
   upload, commit).

On every further pick, reload `https://quera.org/problemset` and re-apply the
sort and filters (the list changes after each accepted submission).

If the login or filters cannot be applied, stop and report; do not guess a
problem.
