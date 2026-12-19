"""TODO: description du module."""

from src.config.constants import BLOCKED_THRESHOLD, CONFIDENCE_THRESHOLD, RECOMMENDED_THRESHOLD
from src.core.monitors import get_all_monitors

try:
    import mss as _mss
except Exception:
    _mss = None

import threading

# Instance MSS persistante — évite d'allouer/désallouer un device context à
# chaque détection (toutes les 0.5s). Sur sessions longues, la création répétée
# fragmente le pool de GDI handles.
_mss_instance = None
_mss_lock = threading.Lock()


def _get_mss():
    """Retourne l'instance MSS partagée (lazy init), None si mss indisponible."""
    global _mss_instance
    if _mss is None:
        return None
    with _mss_lock:
        if _mss_instance is None:
            try:
                _mss_instance = _mss.mss()
            except Exception:
                _mss_instance = None
    return _mss_instance

try:
    import cv2 as _cv2
    import numpy as _np
    # Le pool de threads interne d'OpenCV (~20 threads) est inutile pour un
    # matchTemplate sur une capture d'écran et gonfle inutilement le compteur
    # de threads du process. Un seul thread suffit largement en pratique.
    _cv2.setNumThreads(1)
except Exception:
    _cv2 = None
    _np = None

try:
    import pyautogui as _pyautogui
    _pyautogui.FAILSAFE = False
except Exception:
    _pyautogui = None

_find_image_fn = None
try:
    from outils import image_finder
    for _name in ("find_image_on_screen", "find_image", "locate_image", "locate_on_screen"):
        if hasattr(image_finder, _name):
            _find_image_fn = getattr(image_finder, _name)
            break
except Exception:
    pass


def _center_from_tuple(t):
    """TODO: description de _center_from_tuple."""
    if len(t) == 2:
        return int(t[0]), int(t[1])
    if len(t) == 4:
        left, top, w, h = t
        return int(left + w / 2), int(top + h / 2)
    return None


