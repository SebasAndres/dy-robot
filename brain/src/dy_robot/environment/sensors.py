from datetime import datetime


def get_hour() -> int:
    return datetime.now().hour


def get_system_status():
    ...  # TODO: cpu, memory, wifi


def get_weather():
    ...  # TODO


def get_calendar_events():
    ...  # TODO


def get_claude_status():
    ...  # TODO: read what the Claude Code hooks report
