from queue import SimpleQueue

import pytest

from dy_robot.environment import Environment, notifications
from dy_robot.environment.notifications import NotificationInbox
from dy_robot.keyboard import handle_event
from dy_robot.links import Link
from dy_robot.robot import APP_NAME, BUTTON_PRESSED, Mood, Robot


class FakeLink(Link):

    def __init__(self) -> None:
        self.sent: SimpleQueue[str] = SimpleQueue()
        self.events: SimpleQueue[str] = SimpleQueue()

    def send(self, command: str) -> None:
        self.sent.put(command)

    def read_event(self) -> str:
        return self.events.get()


def test_reports_events_through_any_link() -> None:
    link = FakeLink()
    received: SimpleQueue[str] = SimpleQueue()
    Robot(link).listen(received.put)

    link.events.put(BUTTON_PRESSED)

    assert received.get(timeout=1) == BUTTON_PRESSED
    assert link.sent.empty()


def test_keyboard_responds_to_the_button() -> None:
    link = FakeLink()

    handle_event(Robot(link), "something else")
    handle_event(Robot(link), BUTTON_PRESSED)

    assert link.sent.get(timeout=1) == Mood.HAPPY
    assert link.sent.empty()


def test_environment_treats_events_as_notifications(monkeypatch: pytest.MonkeyPatch) -> None:
    inbox = NotificationInbox()
    monkeypatch.setattr(notifications, "start_listening", lambda: inbox)
    link = FakeLink()
    environment = Environment(Robot(link))

    link.events.put(BUTTON_PRESSED)
    environment.wait_for_news(timeout=1)

    [event] = inbox.snapshot()
    assert (event.app, event.title) == (APP_NAME, BUTTON_PRESSED)
    assert link.sent.empty()
