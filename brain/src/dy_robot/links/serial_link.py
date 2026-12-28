import os
import time

import serial
from serial.tools import list_ports

from dy_robot.links.link import Link

BOARD_VENDOR_IDS = {
    0x2341,  # Arduino
    0x10C4,  # CP2102, in many ESP32 boards
    0x1A86,  # CH340, in many ESP32 boards and Arduino clones
}
BAUD_RATE = 9600
BOOT_TIME_S = 2


def find_port() -> str:
    port = os.environ.get("ROBOT_PORT")
    if port:
        return port
    for candidate in list_ports.comports():
        if candidate.vid in BOARD_VENDOR_IDS:
            return candidate.device
    raise SystemExit("Robot not found. Is it plugged in? You can set its port with ROBOT_PORT.")


class SerialLink(Link):

    def __init__(self) -> None:
        self._port = serial.Serial(find_port(), BAUD_RATE)
        time.sleep(BOOT_TIME_S)
        self._port.reset_input_buffer()

    def send(self, command: str) -> None:
        self._port.write(command.encode())

    def read_event(self) -> str:
        return self._port.readline().decode(errors="replace").strip()
