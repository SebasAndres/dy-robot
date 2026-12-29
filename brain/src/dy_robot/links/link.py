from abc import ABC, abstractmethod


class Link(ABC):
    """How the PC talks to the robot. Every link carries the same commands and events."""

    @abstractmethod
    def send(self, command: str) -> None: ...

    @abstractmethod
    def read_event(self) -> str:
        """Wait for the next event."""
