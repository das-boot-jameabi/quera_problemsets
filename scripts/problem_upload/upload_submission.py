#!/usr/bin/env python3
"""Upload a problem solution to Quera and wait for the judge result.

Usage:
    python scripts/problem_upload/upload_submission.py p3539
    python scripts/problem_upload/upload_submission.py 3539 --lang cxx --timeout 180

Flow:
    1. Open https://quera.org/problemset/<N>/ in a headed browser.
    2. If the browser is not logged in, ask the user to log in in the open
       window and wait. The script never asks for or stores credentials.
    3. Select the language, attach p<N>/<lang>/main.<ext>, click "ارسال پاسخ".
    4. Poll the "ارسال‌ها" tab until the judge returns a score or timeout.

Exit codes:
    0  accepted (score 100)
    1  rejected (other score / judge error)
    2  error or timeout (not accepted)

Requirements:
    pip install playwright
    Uses the installed Google Chrome or Microsoft Edge (no browser download).
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import time
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parents[1]
SETUP_STEPS = ROOT / "scripts" / "problem_setup" / "steps"
if str(SETUP_STEPS) not in sys.path:
    sys.path.insert(0, str(SETUP_STEPS))

from copy_template import TEMPLATE_FILES  # noqa: E402

PROBLEM_URL = "https://quera.org/problemset/{number}/"
SUBMISSIONS_URL = "https://quera.org/problemset/{number}/?tab=submissions"
LOGIN_URL = "https://quera.org/accounts/login?next=%2Fproblemset%2F{number}%2F"

# canonical language folder -> option label in the Quera submit form
LANG_LABELS = {
    "cxx": "C++",
    "c": "C",
    "py": "Python 3.12",
    "java": "Java 17",
    "ts": "Typescript",
    "go": "Go",
    "rs": "Rust",
    "js": "Javascript",
}

PERSIAN_DIGITS = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
    "01234567890123456789",
)

PENDING_MARKERS = ("داوری نشده", "در حال داوری", "در انتظار داوری", "در صف")
ACCEPTED_MARKERS = ("پذیرفته",)


def to_ascii_digits(text: str) -> str:
    """Convert Persian/Arabic digits to ASCII digits."""
    return text.translate(PERSIAN_DIGITS)


def classify_status(status_text: str) -> tuple[str, int | None]:
    """Classify one submission status cell.

    Returns (state, score) where state is "accepted", "rejected",
    "pending" or "unknown".
    """
    text = to_ascii_digits(status_text or "").strip()
    if not text:
        return "unknown", None
    if any(marker in text for marker in PENDING_MARKERS):
        return "pending", None
    if any(marker in text for marker in ACCEPTED_MARKERS):
        return "accepted", 100
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*", text)
    if match:
        score = int(float(match.group(1)))
        if score >= 100:
            return "accepted", score
        return "rejected", score
    # A judge verdict text (e.g. "خطای کامپایل", "پاسخ اشتباه")
    return "rejected", None


def extract_submission_status(page_text: str) -> tuple[str, int | None]:
    """Read the newest row of the submissions table from the page text."""
    lines = page_text.splitlines()
    header_index = None
    for index, line in enumerate(lines):
        cells = [cell.strip() for cell in line.split("\t")]
        if "زمان ارسال" in cells:
            header_index = index
            break
    if header_index is None:
        return "unknown", None
    for line in lines[header_index + 1:]:
        cells = [cell.strip() for cell in line.split("\t") if cell.strip()]
        if not cells:
            continue
        if cells[0] in ("سؤال", "جامعه توسعه‌دهندگان ایران"):
            break
        if len(cells) >= 3:
            return classify_status(cells[2])
        break
    return "unknown", None


def resolve_language(problem_dir: Path, requested: str | None) -> str:
    """Pick the language folder to upload (default: first existing, cxx preferred)."""
    if requested:
        lang = requested.strip().lower()
        if lang not in TEMPLATE_FILES:
            raise ValueError(
                f"unknown language {requested!r}; use one of: {', '.join(TEMPLATE_FILES)}"
            )
        if not (problem_dir / lang / TEMPLATE_FILES[lang]).is_file():
            raise ValueError(
                f"source file not found: {problem_dir / lang / TEMPLATE_FILES[lang]}"
            )
        return lang
    present = [
        lang for lang in TEMPLATE_FILES
        if (problem_dir / lang / TEMPLATE_FILES[lang]).is_file()
    ]
    if not present:
        raise ValueError(f"no source file found under {problem_dir}")
    return "cxx" if "cxx" in present else present[0]


def resolve_source(problem_dir: Path, lang: str) -> Path:
    """Return the main source file path for a problem and language."""
    return problem_dir / lang / TEMPLATE_FILES[lang]


def profile_dir() -> Path:
    """Persistent browser profile directory (kept outside the repository)."""
    env = os.environ.get("QUERA_BROWSER_PROFILE")
    if env:
        return Path(env)
    base = os.environ.get("LOCALAPPDATA") or str(Path.home())
    return Path(base) / "quera-playwright-profile"


def _launch_context(playwright, channel: str | None):
    """Launch a headed persistent Chromium context using an installed browser."""
    channels = [channel] if channel else ["chrome", "msedge", None]
    last_error: Exception | None = None
    for name in channels:
        try:
            kwargs = {"headless": False, "viewport": {"width": 1280, "height": 900}}
            if name:
                kwargs["channel"] = name
            return playwright.chromium.launch_persistent_context(
                str(profile_dir()), **kwargs,
            )
        except Exception as exc:  # noqa: BLE001 - try the next installed browser
            last_error = exc
    raise RuntimeError(f"could not launch a browser: {last_error}")


def _is_logged_out(page) -> bool:
    try:
        if "/accounts/login" in page.url:
            return True
        return page.locator('a[href*="/accounts/login"]').count() > 0
    except Exception:  # noqa: BLE001
        return True


def _wait_for_login(page, number: int, timeout: int) -> bool:
    """Wait until the user logs in in the opened browser window."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if not _is_logged_out(page):
            return True
        if "/accounts/login" in page.url:
            page.wait_for_timeout(2000)
            if "/accounts/login" not in page.url and not _is_logged_out(page):
                return True
        else:
            page.wait_for_timeout(2000)
    return not _is_logged_out(page)


