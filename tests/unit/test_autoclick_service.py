"""Tests pour core.autoclick_service."""

from unittest.mock import patch

from src.core import autoclick_service as service_module


def _service(**kwargs):
    return service_module.AutoclickService(image_path="img.png", **kwargs)


def test_click_is_counted_for_its_source():
    """Un clic réussi est journalisé sous la source du service."""
    counted = []
    service = _service(source="opencode", on_counted=lambda: counted.append(True))

    with patch.object(service_module.detector, "locate", return_value=(1, 2)), \
         patch.object(service_module.clicker, "click_and_return", return_value=True) as click, \
         patch.object(service_module.click_stats, "increment") as increment, \
         patch.object(service_module.time, "sleep"):
        assert service._scan_and_click() is True

    click.assert_called_once_with(1, 2)
    increment.assert_called_once_with("opencode")
    assert counted == [True]


def test_no_click_when_stopped_during_pre_click_delay():
    """ESC ou désactivation pendant le délai avant clic annule le clic."""
    service = _service()

    with patch.object(service_module.detector, "locate", return_value=(1, 2)), \
         patch.object(service_module.clicker, "click_and_return") as click, \
         patch.object(service_module.time, "sleep", lambda _: service._stop_event.set()):
        assert service._scan_and_click() is False

    click.assert_not_called()
    assert not service_module._ACTION_LOCK.locked()


def test_no_click_when_button_absent():
    service = _service()

    with patch.object(service_module.detector, "locate", return_value=None), \
         patch.object(service_module.clicker, "click_and_return") as click:
        assert service._scan_and_click() is False

    click.assert_not_called()
