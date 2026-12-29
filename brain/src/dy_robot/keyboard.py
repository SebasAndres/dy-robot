from dy_robot.links import create_link
from dy_robot.robot import BUTTON_PRESSED, Mood, Robot


def handle_event(robot: Robot, event: str) -> None:
    print(f"\rrobot: {event}\n> ", end="", flush=True)
    if event == BUTTON_PRESSED:
        robot.send(Mood.HAPPY)


def main() -> None:
    robot = Robot(create_link())
    robot.listen(lambda event: handle_event(robot, event))
    try:
        while True:
            robot.send(input("> "))
    except (KeyboardInterrupt, EOFError):
        print()


if __name__ == "__main__":
    main()
