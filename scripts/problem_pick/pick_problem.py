#!/usr/bin/env python3
"""Pick the next Quera problem: first row of the problemset filtered to
unsolved (partial) and unattempted (no-try), sorted by most solutions,
skipping every problem that already has work in this repository.

Usage:
    python scripts/problem_pick/pick_problem.py             # print PICKED: p<N>
    python scripts/problem_pick/pick_problem.py --list 5    # show the first 5 free rows

Flow:
    1. Open https://quera.org/problemset with the filters in the URL.
    2. If the browser is not logged in, ask the user to log in in the open
       window and wait. The script never asks for or stores credentials.
    3. Read the problem links in table order.
    4. Skip numbers that are taken: folder p<N>/ on master, or a branch
       add/p<N>, solve/p<N>, tests/p<N> (local or on origin), even when not merged.
    5. Print the first free number.

Exit codes:
    0  picked (PICKED: p<N> printed)
    1  no free problem in the loaded rows
    2  error (login timeout, page could not be read, git error)
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parents[1]
REPO_MGMT_DIR = SCRIPTS_DIR.parent / "repo_management"
if str(REPO_MGMT_DIR) not in sys.path:
    sys.path.insert(0, str(REPO_MGMT_DIR))

from repo_lib import gitutil  # noqa: E402

PROBLEMSET_URL = "https://quera.org/problemset?solved=partial&solved=no-try&order=most-solutions"
LOGIN_URL = "https://quera.org/accounts/login"
BRANCH_RE = re.compile(r"^(?:origin/)?(?:add|solve|tests)/p(\d+)$")
FOLDER_RE = re.compile(r"^p(\d+)$")
HREF_RE = re.compile(r"/problemset/(\d+)/?(?:\?|$)")


def taken_numbers(folder_names: list[str], ref_names: list[str]) -> set[int]:
    """Problem numbers that already have a folder or a change branch (local or origin)."""
    taken: set[int] = set()
    for name in folder_names:
        match = FOLDER_RE.match(name.strip("/"))
        if match:
            taken.add(int(match.group(1)))
    for ref in ref_names:
        match = BRANCH_RE.match(ref.strip())
        if match:
            taken.add(int(match.group(1)))
    return taken


def first_free(numbers: list[int], taken: set[int]) -> int | None:
    """First number in table order that is not taken."""
    for number in numbers:
        if number not in taken:
            return number
    return None


def parse_hrefs(hrefs: list[str]) -> list[int]:
    """Problem numbers from table links, in order, without duplicates."""
    seen: set[int] = set()
    result: list[int] = []
    for href in hrefs:
        match = HREF_RE.search(href or "")
        if match:
            number = int(match.group(1))
            if number not in seen:
                seen.add(number)
                result.append(number)
    return result


def repo_taken(root: Path = ROOT) -> set[int]:
    """Taken problem numbers from the repository (master folders and all change branches)."""
    master_out, _ = gitutil.run_git(["ls-tree", "--name-only", "master"], root=root, check=False)
    refs_out, _ = gitutil.run_git(
        ["for-each-ref", "--format=%(refname:short)", "refs/heads", "refs/remotes"],
        root=root, check=False,
    )
    return taken_numbers(master_out.splitlines(), refs_out.splitlines())


def _read_hrefs(timeout: int, login_timeout: int, channel: str | None) -> list[str]:
    """Open the problemset in a browser and return the table links (hrefs)."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError(
            "Playwright is not installed; run: python -m pip install playwright"
        ) from exc

    # Reuse the upload script's browser setup (profile and channel handling)
    upload_dir = SCRIPTS_DIR.parent / "problem_upload"
    if str(upload_dir) not in sys.path:
        sys.path.insert(0, str(upload_dir))
    import upload_submission as upload  # noqa: E402

    with sync_playwright() as playwright:
        context = upload._launch_context(playwright, channel)
        page = context.pages[0] if context.pages else context.new_page()
        page.goto(PROBLEMSET_URL, wait_until="domcontentloaded")
        if upload._is_logged_out(page):
            print("LOGIN REQUIRED: log in to Quera in the opened browser window.")
            print("The script will continue automatically once you are logged in.")
            page.goto(LOGIN_URL, wait_until="domcontentloaded")
            deadline = time.time() + login_timeout
            while time.time() < deadline and upload._is_logged_out(page):
                page.wait_for_timeout(3000)
            if upload._is_logged_out(page):
                context.close()
                raise TimeoutError("login was not completed in time")
            page.goto(PROBLEMSET_URL, wait_until="domcontentloaded")

        page.wait_for_selector("table tbody tr a[href*='/problemset/']", timeout=timeout * 1000)
        # The first row's problem link must be in the second column (the title cell).
        # If the layout changed, stop with an error instead of picking a wrong row.
        first_href = page.locator("table tbody tr:nth-child(1) td:nth-child(2) a").first.get_attribute("href")
        if not first_href or not HREF_RE.search(first_href):
            context.close()
            raise RuntimeError(
                "first row does not link to a problem in column 2 (page layout changed?); "
                "not picking a problem"
            )
        hrefs = page.eval_on_selector_all(
            "table tbody tr a[href*='/problemset/']",
            "els => els.map(e => e.getAttribute('href'))",
        )
        context.close()
        return hrefs


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Pick the next unsolved Quera problem")
    parser.add_argument("--list", type=int, default=0, metavar="N",
                        help="print the first N free problems instead of picking one")
    parser.add_argument("--timeout", type=int, default=60,
                        help="seconds to wait for the problem table (default: 60)")
    parser.add_argument("--login-timeout", type=int, default=300,
                        help="seconds to wait for the user to log in (default: 300)")
    parser.add_argument("--browser", default=None,
                        help="browser channel: chrome or msedge (default: auto)")
    args = parser.parse_args(argv)

    try:
        taken = repo_taken()
        numbers = parse_hrefs(_read_hrefs(args.timeout, args.login_timeout, args.browser))
        if not numbers:
            raise RuntimeError("no problem rows found on the problemset page")
        if args.list:
            free = [n for n in numbers if n not in taken][: args.list]
            print("FREE: " + (", ".join(f"p{n}" for n in free) or "none"))
            return 0 if free else 1
        picked = first_free(numbers, taken)
        if picked is None:
            print("RESULT: NONE (every loaded row is already taken)")
            return 1
        print(f"PICKED: p{picked}")
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
