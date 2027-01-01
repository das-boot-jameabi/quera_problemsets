"""Step: copy the empty code template into p<number>/<lang>/ (never overwrites).

If a language has no template in code_templates/ yet, a minimal skeleton is
created there first, so future problems reuse it.
"""
from __future__ import annotations

import shutil
from pathlib import Path

# canonical language folder -> main source file name
TEMPLATE_FILES = {
    "cxx": "main.cpp",
    "c": "main.c",
    "py": "main.py",
    "ts": "main.ts",
    "go": "main.go",
    "rs": "main.rs",
    "java": "Main.java",
    "js": "main.js",
}

LANG_ALIASES = {
    "cpp": "cxx", "c++": "cxx", "cxx": "cxx",
    "c": "c",
    "py": "py", "python": "py",
    "ts": "ts", "typescript": "ts",
    "go": "go", "golang": "go",
    "rs": "rs", "rust": "rs",
    "java": "java",
    "js": "js", "javascript": "js", "node": "js",
}

DEFAULT_TEMPLATE = "// TODO: implement the solution\n"


def normalize_lang(name: str) -> str:
    key = name.strip().lower()
    if key not in LANG_ALIASES:
        supported = ", ".join(sorted(set(LANG_ALIASES.values())))
        raise ValueError(
            f"Unknown language {name!r}; supported: {supported} "
            "(add new ones to scripts/problem_setup/steps/copy_template.py and scripts/problem_testing/run_problem_tests.py)"
        )
    return LANG_ALIASES[key]


def parse_languages(raw: list[str] | None) -> list[str]:
    """Normalize repeated/comma-separated --lang values; default is cxx."""
    if not raw:
        return ["cxx"]
    result: list[str] = []
    for item in raw:
        for part in item.split(","):
            if part.strip():
                lang = normalize_lang(part)
                if lang not in result:
                    result.append(lang)
    return result or ["cxx"]


def ensure_template(
    problem_dir: Path,
    lang: str,
    templates_dir: Path,
) -> tuple[Path, bool]:
    """Copy code_templates/<lang>/<file> into the problem folder if missing.

    Returns (destination_path, copied).
    """
    lang = normalize_lang(lang)
    filename = TEMPLATE_FILES[lang]
    template = templates_dir / lang / filename
    dest = problem_dir / lang / filename

    if dest.exists():
        return dest, False

    if not template.exists():
        template.parent.mkdir(parents=True, exist_ok=True)
        template.write_bytes(DEFAULT_TEMPLATE.encode("utf-8"))

    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(template, dest)
    return dest, True
