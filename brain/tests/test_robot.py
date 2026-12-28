from queue import SimpleQueue

from dy_robot.links import Link
from dy_robot.robot import Mood, Robot


class FakeLink(Link):

    def __init__(self) -> None:
        self.sent: SimpleQueue[str] = SimpleQueue()
        self.events: SimpleQueue[str] = SimpleQueue()

    def send(self, command: str) -> None:
        self.sent.put(command)

    def read_event(self) -> str:
        return self.events.get()


def test_responds_to_the_button_through_any_link() -> None:
    link = FakeLink()
    Robot(link)

    link.events.put("something else")
    link.events.put("button pressed")

    assert link.sent.get(timeout=1) == Mood.HAPPY
    assert link.sent.empty()
