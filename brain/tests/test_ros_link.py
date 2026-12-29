"""Runs only where ROS 2 is installed. It uses real topics, with a node in the robot's place."""

import time
from queue import SimpleQueue
from threading import Thread

import pytest

rclpy = pytest.importorskip("rclpy")

from rclpy.context import Context  # noqa: E402
from rclpy.executors import ExternalShutdownException, SingleThreadedExecutor  # noqa: E402
from std_msgs.msg import String  # noqa: E402

from dy_robot.links.ros_link import RosLink  # noqa: E402


def spin(executor: SingleThreadedExecutor) -> None:
    try:
        executor.spin()
    except ExternalShutdownException:
        pass


def test_exchanges_commands_and_events_with_the_robot() -> None:
    context = Context()
    rclpy.init(context=context)
    robot = rclpy.create_node("robot", context=context)
    commands: SimpleQueue[str] = SimpleQueue()
    robot.create_subscription(String, "robot/command", lambda message: commands.put(message.data), 10)
    publisher = robot.create_publisher(String, "robot/event", 10)
    executor = SingleThreadedExecutor(context=context)
    executor.add_node(robot)
    spinner = Thread(target=spin, args=(executor,), daemon=True)
    spinner.start()

    try:
        link = RosLink()

        link.send("h")
        assert commands.get(timeout=5) == "h"

        deadline = time.monotonic() + 5
        while publisher.get_subscription_count() == 0 and time.monotonic() < deadline:
            time.sleep(0.05)
        publisher.publish(String(data="button pressed"))
        assert link.read_event() == "button pressed"
    finally:
        rclpy.try_shutdown(context=context)
        spinner.join(timeout=5)
