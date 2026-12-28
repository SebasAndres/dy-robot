import atexit
import time
from queue import SimpleQueue
from threading import Thread

try:
    import rclpy
    from rclpy.signals import SignalHandlerOptions
    from std_msgs.msg import String
except ImportError as error:
    raise SystemExit(f"ROS 2 is not available ({error}). See brain/README.md.") from error

from dy_robot.links.link import Link

NODE_NAME = "robot_brain"
COMMAND_TOPIC = "robot/command"
EVENT_TOPIC = "robot/event"
QUEUE_LENGTH = 10
CONNECTION_TIMEOUT_S = 10


class RosLink(Link):

    def __init__(self) -> None:
        rclpy.init(signal_handler_options=SignalHandlerOptions.NO)  # Ctrl+C stays with Python
        self._events: SimpleQueue[str] = SimpleQueue()
        self._node = rclpy.create_node(NODE_NAME)
        self._publisher = self._node.create_publisher(String, COMMAND_TOPIC, QUEUE_LENGTH)
        self._node.create_subscription(
            String, EVENT_TOPIC, lambda message: self._events.put(message.data), QUEUE_LENGTH
        )
        self._wait_for_robot()

        spinner = Thread(target=rclpy.spin, args=(self._node,), daemon=True)
        spinner.start()
        atexit.register(self._close, spinner)

    def send(self, command: str) -> None:
        self._publisher.publish(String(data=command))

    def read_event(self) -> str:
        return self._events.get()

    def _wait_for_robot(self) -> None:
        """A command sent before the robot is listening would be lost."""
        deadline = time.monotonic() + CONNECTION_TIMEOUT_S
        while self._publisher.get_subscription_count() == 0:
            if time.monotonic() >= deadline:
                raise SystemExit("Robot not found in ROS 2. Is the micro-ROS agent running?")
            time.sleep(0.1)

    def _close(self, spinner: Thread) -> None:
        rclpy.try_shutdown()
        spinner.join(timeout=1)
