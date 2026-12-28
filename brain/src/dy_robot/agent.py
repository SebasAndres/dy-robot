from dy_robot.environment import State
from dy_robot.robot import Mood


class Agent:

    def step(self, state: State) -> Mood:
        return Mood.NEUTRAL  # TODO: choose a mood from the state

    def is_relevant_status(self, state: State, new_state: State) -> bool | None:
        return None  # TODO

    def learn(self, state: State, action: Mood, reward: float | None, new_state: State) -> None:
        ...  # TODO: update the policy
