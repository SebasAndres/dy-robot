from collections.abc import Iterable
from dataclasses import dataclass

from dy_robot.claude_hook import APP_NAME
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


def choose_reaction(notifications: Iterable[Notification]) -> Reaction | None:
    """The reaction to the latest Claude Code event that has one."""
    reaction = None
    for notification in notifications:
        if notification.app == APP_NAME:
            reaction = CLAUDE_REACTIONS.get(notification.title, reaction)
    return reaction
