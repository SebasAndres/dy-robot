import time

from dy_robot.environment import notifications, sensors
from dy_robot.environment.state import State
from dy_robot.robot import APP_NAME, Mood, Robot


class Environment:

    def __init__(self, robot: Robot) -> None:
        self._robot = robot
        self._inbox = notifications.start_listening()
        robot.listen(self._add_robot_event)

    def _add_robot_event(self, event: str) -> None:
        self._inbox.add(notifications.Notification(APP_NAME, event, "", time.time()))

    def read(self) -> State:
        return State(
            hour=sensors.get_hour(),
            system_status=sensors.get_system_status(),
            weather=sensors.get_weather(),
            calendar_events=sensors.get_calendar_events(),
            notifications=self._inbox.snapshot(),
        )

    def wait_for_news(self, timeout: float) -> None:
        self._inbox.wait_for_news(timeout)

    def step(self, action: Mood) -> None:
        self._robot.send(action)

    def get_reward(self) -> float | None:
        return None  # TODO
