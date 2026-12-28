from dy_robot.environment import notifications, sensors
from dy_robot.environment.state import State
from dy_robot.robot import Mood, Robot


class Environment:

    def __init__(self, robot: Robot) -> None:
        self._robot = robot
        self._inbox = notifications.start_listening()

    def read(self) -> State:
        return State(
            hour=sensors.get_hour(),
            system_status=sensors.get_system_status(),
            weather=sensors.get_weather(),
            calendar_events=sensors.get_calendar_events(),
            notifications=self._inbox.snapshot(),
            claude_status=sensors.get_claude_status(),
        )

    def wait_for_news(self, timeout: float) -> None:
        self._inbox.wait_for_news(timeout)

    def step(self, action: Mood) -> None:
        self._robot.send(action)

    def get_reward(self) -> float | None:
        return None  # TODO
