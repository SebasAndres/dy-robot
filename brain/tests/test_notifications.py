import json

import pytest

from dy_robot.environment import notifications
from dy_robot.environment.notifications import (
    MAX_NOTIFICATIONS,
    Notification,
    NotificationInbox,
    listen,
    parse_notification,
)


def make_notification(title: str) -> Notification:
    return Notification(app="app", title=title, body="", received_at=0.0)


def test_parse_notification() -> None:
    line = json.dumps({
        "timestamp-realtime": 2_000_000,
        "payload": {"data": ["Slack", 0, "", "Hi", "two\nlines", [], {}, 5000]},
    })

    assert parse_notification(line) == Notification("Slack", "Hi", "two\nlines", 2.0)


def test_snapshot_does_not_change_after_new_notifications() -> None:
    inbox = NotificationInbox()
    before = inbox.snapshot()

    inbox.add(make_notification("new"))

    assert before == ()
    assert inbox.snapshot() == (make_notification("new"),)


def test_inbox_keeps_only_the_latest() -> None:
    inbox = NotificationInbox()

    for number in range(MAX_NOTIFICATIONS + 5):
        inbox.add(make_notification(str(number)))

    assert len(inbox.snapshot()) == MAX_NOTIFICATIONS
    assert inbox.snapshot()[0].title == "5"


def test_listen_skips_invalid_notifications(monkeypatch: pytest.MonkeyPatch) -> None:
    valid = json.dumps({
        "timestamp-realtime": 0,
        "payload": {"data": ["app", 0, "", "valid", "", [], {}, 5000]},
    })
    lines = ["not json", "{}", '{"payload": null}', '{"payload": {"data": []}}', valid]
    monkeypatch.setattr(notifications, "read_desktop_notifications", lambda: iter(lines))
    inbox = NotificationInbox()

    listen(inbox)

    assert inbox.snapshot() == (make_notification("valid"),)
