import logging
import time
from collections.abc import Callable
from functools import wraps

logger = logging.getLogger(__name__)


def refresh_every[T](seconds: float) -> Callable[[Callable[[], T]], Callable[[], T | None]]:
    """Call the sensor at most once per interval. If it fails, keep its last value."""

    def decorator(sensor: Callable[[], T]) -> Callable[[], T | None]:
        value: T | None = None
        expires_at = float("-inf")

        @wraps(sensor)
        def wrapper() -> T | None:
            nonlocal value, expires_at
            if time.monotonic() < expires_at:
                return value
            try:
                value = sensor()
            except Exception:  # a broken sensor must not stop the robot
                logger.exception("%s failed, keeping its last value", sensor.__name__)
            expires_at = time.monotonic() + seconds
            return value

        return wrapper

    return decorator
