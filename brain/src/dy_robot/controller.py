import time

from dy_robot.agent import Agent
from dy_robot.environment import Environment, State
from dy_robot.links import create_link
from dy_robot.reactions import Reaction, choose_reaction
from dy_robot.robot import Robot

MIN_MOOD_TIME_S = 180
CHECK_INTERVAL_S = 10


class Controller:
    """Shows the mood chosen by the agent, interrupted by brief reactions."""

    def __init__(self, agent: Agent, environment: Environment) -> None:
        self._agent = agent
        self._environment = environment
        self._reaction_ends_at: float | None = None

        self._state = environment.read()
        self._seen = self._state.notifications
        self._start_mood()

    def step(self) -> None:
        self._environment.wait_for_news(timeout=self._wait_time())
        new_state = self._environment.read()
        self._update_reaction(new_state)
        self._update_mood(new_state)

    def _wait_time(self) -> float:
        if self._reaction_ends_at is None:
            return CHECK_INTERVAL_S
        return min(CHECK_INTERVAL_S, max(0, self._reaction_ends_at - time.monotonic()))

    def _update_reaction(self, new_state: State) -> None:
        news = [item for item in new_state.notifications if item not in self._seen]
        self._seen = new_state.notifications

        reaction = choose_reaction(news)
        if reaction:
            self._start_reaction(reaction)
        elif self._reaction_ends_at is not None and time.monotonic() >= self._reaction_ends_at:
            self._reaction_ends_at = None
            self._environment.step(self._mood)

    def _start_reaction(self, reaction: Reaction) -> None:
        self._environment.step(reaction.mood)
        self._reaction_ends_at = time.monotonic() + reaction.duration_s

    def _update_mood(self, new_state: State) -> None:
        mood_time = time.monotonic() - self._mood_started_at
        if mood_time < MIN_MOOD_TIME_S or not self._agent.is_relevant_status(self._state, new_state):
            return

        reward = self._environment.get_reward()
        self._agent.learn(self._state, self._mood, reward, new_state)
        self._state = new_state
        self._start_mood()

    def _start_mood(self) -> None:
        self._mood = self._agent.step(self._state)
        self._mood_started_at = time.monotonic()
        if self._reaction_ends_at is None:  # otherwise it is shown when the reaction ends
            self._environment.step(self._mood)


def main() -> None:
    try:
        controller = Controller(Agent(), Environment(Robot(create_link())))
        while True:
            controller.step()
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
