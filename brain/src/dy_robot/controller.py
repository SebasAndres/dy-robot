import time

from dy_robot.agent import Agent
from dy_robot.environment import Environment
from dy_robot.robot import Robot

MIN_MOOD_TIME_S = 180
CHECK_INTERVAL_S = 10


def agent_loop(robot: Robot) -> None:
    agent = Agent()
    environment = Environment(robot)

    state = environment.read()
    action = agent.step(state)
    environment.step(action)
    mood_started_at = time.monotonic()

    while True:
        environment.wait_for_news(timeout=CHECK_INTERVAL_S)

        new_state = environment.read()
        mood_time = time.monotonic() - mood_started_at

        if mood_time < MIN_MOOD_TIME_S or not agent.is_relevant_status(state, new_state):
            continue

        reward = environment.get_reward()
        agent.learn(state, action, reward, new_state)
        state = new_state
        action = agent.step(state)
        environment.step(action)
        mood_started_at = time.monotonic()


def main() -> None:
    try:
        agent_loop(Robot())
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
