from dataclasses import dataclass
from typing import Any

from dy_robot.environment.notifications import Notification


@dataclass(frozen=True)
class State:
    hour: int
    system_status: Any
    weather: Any
    calendar_events: Any
    notifications: tuple[Notification, ...]
    claude_status: Any
