import json
import os
import subprocess
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from urllib.parse import urlencode
from urllib.request import urlopen

import icalendar
import psutil
import recurring_ical_events

from dy_robot.environment.cache import refresh_every

REQUEST_TIMEOUT_S = 5
WEATHER_INTERVAL_S = 15 * 60
CALENDAR_INTERVAL_S = 5 * 60
CALENDAR_WINDOW = timedelta(hours=24)

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
WIFI_COMMAND = ("nmcli", "-t", "-f", "IN-USE,SIGNAL", "device", "wifi", "list", "--rescan", "no")


@dataclass(frozen=True)
class SystemStatus:
    cpu_percent: float
    memory_percent: float
    wifi_signal: int | None  # 0 to 100, None when disconnected


@dataclass(frozen=True)
class Weather:
    temperature_c: float
    code: int  # WMO weather code: 0 is clear, 61 is rain, 95 is thunderstorm


@dataclass(frozen=True)
class CalendarEvent:
    title: str
    start: datetime
    end: datetime


def get_hour() -> int:
    return datetime.now().hour


def get_system_status() -> SystemStatus:
    return SystemStatus(
        cpu_percent=psutil.cpu_percent(),  # average since the previous call
        memory_percent=psutil.virtual_memory().percent,
        wifi_signal=get_wifi_signal(),
    )


def get_wifi_signal() -> int | None:
    try:
        result = subprocess.run(WIFI_COMMAND, capture_output=True, text=True, timeout=2)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return parse_wifi_signal(result.stdout)


def parse_wifi_signal(output: str) -> int | None:
    for line in output.splitlines():
        in_use, _, signal = line.partition(":")
        if in_use == "*":
            return int(signal)
    return None


@refresh_every(WEATHER_INTERVAL_S)
def get_weather() -> Weather | None:
    latitude = os.environ.get("ROBOT_LATITUDE")
    longitude = os.environ.get("ROBOT_LONGITUDE")
    if not latitude or not longitude:
        return None
    query = urlencode({
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,weather_code",
    })
    current = json.loads(download(f"{WEATHER_URL}?{query}"))["current"]
    return Weather(current["temperature_2m"], current["weather_code"])


@refresh_every(CALENDAR_INTERVAL_S)
def get_calendar_events() -> tuple[CalendarEvent, ...]:
    url = os.environ.get("ROBOT_CALENDAR_URL")
    if not url:
        return ()
    now = datetime.now().astimezone()
    return parse_calendar(download(url), now, now + CALENDAR_WINDOW)


def parse_calendar(ics: bytes, start: datetime, end: datetime) -> tuple[CalendarEvent, ...]:
    calendar = icalendar.Calendar.from_ical(ics)
    events = [
        CalendarEvent(str(event.get("SUMMARY", "")), to_datetime(event.start), to_datetime(event.end))
        for event in recurring_ical_events.of(calendar).between(start, end)
    ]
    return tuple(sorted(events, key=lambda event: event.start))


def to_datetime(value: date) -> datetime:
    """All-day events have dates instead of datetimes."""
    if not isinstance(value, datetime):
        value = datetime.combine(value, time.min)
    return value.astimezone()


def download(url: str) -> bytes:
    with urlopen(url, timeout=REQUEST_TIMEOUT_S) as response:
        return response.read()
