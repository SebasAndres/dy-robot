from dy_robot.links import create_link
from dy_robot.robot import Robot


def main() -> None:
    robot = Robot(create_link())
    try:
        while True:
            robot.send(input("> "))
    except (KeyboardInterrupt, EOFError):
        print()


if __name__ == "__main__":
    main()
