import json
from pathlib import Path

from dy_robot.hooks_setup import add_hooks, is_robot_hook, remove_hooks, save
from dy_robot.reactions import CLAUDE_REACTIONS

OTHER = {"matcher": "", "hooks": [{"type": "command", "command": "other"}]}
SETTINGS = {
    "model": "opus",
    "hooks": {"Stop": [OTHER], "PermissionRequest": [{"hooks": [{"type": "http", "url": "x"}]}]},
}


def test_adds_a_hook_per_reaction_and_keeps_the_others() -> None:
    hooks = add_hooks(SETTINGS)["hooks"]

    assert hooks["Stop"][0] == OTHER
    assert hooks["PermissionRequest"] == SETTINGS["hooks"]["PermissionRequest"]
    assert all(is_robot_hook(hooks[event][-1]["hooks"][0]) for event in CLAUDE_REACTIONS)


def test_adding_twice_does_not_duplicate() -> None:
    once = add_hooks(SETTINGS)

    assert add_hooks(once) == once


def test_remove_undoes_add() -> None:
    assert remove_hooks(add_hooks(SETTINGS)) == SETTINGS
    assert remove_hooks(add_hooks({})) == {}
    assert remove_hooks({}) == {}


def test_remove_keeps_other_hooks_in_the_same_group() -> None:
    robot_hook = add_hooks({})["hooks"]["Stop"][0]["hooks"][0]
    group = {"matcher": "", "hooks": [*OTHER["hooks"], robot_hook]}

    assert remove_hooks({"hooks": {"Stop": [group]}}) == {"hooks": {"Stop": [OTHER]}}


def test_save_backs_up_the_previous_settings(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    path.write_text('{"a": 1}')

    save(path, {"a": 2})

    assert json.loads(path.read_text()) == {"a": 2}
    assert (tmp_path / "settings.json.robot-backup").read_text() == '{"a": 1}'
