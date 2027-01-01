"""Step: extract sample input/output pairs from a problem README.md.

Sample headings look like:
    ### ورودی نمونه ۱
    ### خروجی نمونه ۱
    ### ورودی نمونه      (unnumbered -> test name "1")
Each heading is followed by a fenced code block.
"""
from __future__ import annotations

import re

PERSIAN_DIGITS = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
    "01234567890123456789",
)

_NUM = r"[0-9۰-۹٠-٩]+"
_HEADING_RE = re.compile(
    rf"^#{{2,4}}\s+(ورودی|خروجی)\s+نمونه(?:\s+({_NUM}))?\s*[‌‎‏]*$"
)
_FENCE_RE = re.compile(r"^`+")


def _read_fence(lines: list[str], start: int) -> tuple[str | None, int]:
    """Read a fenced code block starting at/after line start; return (content, next_index)."""
    j = start
    while j < len(lines) and lines[j].strip() == "":
        j += 1
    if j >= len(lines):
        return None, start
    opener = lines[j].lstrip()
    fence_match = _FENCE_RE.match(opener)
    if not fence_match:
        return None, start
    fence = fence_match.group(0)
    k = j + 1
    content_lines: list[str] = []
    while k < len(lines) and not lines[k].lstrip().startswith(fence):
        content_lines.append(lines[k])
        k += 1
    if not content_lines:
        content = ""
    else:
        content = "\n".join(content_lines) + "\n"
    return content, k + 1


def parse_examples(readme: str) -> list[tuple[str, str, str]]:
    """Return [(test_name, input_text, output_text), ...] in sample order."""
    text = readme.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")

    inputs: dict[str, str] = {}
    outputs: dict[str, str] = {}
    used_names: set[str] = set()
    pending_unnumbered: list[str] = []

    def next_free_name() -> str:
        candidate = 1
        while str(candidate) in used_names:
            candidate += 1
        return str(candidate)

    i = 0
    while i < len(lines):
        line = lines[i]
        match = _HEADING_RE.match(line.strip())
        kind = None
        raw_number = ""
        if match:
            kind = "in" if match.group(1) == "ورودی" else "out"
            raw_number = (match.group(2) or "").translate(PERSIAN_DIGITS)
        i += 1
        if kind is None:
            continue

        content, next_i = _read_fence(lines, i)
        if content is None:
            continue
        i = next_i

        if raw_number:
            name = str(int(raw_number))
            used_names.add(name)
        elif kind == "in":
            name = next_free_name()
            used_names.add(name)
            pending_unnumbered.append(name)
        elif pending_unnumbered:
            name = pending_unnumbered.pop(0)
        else:
            name = next_free_name()
            used_names.add(name)

        if kind == "in":
            inputs.setdefault(name, content)
        else:
            outputs.setdefault(name, content)

    names = sorted(inputs.keys(), key=int)
    missing = [name for name in names if name not in outputs]
    if missing:
        raise ValueError(
            "Sample input(s) without matching sample output in README: "
            + ", ".join(missing)
        )
    extra = sorted((name for name in outputs if name not in inputs), key=int)
    if extra:
        raise ValueError(
            "Sample output(s) without matching sample input in README: "
            + ", ".join(extra)
        )
    return [(name, inputs[name], outputs[name]) for name in names]
