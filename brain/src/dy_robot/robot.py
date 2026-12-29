from collections.abc import Callable
from enum import StrEnum
from threading import Thread

from dy_robot.links import Link


class Mood(StrEnum):
    NEUTRAL = "w"
    HAPPY = "h"
    ANNOYED = "n"
    ANGRY = "a"
    SURPRISED = "u"
    TIRED = "t"
    SUSPICIOUS = "x"
    ASLEEP = "s"


APP_NAME = "Robot"
BUTTON_PRESSED = "button pressed"


class Robot:

    def __init__(self, link: Link) -> None:
        self._link = link

    def send(self, command: str) -> None:
        self._link.send(command)

    def listen(self, on_event: Callable[[str], None]) -> None:
        """Call `on_event`, from another thread, with every event of the robot."""
        Thread(target=self._listen, args=(on_event,), daemon=True).start()

    def _listen(self, on_event: Callable[[str], None]) -> None:
        while True:
            on_event(self._link.read_event())
