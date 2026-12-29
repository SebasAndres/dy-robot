from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from dy_robot import controller as controller_module
from dy_robot.controller import MIN_MOOD_TIME_S, Controller
from dy_robot.environment.notifications import Notification
from dy_robot.robot import APP_NAME, BUTTON_PRESSED, Mood


class Scenario:
    """A controller with a fake clock, agent and environment. The base mood is TIRED."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.now = 0.0
        monkeypatch.setattr(controller_module, "time", SimpleNamespace(monotonic=lambda: self.now))
        self.agent = Mock()
        self.agent.step.return_value = Mood.TIRED
        self.agent.is_relevant_status.return_value = False
        self.environment = Mock()
        self.environment.read.return_value = SimpleNamespace(notifications=())
        self.controller = Controller(self.agent, self.environment)

    def step(self, at: float, event: str | None = None, app: str = "Claude Code") -> None:
        self.now = at
        if event:
            seen = self.environment.read.return_value.notifications
            news = Notification(app, event, "", at)
            self.environment.read.return_value = SimpleNamespace(notifications=(*seen, news))
        self.controller.step()

    @property
    def shown(self) -> list[Mood]:
        return [call.args[0] for call in self.environment.step.call_args_list]


@pytest.fixture
def scenario(monkeypatch: pytest.MonkeyPatch) -> Scenario:
    return Scenario(monkeypatch)


def test_returns_to_the_previous_mood_after_a_reaction(scenario: Scenario) -> None:
    scenario.step(at=1, event="Stop")
    scenario.step(at=3)
    assert scenario.shown == [Mood.TIRED, Mood.HAPPY]

    scenario.step(at=6)
    scenario.step(at=20)
    assert scenario.shown == [Mood.TIRED, Mood.HAPPY, Mood.TIRED]


def test_a_new_reaction_replaces_the_current_one(scenario: Scenario) -> None:
    scenario.step(at=1, event="Stop")
    scenario.step(at=2, event="StopFailure")
    scenario.step(at=7)
    scenario.step(at=12)

    assert scenario.shown == [Mood.TIRED, Mood.HAPPY, Mood.ANGRY, Mood.TIRED]


def test_reacts_to_the_button_for_a_moment(scenario: Scenario) -> None:
    scenario.step(at=1, event=BUTTON_PRESSED, app=APP_NAME)
    scenario.step(at=4)

    assert scenario.shown == [Mood.TIRED, Mood.HAPPY, Mood.TIRED]


def test_wakes_up_when_the_reaction_ends(scenario: Scenario) -> None:
    scenario.step(at=1, event="Stop")
    scenario.step(at=2)

    scenario.environment.wait_for_news.assert_called_with(timeout=2)


def test_mood_chosen_during_a_reaction_is_shown_when_it_ends(scenario: Scenario) -> None:
    start = MIN_MOOD_TIME_S + 1
    scenario.agent.is_relevant_status.side_effect = [True, False]
    scenario.agent.step.return_value = Mood.ASLEEP

    scenario.step(at=start, event="Stop")
    assert scenario.shown == [Mood.TIRED, Mood.HAPPY]

    scenario.step(at=start + 5)
    assert scenario.shown == [Mood.TIRED, Mood.HAPPY, Mood.ASLEEP]


def test_ignores_other_events_and_apps(scenario: Scenario) -> None:
    scenario.step(at=1, event="UserPromptSubmit")
    scenario.step(at=2, event="Stop", app="Slack")

    assert scenario.shown == [Mood.TIRED]
