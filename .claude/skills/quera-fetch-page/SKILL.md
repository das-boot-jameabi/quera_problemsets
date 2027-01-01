---
name: quera-fetch-page
description: "Step 2 of Quera problem setup: download the Quera problem page HTML with curl (fetch_page.py), or reuse a saved HTML file with --html. Use when the statement must be fetched from quera.org."
---

# quera-fetch-page

Download the problem page HTML for a problem number.

- Module: `scripts/problem_setup/steps/fetch_page.py`
- Function: `fetch_html(url, dest_dir=None, timeout=30) -> Path`
- Uses `curl` directly (WebFetch is often blocked for quera.org) with a
  browser User-Agent; writes a temporary `.html` file that the caller deletes.
- Alternative: pass `--html <path>` to `create_problem.py` to skip the download
  and read a locally saved page instead.
- Failure (network error, curl missing) is an error: stop and report; never
  fabricate the statement.
