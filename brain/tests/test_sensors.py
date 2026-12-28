from datetime import UTC, datetime, timedelta

import pytest

from dy_robot.environment import sensors
from dy_robot.environment.cache import refresh_every
from dy_robot.environment.sensors import Weather, parse_calendar, parse_wifi_signal

CALENDAR = b"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:test
BEGIN:VEVENT
UID:1
SUMMARY:Daily
DTSTART:20260101T150000Z
DTEND:20260101T153000Z
RRULE:FREQ=DAILY
END:VEVENT
BEGIN:VEVENT
UID:2
SUMMARY:Holiday
DTSTART;VALUE=DATE:20260110
DTEND;VALUE=DATE:20260111
END:VEVENT
BEGIN:VEVENT
UID:3
SUMMARY:Old
DTSTART:20250101T150000Z
DTEND:20250101T153000Z
END:VEVENT
END:VCALENDAR
""".replace(b"\n", b"\r\n")


def test_parse_wifi_signal() -> None:
    assert parse_wifi_signal(" :90\n*:72\n") == 72
    assert parse_wifi_signal(" :90\n") is None


def test_parse_calendar_expands_recurring_and_all_day_events() -> None:
    start = datetime(2026, 1, 10, 12, tzinfo=UTC)

    events = parse_calendar(CALENDAR, start, start + timedelta(hours=6))

    assert [event.title for event in events] == ["Holiday", "Daily"]
    assert events[1].start == datetime(2026, 1, 10, 15, tzinfo=UTC)


def test_get_weather(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ROBOT_LATITUDE", "0")
    monkeypatch.setenv("ROBOT_LONGITUDE", "0")
    response = b'{"current": {"temperature_2m": 21.5, "weather_code": 61}}'
    monkeypatch.setattr(sensors, "download", lambda url: response)

    assert sensors.get_weather.__wrapped__() == Weather(21.5, 61)


def test_sensor_is_cached() -> None:
    calls: list[int] = []
    sensor = refresh_every(60)(lambda: calls.append(1) or len(calls))

    assert [sensor(), sensor()] == [1, 1]


def test_failing_sensor_keeps_its_last_value() -> None:
    results = iter(["value"])
    sensor = refresh_every(0)(lambda: next(results))

    assert [sensor(), sensor()] == ["value", "value"]
