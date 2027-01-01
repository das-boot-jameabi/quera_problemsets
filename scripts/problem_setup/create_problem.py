#!/usr/bin/env python3
"""Create the folder structure for a Quera problem.

Usage:
    python scripts/problem_setup/create_problem.py "https://quera.org/problemset/3537/"
    python scripts/problem_setup/create_problem.py 3537 --lang py
    python scripts/problem_setup/create_problem.py 3537 --html page.html

Steps (each one is a separate module in scripts/problem_setup/steps/):
    1. parse_url      - problem number from URL/number
    2. fetch_page     - download the problem page HTML (skipped with --html)
    3. extract_readme - convert HTML to README.md content
    4. create_dirs    - create p<N>/ and p<N>/tests/
    5. write_readme   - write p<N>/README.md (never overwrites)
    6. copy_template  - copy the empty code template (never overwrites)
    7. parse_examples - extract sample tests from README.md
    8. write_tests    - write p<N>/tests/<name>.in/.out (never overwrites)
    9. open_vscode    - open the problem folder in VS Code (always runs; failure is an error)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from steps import (  # noqa: E402
    copy_template,
    create_dirs,
    extract_readme,
    fetch_page,
    open_vscode,
    parse_examples,
    parse_url,
    write_readme,
    write_tests,
)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Create the folder structure for a Quera problem",
    )
    parser.add_argument(
        "target",
        help="Quera problem URL or number (e.g. https://quera.org/problemset/3537/ or 3537)",
    )
    parser.add_argument(
        "--lang", "-l", action="append", default=None,
        help="Implementation language (default: cxx); repeatable or comma-separated",
    )
    parser.add_argument(
        "--html", metavar="PATH",
        help="Read the problem page HTML from a local file instead of downloading it",
    )
    args = parser.parse_args(argv)

    try:
        # 1. parse_url
        number = parse_url.parse_problem_number(args.target)
        url = parse_url.problem_url(number)
        problem_dir = ROOT / f"p{number}"
        langs = copy_template.parse_languages(args.lang)
        print(f"Problem {number}: {problem_dir}")
        print(f"  source: {url}")

        # 2-3. fetch_page + extract_readme (skipped when README.md already exists)
        readme_path = problem_dir / "README.md"
        tmp_html: Path | None = None
        try:
            if readme_path.is_file():
                readme_text = readme_path.read_text(encoding="utf-8")
                print("  README.md: already exists, keeping it")
            else:
                if args.html:
                    html = Path(args.html).read_text(encoding="utf-8")
                    print(f"  html: {args.html}")
                else:
                    tmp_html = fetch_page.fetch_html(url)
                    html = tmp_html.read_text(encoding="utf-8")
                    print(f"  fetched: {url}")
                readme_text = extract_readme.html_to_readme(html, number, url)
                print("  extracted: statement -> markdown")
        finally:
            if tmp_html is not None:
                tmp_html.unlink(missing_ok=True)

        # 4. create_dirs
        for directory in create_dirs.ensure_problem_dirs(problem_dir):
            print(f"  created: {directory.relative_to(ROOT)}")

        # 5. write_readme
        _, wrote_readme = write_readme.write_readme(problem_dir, readme_text)
        if wrote_readme:
            print(f"  README.md: written -> {readme_path.relative_to(ROOT)}")

        # 6. copy_template
        templates_dir = ROOT / "code_templates"
        for lang in langs:
            dest, copied = copy_template.ensure_template(problem_dir, lang, templates_dir)
            status = "copied" if copied else "exists, keeping it"
            print(f"  template: {dest.relative_to(ROOT)} ({status})")

        # 7-8. parse_examples + write_tests
        examples = parse_examples.parse_examples(readme_text)
        written, skipped = write_tests.write_tests(problem_dir, examples)
        if examples:
            message = f"  tests: {len(written)} file(s) written"
            if skipped:
                message += f", {len(skipped)} existing file(s) kept"
            print(message)
        else:
            print("  WARN: no sample tests found in README.md")

        # 9. open_vscode (mandatory: there is deliberately no flag to skip it)
        if open_vscode.open_in_vscode(problem_dir):
            print("  VS Code: opened")
        else:
            print(
                "ERROR: problem files were created, but VS Code could not be opened. "
                "Fix the VS Code CLI (`code`) and open the folder manually.",
                file=sys.stderr,
            )
            return 1

        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
