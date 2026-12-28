from dataclasses import dataclass

from dy_robot.environment.notifications import Notification
from dy_robot.environment.sensors import CalendarEvent, SystemStatus, Weather


@dataclass(frozen=True)
class State:
    hour: int
    system_status: SystemStatus
    weather: Weather | None
    calendar_events: tuple[CalendarEvent, ...] | None
    notifications: tuple[Notification, ...]
