"""Step: open the problem folder in VS Code with the `code` command."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


def open_in_vscode(path: Path) -> bool:
    """Launch VS Code on path; return True if the command was started."""
    code = shutil.which("code")
    if not code:
        print("  WARN: 'code' command not found; skipping VS Code")
        return False
    try:
        if os.name == "nt":
            cmd = ["cmd", "/c", "code", "--new-window", str(path)]
        else:
            cmd = [code, "--new-window", str(path)]
        subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL,
        )
    except OSError as exc:
        print(f"  WARN: could not open VS Code: {exc}")
        return False
    return True
