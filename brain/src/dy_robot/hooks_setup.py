"""Adds or removes the robot's hooks in the Claude Code settings, leaving the others untouched."""

import argparse
import json
import os
import shlex
import shutil
import sys
from pathlib import Path
from typing import Any

from dy_robot.reactions import CLAUDE_REACTIONS

SETTINGS_PATH = Path.home() / ".claude" / "settings.json"
HOOK_NAME = "robot-claude-hook"

Settings = dict[str, Any]


def build_hook() -> dict[str, Any]:
    script = Path(sys.executable).parent / HOOK_NAME
    return {"type": "command", "command": shlex.quote(str(script)), "timeout": 10, "async": True}


def is_robot_hook(hook: dict[str, Any]) -> bool:
    return HOOK_NAME in hook.get("command", "")


def remove_hooks(settings: Settings) -> Settings:
    events = {}
    for event, groups in settings.get("hooks", {}).items():
        kept = [group for group in map(without_robot_hooks, groups) if group is not None]
        if kept or not groups:
            events[event] = kept
    cleaned = {**settings, "hooks": events}
    if not events and settings.get("hooks"):
        del cleaned["hooks"]
    return cleaned if "hooks" in settings else settings


def without_robot_hooks(group: dict[str, Any]) -> dict[str, Any] | None:
    """The group without the robot's hooks, or None if it had nothing else."""
    hooks = group.get("hooks", [])
    others = [hook for hook in hooks if not is_robot_hook(hook)]
    if len(others) == len(hooks):
        return group
    return {**group, "hooks": others} if others else None


def add_hooks(settings: Settings) -> Settings:
    """Add a hook for every event that has a reaction. Running it again adds no duplicates."""
    settings = remove_hooks(settings)
    events = dict(settings.get("hooks", {}))
    for event in CLAUDE_REACTIONS:
        events[event] = [*events.get(event, []), {"matcher": "", "hooks": [build_hook()]}]
    return {**settings, "hooks": events}


def save(path: Path, settings: Settings) -> None:
    """Back up the current settings and replace them in one step."""
    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.robot-tmp")
    if path.exists():
        shutil.copy2(path, path.with_name(f"{path.name}.robot-backup"))
        shutil.copy2(path, temporary)  # keeps the file permissions
    temporary.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n")
    os.replace(temporary, path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("add", "remove"))
    action = parser.parse_args().action

    settings = json.loads(SETTINGS_PATH.read_text()) if SETTINGS_PATH.exists() else {}
    updated = add_hooks(settings) if action == "add" else remove_hooks(settings)
    if updated == settings:
        print("Nothing to change")
        return
    save(SETTINGS_PATH, updated)
    print(f"Updated {SETTINGS_PATH}")
