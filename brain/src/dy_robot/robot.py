import time
from enum import StrEnum
from threading import Thread

import serial
from serial.tools import list_ports

ARDUINO_VENDOR_ID = 0x2341
BAUD_RATE = 9600
BOOT_TIME_S = 2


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


def find_port() -> str:
    for port in list_ports.comports():
        if port.vid == ARDUINO_VENDOR_ID:
            return port.device
    raise SystemExit("Arduino not found. Is it plugged in?")


class Robot:

    def __init__(self) -> None:
        self._port = serial.Serial(find_port(), BAUD_RATE)
        time.sleep(BOOT_TIME_S)
        self._port.reset_input_buffer()
        Thread(target=self._listen, daemon=True).start()

    def send(self, command: str) -> None:
        self._port.write(command.encode())

    def _listen(self) -> None:
        while True:
            event = self._port.readline().decode(errors="replace").strip()
            self._handle_event(event)

    def _handle_event(self, event: str) -> None:
        print(f"\rrobot: {event}\n> ", end="", flush=True)
        if event in EVENT_RESPONSES:
            self.send(EVENT_RESPONSES[event])
