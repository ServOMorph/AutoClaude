"""Tests pour detector.match_recommended sur des captures synthétiques."""

from pathlib import Path

import cv2
import numpy as np
import pytest

from src.config.constants import (
    ASSET_BLOCKED_PNG, ASSET_RECOMMENDED_PNG, ASSET_SUBMIT_INACTIVE_PNG,
)
from src.core import detector

MONITOR = {"left": 100, "top": 0}


def _gray(path):
    return cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2GRAY)


def _frame(with_submit: bool, rec_positions):
    frame = np.full((800, 1200), 26, dtype=np.uint8)
    rec = _gray(ASSET_RECOMMENDED_PNG)
    for x, y in rec_positions:
        frame[y:y + rec.shape[0], x:x + rec.shape[1]] = rec
    if with_submit:
        sub = _gray(ASSET_SUBMIT_INACTIVE_PNG)
        frame[600:600 + sub.shape[0], 200:200 + sub.shape[1]] = sub
    return [(MONITOR, frame)]


@pytest.fixture(autouse=True)
def _clear_cache():
    detector._template_cache.clear()


def test_recommended_found_above_inactive_submit():
    rec_h, rec_w = _gray(ASSET_RECOMMENDED_PNG).shape
    coords = detector.match_recommended(
        _frame(True, [(260, 410)]), ASSET_RECOMMENDED_PNG, ASSET_SUBMIT_INACTIVE_PNG)
    assert coords == (100 + 260 + rec_w // 2, 410 + rec_h // 2)


def test_recommended_ignored_without_submit_button():
    assert detector.match_recommended(
        _frame(False, [(260, 410)]), ASSET_RECOMMENDED_PNG, ASSET_SUBMIT_INACTIVE_PNG) is None


def test_recommended_ignored_when_too_far_above():
    assert detector.match_recommended(
        _frame(True, [(260, 50)]), ASSET_RECOMMENDED_PNG, ASSET_SUBMIT_INACTIVE_PNG) is None


def test_closest_recommended_wins_over_answered_history():
    rec_h, _ = _gray(ASSET_RECOMMENDED_PNG).shape
    coords = detector.match_recommended(
        _frame(True, [(260, 250), (260, 450)]), ASSET_RECOMMENDED_PNG, ASSET_SUBMIT_INACTIVE_PNG)
    assert coords[1] == 450 + rec_h // 2


def test_recommended_found_with_other_text_rendering():
    """Rendu réel à une autre largeur de panneau : score d'environ 0,885."""
    frame = _frame(True, [])[0][1]
    variant = _gray(Path(__file__).parent.parent / "fixtures" / "recommande_variante.png")
    frame[400:400 + variant.shape[0], 260:260 + variant.shape[1]] = variant
    assert detector.match_recommended(
        [(MONITOR, frame)], ASSET_RECOMMENDED_PNG, ASSET_SUBMIT_INACTIVE_PNG) is not None


def test_blocked_screen_is_excluded():
    crop = _gray(Path(__file__).parent.parent / "fixtures" / "ecran_bloque.png")
    blocked = np.full((800, 1200), 26, dtype=np.uint8)
    blocked[100:100 + crop.shape[0], 50:50 + crop.shape[1]] = crop
    clean = _frame(True, [])[0]

    safe, found = detector.split_blocked(
        [(MONITOR, blocked), clean], ASSET_BLOCKED_PNG)

    assert found is True
    assert len(safe) == 1 and safe[0][1] is clean[1]
