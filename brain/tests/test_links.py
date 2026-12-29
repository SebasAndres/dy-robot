from types import SimpleNamespace

import pytest

from dy_robot.links import create_link, serial_link


@pytest.fixture(autouse=True)
def no_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ROBOT_LINK", raising=False)
    monkeypatch.delenv("ROBOT_PORT", raising=False)


def plug(monkeypatch: pytest.MonkeyPatch, **vendor_ids: int | None) -> None:
    ports = [SimpleNamespace(device=device, vid=vid) for device, vid in vendor_ids.items()]
    monkeypatch.setattr(serial_link.list_ports, "comports", lambda: ports)


@pytest.mark.parametrize("vendor_id", [0x2341, 0x10C4, 0x1A86])
def test_finds_the_board_among_other_ports(monkeypatch: pytest.MonkeyPatch, vendor_id: int) -> None:
    plug(monkeypatch, other=None, mouse=0x046D, board=vendor_id)

    assert serial_link.find_port() == "board"


def test_the_chosen_port_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    plug(monkeypatch, board=0x2341)
    monkeypatch.setenv("ROBOT_PORT", "/dev/ttyUSB3")

    assert serial_link.find_port() == "/dev/ttyUSB3"


def test_stops_when_there_is_no_board(monkeypatch: pytest.MonkeyPatch) -> None:
    plug(monkeypatch, mouse=0x046D)

    with pytest.raises(SystemExit, match="ROBOT_PORT"):
        serial_link.find_port()


def test_uses_the_serial_port_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("dy_robot.links.SerialLink", lambda: "serial link")

    assert create_link() == "serial link"


def test_rejects_an_unknown_link(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ROBOT_LINK", "smoke signals")

    with pytest.raises(SystemExit, match="smoke signals"):
        create_link()
