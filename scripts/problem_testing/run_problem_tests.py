#!/usr/bin/env python3
"""Test runner for Quera problems — independent of the implementation language.

Usage:
    python scripts/problem_testing/run_problem_tests.py p589
    python scripts/problem_testing/run_problem_tests.py 589 --lang cxx --verbose

Expected layout:
    p<number>/
      tests/
        1.in
        1.out
        2.in
        2.out
      cxx/main.cpp      (or py/main.py, c/main.c, js/main.js, ts/main.ts,
                         go/main.go, rs/main.rs)

Every language present in the problem folder is compiled/run once and all
tests are compared. Everything is built in a temporary directory, so the
problem folder is left untouched.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

EXE_NAME = "main.exe" if os.name == "nt" else "main"


def _node_supports_ts() -> bool:
    """Does Node support running .ts files directly (type stripping)?"""
    node = shutil.which("node")
    if not node:
        return False
    try:
        proc = subprocess.run([node, "--version"], capture_output=True, text=True, timeout=10)
    except Exception:
        return False
    m = re.match(r"v(\d+)\.(\d+)", proc.stdout.strip())
    if not m:
        return False
    major, minor = int(m.group(1)), int(m.group(2))
    return (major == 22 and minor >= 18) or (major == 23 and minor >= 6) or major >= 24


def _ts_compile(src, out):
    # Only used when neither tsx, deno, nor a recent Node is available
    return ["tsc", "--target", "es2020", "--module", "commonjs",
            "--outDir", str(out), str(src)]


def _ts_run(out, src):
    tsx = shutil.which("tsx")
    if tsx:
        return [tsx, str(src)]
    if _node_supports_ts():
        return [shutil.which("node") or "node", str(src)]
    deno = shutil.which("deno")
    if deno:
        return [deno, "run", "--quiet", str(src)]
    if shutil.which("tsc"):
        return [shutil.which("node") or "node", str(out / "main.js")]
    raise RuntimeError(
        "No TypeScript runner found "
        "(install tsx, deno, tsc, or Node 22.18+)"
    )


# language folder -> spec
SPECS: dict[str, dict] = {
    "cxx": {
        "file": "main.cpp",
        "compile": lambda src, out: [
            os.environ.get("CXX", "g++"), "-std=gnu++17", "-O2", "-pipe",
            str(src), "-o", str(out / EXE_NAME),
        ],
        "run": lambda out, src: [str(out / EXE_NAME)],
    },
    "c": {
        "file": "main.c",
        "compile": lambda src, out: [
            os.environ.get("CC", "gcc"), "-std=gnu11", "-O2", "-pipe",
            str(src), "-o", str(out / EXE_NAME),
        ],
        "run": lambda out, src: [str(out / EXE_NAME)],
    },
    "py": {
        "file": "main.py",
        "compile": None,
        "run": lambda out, src: [sys.executable, str(src)],
    },
    "js": {
        "file": "main.js",
        "compile": None,
        "run": lambda out, src: [shutil.which("node") or "node", str(src)],
    },
    "ts": {
        "file": "main.ts",
        "compile": lambda src, out: (
            None if (shutil.which("tsx") or _node_supports_ts() or shutil.which("deno"))
            else _ts_compile(src, out)
        ),
        "run": _ts_run,
    },
    "go": {
        "file": "main.go",
        "compile": lambda src, out: ["go", "build", "-o", str(out / EXE_NAME), str(src)],
        "run": lambda out, src: [str(out / EXE_NAME)],
    },
    "rs": {
        "file": "main.rs",
        "compile": lambda src, out: [
            os.environ.get("RUSTC", "rustc"), "--edition", "2021", "-O",
            str(src), "-o", str(out / EXE_NAME),
        ],
        "run": lambda out, src: [str(out / EXE_NAME)],
    },
}

ALIASES = {
    "cpp": "cxx", "c++": "cxx", "cxx": "cxx",
    "python": "py", "py": "py",
    "c": "c",
    "js": "js", "node": "js", "javascript": "js",
    "ts": "ts", "typescript": "ts",
    "go": "go", "golang": "go",
    "rs": "rs", "rust": "rs",
}


def natural_key(name: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", name)]


def resolve_problem(target: str) -> Path:
    p = Path(target)
    if p.is_dir():
        return p.resolve()
    for candidate in (ROOT / f"p{target}", ROOT / target):
        if candidate.is_dir():
            return candidate.resolve()
    raise FileNotFoundError(f"Problem folder not found: {target}")


def normalize(text: str, strict: bool) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if strict:
        return text
    lines = [ln.rstrip() for ln in text.split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def truncate(text: str, limit: int = 300) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if len(text) <= limit:
        return text
    return text[:limit] + f"... ({len(text)} chars total)"


def run_tests_for_language(
    lang: str,
    src: Path,
    tests: list[tuple[str, bytes, str]],
    timeout: float,
    strict: bool,
    verbose: bool,
) -> tuple[int, int]:
    spec = SPECS[lang]
    rel = src.relative_to(ROOT) if src.is_relative_to(ROOT) else src
    print(f"\n== {lang}: {rel} ==")

    with tempfile.TemporaryDirectory(prefix=f"quera_{lang}_") as tmp:
        outdir = Path(tmp)
        if spec["compile"] is not None:
            cmd = spec["compile"](src, outdir)
        else:
            cmd = None
        if cmd is not None:
            try:
                proc = subprocess.run(
                    cmd, cwd=str(src.parent), capture_output=True, timeout=120,
                )
            except FileNotFoundError as exc:
                print(f"  ERROR  compiler not found: {exc}")
                return 0, len(tests)
            except subprocess.TimeoutExpired:
                print("  ERROR  compilation timed out")
                return 0, len(tests)
            if proc.returncode != 0:
                msg = (proc.stderr or proc.stdout).decode("utf-8", "replace")
                print(f"  ERROR  compilation failed (exit code {proc.returncode}):\n{msg}")
                return 0, len(tests)

        try:
            run_cmd = spec["run"](outdir, src)
        except RuntimeError as exc:
            print(f"  ERROR  {exc}")
            return 0, len(tests)
        passed = 0
        for name, input_bytes, expected_raw in tests:
            try:
                proc = subprocess.run(
                    run_cmd, cwd=str(src.parent),
                    input=input_bytes, capture_output=True, timeout=timeout,
                )
            except subprocess.TimeoutExpired:
                print(f"  FAIL   {name}  (timeout after {timeout}s)")
                continue
            except FileNotFoundError as exc:
                print(f"  ERROR  could not run program: {exc}")
                return passed, len(tests)

            if proc.returncode != 0:
                err = proc.stderr.decode("utf-8", "replace")
                print(f"  FAIL   {name}  (exit code {proc.returncode})")
                if err.strip():
                    print(f"         stderr: {truncate(err)}")
                continue

            got_raw = proc.stdout.decode("utf-8", "replace")
            if normalize(got_raw, strict) == normalize(expected_raw, strict):
                passed += 1
                print(f"  PASS   {name}")
                if verbose:
                    print(f"         output: {truncate(got_raw, 120)!r}")
            else:
                print(f"  FAIL   {name}")
                print(f"         input:    {truncate(input_bytes.decode('utf-8', 'replace'), 120)!r}")
                print(f"         expected: {truncate(expected_raw)!r}")
                print(f"         got:      {truncate(got_raw)!r}")
                if proc.stderr.strip():
                    print(f"         stderr:   {truncate(proc.stderr.decode('utf-8', 'replace'))}")

    return passed, len(tests)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Test runner for Quera problems")
    parser.add_argument("problem", help="problem folder or number (e.g. p589 or 589)")
    parser.add_argument("--lang", "-l", action="append", default=None,
                        help="only test these languages (cxx, py, c, js, ts, go, rs)")
    parser.add_argument("--timeout", "-t", type=float, default=5.0,
                        help="time limit per test in seconds (default: 5)")
    parser.add_argument("--strict", action="store_true",
                        help="exact output comparison (do not ignore trailing whitespace)")
    parser.add_argument("--verbose", "-v", action="store_true")
    args = parser.parse_args(argv)

    try:
        problem_dir = resolve_problem(args.problem)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    tests_dir = problem_dir / "tests"
    if not tests_dir.is_dir():
        print(f"ERROR: tests folder not found: {tests_dir}", file=sys.stderr)
        return 2

    in_files = sorted(tests_dir.glob("*.in"), key=lambda p: natural_key(p.stem))
    if not in_files:
        print(f"ERROR: no .in files found in {tests_dir}", file=sys.stderr)
        return 2

    tests: list[tuple[str, bytes, str]] = []
    for inp in in_files:
        out = inp.with_suffix(".out")
        if not out.is_file():
            print(f"ERROR: expected output file not found: {out}", file=sys.stderr)
            return 2
        tests.append((
            inp.stem,
            inp.read_bytes(),
            out.read_text(encoding="utf-8", errors="replace"),
        ))

    wanted = None
    if args.lang:
        wanted = {ALIASES.get(x.lower(), x.lower()) for x in args.lang}

    implementations: list[tuple[str, Path]] = []
    for entry in sorted(problem_dir.iterdir()):
        if not entry.is_dir():
            continue
        lang = entry.name.lower()
        if lang not in SPECS:
            continue
        if wanted is not None and lang not in wanted:
            continue
        src = entry / SPECS[lang]["file"]
        if src.is_file():
            implementations.append((lang, src))

    if not implementations:
        print(f"ERROR: no implementation found in {problem_dir}", file=sys.stderr)
        return 2

    total_passed = 0
    total = 0
    for lang, src in implementations:
        passed, count = run_tests_for_language(
            lang, src, tests, args.timeout, args.strict, args.verbose,
        )
        total_passed += passed
        total += count

    print(f"\nResult: {total_passed}/{total} tests passed")
    return 0 if total_passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
