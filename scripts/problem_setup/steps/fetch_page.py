"""Step: download the problem page HTML with curl.

WebFetch is often blocked for quera.org, so curl is used directly.
The downloaded file is temporary and must be removed by the caller.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"


def fetch_html(url: str, dest_dir: Path | None = None, timeout: int = 30) -> Path:
    """Download url into a temporary .html file and return its path."""
    curl = shutil.which("curl")
    if not curl:
        raise RuntimeError("curl was not found on PATH")

    target_dir = Path(dest_dir) if dest_dir else Path(tempfile.gettempdir())
    target_dir.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix="quera_page_", suffix=".html", dir=str(target_dir))
    os.close(fd)
    dest = Path(name)

    cmd = [
        curl, "-sSL", "-f", "--max-time", str(timeout),
        "-A", USER_AGENT, url, "-o", str(dest),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or dest.stat().st_size == 0:
        dest.unlink(missing_ok=True)
        detail = (proc.stderr or proc.stdout or "").strip()
        message = f"Failed to download {url}"
        if detail:
            message += f": {detail}"
        raise RuntimeError(message)
    return dest
