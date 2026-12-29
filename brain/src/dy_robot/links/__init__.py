import os

from dy_robot.links.link import Link
from dy_robot.links.serial_link import SerialLink

__all__ = ["Link", "create_link"]


def create_link() -> Link:
    """The link chosen with ROBOT_LINK: serial (by default) or ros."""
    name = os.environ.get("ROBOT_LINK", "serial")
    if name == "serial":
        return SerialLink()
    if name == "ros":
        from dy_robot.links.ros_link import RosLink  # only here, so ROS 2 stays optional

        return RosLink()
    raise SystemExit(f"Unknown ROBOT_LINK: {name}. Use serial or ros.")
