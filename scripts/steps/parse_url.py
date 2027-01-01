"""Step: extract the problem number from a Quera URL or a bare number."""
from __future__ import annotations

import re

PROBLEM_URL = "https://quera.org/problemset/{number}/"

_URL_RE = re.compile(r"problemset/(\d+)")
_BARE_RE = re.compile(r"p?(\d+)", re.IGNORECASE)


def parse_problem_number(target: str) -> int:
    """Accept a Quera problem URL, 'p3537', or '3537' and return the number."""
    target = target.strip()
    match = _URL_RE.search(target)
    if match is None:
        match = _BARE_RE.fullmatch(target)
    if match is None:
        raise ValueError(
            f"Cannot extract a problem number from {target!r}; "
            "pass a Quera URL like https://quera.org/problemset/3537/ or a number"
        )
    number = int(match.group(1))
    if number <= 0:
        raise ValueError(f"Problem number must be positive, got {number}")
    return number


def problem_url(number: int) -> str:
    """Return the canonical Quera URL for a problem number."""
    return PROBLEM_URL.format(number=number)
