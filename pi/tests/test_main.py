import pytest

from riftsort.main import check_timezone


def test_wrong_timezone_exits(monkeypatch):
    monkeypatch.setenv("TZ", "UTC")
    with pytest.raises(SystemExit) as exc:
        check_timezone()
    assert "Europe/Berlin" in str(exc.value)


def test_correct_timezone(monkeypatch):
    monkeypatch.setenv("TZ", "Europe/Berlin")
    check_timezone()
