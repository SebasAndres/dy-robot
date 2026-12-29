from collections.abc import Iterable
from dataclasses import dataclass

from dy_robot import claude_hook, robot
from dy_robot.environment.notifications import Notification
from dy_robot.robot import Mood


@dataclass(frozen=True)
class Reaction:
    """A mood shown for a moment, before going back to the previous one."""

    mood: Mood
    duration_s: float


CLAUDE_REACTIONS: dict[str, Reaction] = {
    "Stop": Reaction(Mood.HAPPY, 3),
    "StopFailure": Reaction(Mood.ANGRY, 10),
    "Notification": Reaction(Mood.SURPRISED, 3),
}

ROBOT_REACTIONS: dict[str, Reaction] = {
    robot.BUTTON_PRESSED: Reaction(Mood.HAPPY, 3),
}

REACTIONS: dict[str, dict[str, Reaction]] = {
    claude_hook.APP_NAME: CLAUDE_REACTIONS,
    robot.APP_NAME: ROBOT_REACTIONS,
}


def choose_reaction(notifications: Iterable[Notification]) -> Reaction | None:
    """The reaction to the latest notification that has one."""
    reaction = None
    for notification in notifications:
        reaction = REACTIONS.get(notification.app, {}).get(notification.title, reaction)
    return reaction
