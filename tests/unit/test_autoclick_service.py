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


def _question_service():
    from src.core.targets import CLAUDE
    return _service(question=CLAUDE.question)


def test_question_selects_recommended_then_submits():
    """Sans bouton de confirmation, l'option recommandée est cliquée puis validée."""
    service = _question_service()

    with patch.object(service_module.detector, "grab_frames", return_value=[]), \
         patch.object(service_module.detector, "match", return_value=None), \
         patch.object(service_module.detector, "match_recommended", return_value=(5, 6)), \
         patch.object(service_module.detector, "locate", return_value=(7, 8)), \
         patch.object(service_module.clicker, "click_and_return", return_value=True) as click, \
         patch.object(service_module.click_stats, "increment") as increment, \
         patch.object(service_module.time, "sleep"):
        assert service._scan_and_click() is True

    assert [c.args for c in click.call_args_list] == [(5, 6), (7, 8)]
    increment.assert_called_once_with("claude")


def test_question_not_counted_when_submit_missing():
    service = _question_service()

    with patch.object(service_module.detector, "grab_frames", return_value=[]), \
         patch.object(service_module.detector, "match", return_value=None), \
         patch.object(service_module.detector, "match_recommended", return_value=(5, 6)), \
         patch.object(service_module.detector, "locate", return_value=None), \
         patch.object(service_module.clicker, "click_and_return", return_value=True), \
         patch.object(service_module.click_stats, "increment") as increment, \
         patch.object(service_module.time, "sleep"):
        assert service._scan_and_click() is False

    increment.assert_not_called()


def test_confirm_button_has_priority_over_question():
    service = _question_service()

    with patch.object(service_module.detector, "grab_frames", return_value=[]), \
         patch.object(service_module.detector, "match", return_value=(1, 2)), \
         patch.object(service_module.detector, "match_recommended") as recommended, \
         patch.object(service_module.clicker, "click_and_return", return_value=True) as click, \
         patch.object(service_module.click_stats, "increment"), \
         patch.object(service_module.time, "sleep"):
        assert service._scan_and_click() is True

    click.assert_called_once_with(1, 2)
    recommended.assert_not_called()


def test_no_click_when_button_absent():
    service = _service()

    with patch.object(service_module.detector, "locate", return_value=None), \
         patch.object(service_module.clicker, "click_and_return") as click:
        assert service._scan_and_click() is False

    click.assert_not_called()


def test_submit_uses_dedicated_threshold_and_waits_for_slow_ui():
    """Le bouton actif tolère un rendu différent et apparaît parfois tard."""
    service = _question_service()
    answers = iter([None, None, None, None, None, (7, 8)])

    with patch.object(service_module.detector, "grab_frames", return_value=[]), \
         patch.object(service_module.detector, "match", return_value=None), \
         patch.object(service_module.detector, "match_recommended", return_value=(5, 6)), \
         patch.object(service_module.detector, "locate", side_effect=lambda *a: next(answers)) as locate, \
         patch.object(service_module.clicker, "click_and_return", return_value=True) as click, \
         patch.object(service_module.click_stats, "increment"), \
         patch.object(service_module.time, "sleep"):
        assert service._scan_and_click() is True

    assert [c.args for c in click.call_args_list] == [(5, 6), (7, 8)]
    assert locate.call_args.args[1] == service_module.SUBMIT_THRESHOLD