def upload(problem_dir: Path, number: int, lang: str,
           timeout: int = 180, login_timeout: int = 300,
           channel: str | None = None) -> tuple[str, int | None]:
    """Upload the source file and poll the judge; return (state, score)."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError(
            "Playwright is not installed; run: python -m pip install playwright"
        ) from exc

    source = resolve_source(problem_dir, lang)
    label = LANG_LABELS.get(lang)
    if label is None:
        raise ValueError(f"no Quera language label known for {lang!r}")

    with sync_playwright() as playwright:
        context = _launch_context(playwright, channel)
        page = context.pages[0] if context.pages else context.new_page()
        page.goto(PROBLEM_URL.format(number=number), wait_until="domcontentloaded")

        if _is_logged_out(page):
            print("LOGIN REQUIRED: log in to Quera in the opened browser window.")
            print("The script will continue automatically once you are logged in.")
            page.goto(LOGIN_URL.format(number=number), wait_until="domcontentloaded")
            if not _wait_for_login(page, number, login_timeout):
                context.close()
                return "unknown", None
            page.goto(PROBLEM_URL.format(number=number), wait_until="domcontentloaded")

        page.select_option("select[name=file_type]", label=label)
        page.set_input_files('input[type="file"]', str(source))
        page.get_by_role("button", name="ارسال پاسخ").click()
        page.wait_for_timeout(2000)

        deadline = time.time() + timeout
        while time.time() < deadline:
            page.goto(SUBMISSIONS_URL.format(number=number), wait_until="domcontentloaded")
            page.wait_for_timeout(1500)
            state, score = extract_submission_status(page.inner_text("body"))
            if state in ("accepted", "rejected"):
                context.close()
                return state, score
            page.wait_for_timeout(4000)
        context.close()
        return "pending", None


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Upload a problem solution to Quera and wait for the judge",
    )
    parser.add_argument("target", help="problem folder (p3539) or number (3539)")
    parser.add_argument("--lang", "-l", default=None,
                        help="language folder to upload (default: existing, cxx preferred)")
    parser.add_argument("--timeout", type=int, default=180,
                        help="seconds to wait for the judge (default: 180)")
    parser.add_argument("--login-timeout", type=int, default=300,
                        help="seconds to wait for the user to log in (default: 300)")
    parser.add_argument("--browser", default=None,
                        help="browser channel: chrome or msedge (default: auto)")
    args = parser.parse_args(argv)

    try:
        text = args.target.strip().replace("\\", "/").rstrip("/")
        name = text.rsplit("/", 1)[-1]
        if not name.lower().startswith("p"):
            name = "p" + name
        if not re.fullmatch(r"p\d+", name.lower()):
            raise ValueError(f"not a problem name: {args.target!r}")
        problem_dir = ROOT / name.lower()
        if not problem_dir.is_dir():
            raise ValueError(f"problem folder not found: {problem_dir}")
        number = int(name[1:])
        lang = resolve_language(problem_dir, args.lang)

        print(f"Uploading {resolve_source(problem_dir, lang)} to problem {number} ...")
        state, score = upload(
            problem_dir, number, lang,
            timeout=args.timeout, login_timeout=args.login_timeout,
            channel=args.browser,
        )
        if state == "accepted":
            print(f"RESULT: ACCEPTED (score {score})")
            return 0
        if state == "rejected":
            detail = f"score {score}" if score is not None else "verdict without score"
            print(f"RESULT: REJECTED ({detail})")
            return 1
        if state == "pending":
            print("RESULT: PENDING (judge did not finish before the timeout)")
            return 2
        print("RESULT: UNKNOWN (login or judge status could not be determined)")
        return 2
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
