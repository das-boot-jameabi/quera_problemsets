#!/usr/bin/env python3
"""Claude Code PreToolUse hook: stop the agent from running git or gh directly.

Claude Code sends the pending tool call as JSON on stdin. For Bash calls we
look for a ``git`` or ``gh`` command word and refuse it, with a reason that
tells the agent which script to use instead. The scripts call git themselves
through subprocess, which this hook never sees, so the workflow still works.

Wired up in .claude/settings.json. Also runnable by hand for testing:
    echo '{"tool_name":"Bash","tool_input":{"command":"git status"}}' | python agent_bash_guard.py
"""
from __future__ import annotations

import json
import re
import sys

# A git/gh word in command position: at the start, or after a shell separator,
# a pipe, an open parenthesis or a backtick. Avoids flagging "-m 'fix git'".
COMMAND_WORD_RE = re.compile(
    r"(?:^|[;&|(`\n]|&&|\|\|)\s*(?:sudo\s+|env\s+\S+=\S+\s+)?(git|gh)(?=\s|$)",
    re.IGNORECASE | re.MULTILINE,
)
# Wrapper forms: bash -c "git ...", cmd /c git ..., powershell -Command git ...
WRAPPER_RE = re.compile(
    r"(?:-c|/c|-command|/k)\s+[\"']?\s*(git|gh)(?=\s|$)",
    re.IGNORECASE,
)

REASON = (
    "Direct git/gh use is not allowed for agents. Use the repo scripts instead: "
    "start_change_branch.py (new branch), commit_changes.py (test + commit), "
    "finish_change_branch.py (push / sync), show_repo_status.py, show_commit_history.py, "
    "undo_last_commit.py (scripts live in scripts/repo_management/)."
)


def violates(command: str) -> bool:
    """True if ``command`` runs git or gh as a command word."""
    return bool(COMMAND_WORD_RE.search(command) or WRAPPER_RE.search(command))


def decide(payload: dict) -> dict | None:
    """Return a PreToolUse decision dict to deny a call, or None to allow it."""
    if payload.get("tool_name") != "Bash":
        return None
    command = str((payload.get("tool_input") or {}).get("command", ""))
    if not violates(command):
        return None
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": REASON,
        }
    }


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0  # not a tool call we understand: do not block
    decision = decide(payload)
    if decision:
        print(json.dumps(decision))
    return 0


if __name__ == "__main__":
    sys.exit(main())
