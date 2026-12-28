from dy_robot.claude_hook import build_command


def test_uses_the_message_as_body() -> None:
    event = {"hook_event_name": "Notification", "message": "Needs permission", "cwd": "/a/project"}

    assert build_command(event)[-2:] == ("Notification", "Needs permission")


def test_uses_the_project_as_body_without_a_message() -> None:
    assert build_command({"hook_event_name": "Stop", "cwd": "/a/project"})[-2:] == ("Stop", "project")
