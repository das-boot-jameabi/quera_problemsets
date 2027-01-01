"""Step: open the problem folder in VS Code with the `code` command."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

# Typical install locations checked when `code` is not on PATH (Windows).
_WINDOWS_FALLBACKS = (
    Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Microsoft VS Code" / "bin" / "code.cmd",
    Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Microsoft VS Code" / "bin" / "code.cmd",
    Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Microsoft VS Code" / "bin" / "code.cmd",
)


def find_code() -> str | None:
    """Locate the VS Code CLI (`code` / `code.cmd`), or None."""
    for name in ("code", "code.cmd"):
        found = shutil.which(name)
        if found:
            return found
    if os.name == "nt":
        for candidate in _WINDOWS_FALLBACKS:
            if candidate.is_file():
                return str(candidate)
    return None


def open_in_vscode(path: Path, timeout: float = 15.0) -> bool:
    """Launch VS Code on path; return True only if the launcher exited cleanly."""
    code = find_code()
    if not code:
        print("  WARN: 'code' command not found; cannot open VS Code")
        return False
    try:
        if os.name == "nt":
            cmd = ["cmd", "/c", "code", "--new-window", str(path)]
        else:
            cmd = [code, "--new-window", str(path)]
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as exc:
        print(f"  WARN: could not launch VS Code: {exc}")
        return False
    try:
        _, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        # The launcher is still running (VS Code is starting up); that is fine.
        return True
    if proc.returncode != 0:
        detail = (stderr or "").strip()
        print(f"  WARN: VS Code launcher exited with code {proc.returncode}"
              + (f": {detail}" if detail else ""))
        return False
    return True
