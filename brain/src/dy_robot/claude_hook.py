"""Claude Code hook: announces the event on D-Bus, where the notification inbox listens.

It is a signal and not a desktop notification, so nothing pops up on the screen.
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

APP_NAME = "Claude Code"
EMIT_COMMAND = ("busctl", "--user", "emit", "/dyrobot", "dyrobot.ClaudeCode", "Notify")


def build_command(event: dict[str, Any]) -> tuple[str, ...]:
    title = event["hook_event_name"]
    body = event.get("message") or Path(event.get("cwd", "")).name
    # Same first fields as a desktop notification: app, id, icon, title, body
    return (*EMIT_COMMAND, "--", "susss", APP_NAME, "0", "", title, body)


def main() -> None:
    subprocess.run(build_command(json.load(sys.stdin)), check=False, timeout=5)
