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


EVENT_RESPONSES: dict[str, Mood] = {
    "button pressed": Mood.HAPPY,
}


class Robot:

    def __init__(self, link: Link) -> None:
        self._link = link
        Thread(target=self._listen, daemon=True).start()

    def send(self, command: str) -> None:
        self._link.send(command)

    def _listen(self) -> None:
        while True:
            self._handle_event(self._link.read_event())

    def _handle_event(self, event: str) -> None:
        print(f"\rrobot: {event}\n> ", end="", flush=True)
        if event in EVENT_RESPONSES:
            self.send(EVENT_RESPONSES[event])