def _mss_cv2(path: str, confidence: float = 0.8):
    """TODO: description de _mss_cv2."""
    global _mss_instance
    if not _mss or not _cv2 or not _np:
        return None
    sct = _get_mss()
    if sct is None:
        return None
    try:
        template = _cv2.imread(path)
        if template is None:
            return None
        template_gray = _cv2.cvtColor(template, _cv2.COLOR_BGR2GRAY)
        h, w = template_gray.shape
        for monitor in sct.monitors[1:]:
            screenshot = sct.grab(monitor)
            img = _np.array(screenshot)
            img_gray = _cv2.cvtColor(
                _cv2.cvtColor(img, _cv2.COLOR_BGRA2BGR),
                _cv2.COLOR_BGR2GRAY,
            )
            result = _cv2.matchTemplate(img_gray, template_gray, _cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = _cv2.minMaxLoc(result)
            if max_val >= confidence:
                x = monitor["left"] + max_loc[0] + w // 2
                y = monitor["top"] + max_loc[1] + h // 2
                return (int(x), int(y))
    except Exception:
        # En cas d'erreur, on jette l'instance partagée — état GDI peut être corrompu
        with _mss_lock:
            if _mss_instance is not None:
                try:
                    _mss_instance.close()
                except Exception:
                    pass
                _mss_instance = None
    return None


def _pyautogui_multimonitor(path: str, confidence: float = 0.8):
    """TODO: description de _pyautogui_multimonitor."""
    if not _pyautogui:
        return None
    monitors = get_all_monitors()
    if not monitors:
        return _pyautogui_single(path, confidence)
    for mon in monitors:
        try:
            region = (mon["x"], mon["y"], mon["width"], mon["height"])
            try:
                box = _pyautogui.locateOnScreen(path, confidence=confidence, region=region)
            except (TypeError, NotImplementedError):
                # confidence indisponible sans OpenCV → dégradation sans seuil
                box = _pyautogui.locateOnScreen(path, region=region)
            if box:
                x, y = _pyautogui.center(box)
                return (int(x), int(y))
        except Exception:
            continue
    return None


def _pyautogui_single(path: str, confidence: float = 0.8):
    """TODO: description de _pyautogui_single."""
    if not _pyautogui:
        return None
    try:
        try:
            box = _pyautogui.locateOnScreen(path, confidence=confidence)
        except (TypeError, NotImplementedError):
            # confidence indisponible sans OpenCV → dégradation sans seuil
            box = _pyautogui.locateOnScreen(path)
        if not box:
            return None
        x, y = _pyautogui.center(box)
        return int(x), int(y)
    except Exception:
        return None


def _outils_find(path: str):
    """TODO: description de _outils_find."""
    if not _find_image_fn:
        return None
    try:
        res = _find_image_fn(path)
        if res is None:
            return None
        if isinstance(res, tuple):
            return _center_from_tuple(res)
        if isinstance(res, dict) and {"left", "top", "width", "height"}.issubset(res.keys()):
            return int(res["left"] + res["width"] / 2), int(res["top"] + res["height"] / 2)
        if all(hasattr(res, a) for a in ("left", "top", "width", "height")):
            return int(res.left + res.width / 2), int(res.top + res.height / 2)
    except Exception:
        pass
    return None


def locate(path: str, confidence: float = None) -> tuple[int, int] | None:
    """TODO: description de locate."""
    if confidence is None:
        confidence = CONFIDENCE_THRESHOLD
    coords = _outils_find(path)
    if coords:
        return coords
    if _mss and _cv2:
        # mss+cv2 couvre déjà tous les moniteurs (sct.monitors) — inutile
        # d'empiler un second moteur de capture GDI (pyautogui/screeninfo).
        return _mss_cv2(path, confidence)
    if get_all_monitors():
        coords = _pyautogui_multimonitor(path, confidence)
        if coords:
            return coords
    return _pyautogui_single(path, confidence)


_template_cache: dict[str, object] = {}


def _reset_mss():
    global _mss_instance
    with _mss_lock:
        if _mss_instance is not None:
            try:
                _mss_instance.close()
            except Exception:
                pass
            _mss_instance = None


def _load_template(path) -> object | None:
    key = str(path)
    template = _template_cache.get(key)
    if template is None:
        img = _cv2.imread(key)
        if img is None:
            return None
        template = _cv2.cvtColor(img, _cv2.COLOR_BGR2GRAY)
        _template_cache[key] = template
    return template


def grab_frames() -> list | None:
    """Capture chaque moniteur une seule fois en niveaux de gris. None si mss+cv2 indisponible."""
    if not _mss or not _cv2 or not _np:
        return None
    sct = _get_mss()
    if sct is None:
        return None
    try:
        frames = []
        for monitor in sct.monitors[1:]:
            img = _np.array(sct.grab(monitor))
            frames.append((monitor, _cv2.cvtColor(img, _cv2.COLOR_BGRA2GRAY)))
        return frames
    except Exception:
        _reset_mss()
        return None


def match(frames, path, confidence: float = None) -> tuple[int, int] | None:
    """Cherche un gabarit dans des captures déjà faites ; centre du meilleur résultat."""
    if confidence is None:
        confidence = CONFIDENCE_THRESHOLD
    template = _load_template(path)
    if template is None:
        return None
    h, w = template.shape
    for monitor, gray in frames:
        result = _cv2.matchTemplate(gray, template, _cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = _cv2.minMaxLoc(result)
        if max_val >= confidence:
            return (int(monitor["left"] + max_loc[0] + w // 2),
                    int(monitor["top"] + max_loc[1] + h // 2))
    return None


def split_blocked(frames, blocked_path) -> tuple[list, bool]:
    """Écarte les moniteurs affichant une commande bloquée par le mode auto.
    Gabarit illisible : aucun moniteur n'est jugé sûr."""
    template = _load_template(blocked_path)
    if template is None:
        return [], False
    safe = []
    for monitor, gray in frames:
        result = _cv2.matchTemplate(gray, template, _cv2.TM_CCOEFF_NORMED)
        if _cv2.minMaxLoc(result)[1] < BLOCKED_THRESHOLD:
            safe.append((monitor, gray))
    return safe, len(safe) < len(frames)


def match_recommended(frames, recommended_path, submit_path, confidence: float = None,
                      max_above: int = 400) -> tuple[int, int] | None:
    """Option « (Recommandé) » d'une question en attente : la plus basse au-dessus d'un
    bouton de validation inactif. Les questions déjà répondues n'ont plus ce bouton."""
    if confidence is None:
        confidence = CONFIDENCE_THRESHOLD
    rec = _load_template(recommended_path)
    sub = _load_template(submit_path)
    if rec is None or sub is None:
        return None
    rh, rw = rec.shape
    for monitor, gray in frames:
        result = _cv2.matchTemplate(gray, sub, _cv2.TM_CCOEFF_NORMED)
        _, max_val, _, (sx, sy) = _cv2.minMaxLoc(result)
        if max_val < confidence:
            continue
        top = max(0, sy - max_above)
        x0 = max(0, sx - 50)
        x1 = min(gray.shape[1], sx + 800)
        region = gray[top:sy, x0:x1]
        if region.shape[0] < rh or region.shape[1] < rw:
            continue
        found = _cv2.matchTemplate(region, rec, _cv2.TM_CCOEFF_NORMED)
        ys, xs = _np.where(found >= RECOMMENDED_THRESHOLD)
        if len(ys) == 0:
            continue
        i = int(_np.argmax(ys))
        return (int(monitor["left"] + x0 + xs[i] + rw // 2),
                int(monitor["top"] + top + ys[i] + rh // 2))
    return None


def has_detector() -> bool:
    """TODO: description de has_detector."""
    return bool(_find_image_fn or _pyautogui)


def describe_detector() -> str:
    """TODO: description de describe_detector."""
    if _find_image_fn:
        return "outils.image_finder"
    if _pyautogui:
        return "pyautogui (fallback)"
    return "aucun"
