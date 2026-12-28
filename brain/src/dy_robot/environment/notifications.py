import atexit
import json
import logging
import subprocess
from collections import deque
from collections.abc import Iterator
from dataclasses import dataclass
from threading import Event, Lock, Thread

logger = logging.getLogger(__name__)

MAX_NOTIFICATIONS = 20

MONITOR_COMMAND = (
    "busctl",
    "--user",
    "--json=short",
    "--match=type='method_call',interface='org.freedesktop.Notifications',member='Notify'",
    "--match=type='signal',interface='dyrobot.ClaudeCode',member='Notify'",
    "monitor",
)


@dataclass(frozen=True)
class Notification:
    app: str
    title: str
    body: str
    received_at: float


class NotificationInbox:

    def __init__(self) -> None:
        self._notifications: deque[Notification] = deque(maxlen=MAX_NOTIFICATIONS)
        self._lock = Lock()
        self._has_news = Event()

    def add(self, notification: Notification) -> None:
        with self._lock:
            self._notifications.append(notification)
        self._has_news.set()

    def wait_for_news(self, timeout: float) -> None:
        self._has_news.wait(timeout)
        self._has_news.clear()

    def snapshot(self) -> tuple[Notification, ...]:
        with self._lock:
            return tuple(self._notifications)


def parse_notification(line: str) -> Notification:
    message = json.loads(line)
    app, _, _, title, body, *_ = message["payload"]["data"]
    return Notification(app, title, body, message["timestamp-realtime"] / 1_000_000)


def read_desktop_notifications() -> Iterator[str]:
    process = subprocess.Popen(MONITOR_COMMAND, stdout=subprocess.PIPE, text=True)
    atexit.register(process.terminate)
    yield from process.stdout


def listen(inbox: NotificationInbox) -> None:
    for line in read_desktop_notifications():
        try:
            notification = parse_notification(line)
        except (ValueError, KeyError, TypeError):
            logger.exception("Skipping a notification that could not be parsed")
            continue
        inbox.add(notification)


def start_listening() -> NotificationInbox:
    inbox = NotificationInbox()
    Thread(target=listen, args=(inbox,), daemon=True).start()
    return inbox
