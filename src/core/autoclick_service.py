"""TODO: description du module."""

import time
import threading

from src.config.constants import COOLDOWN_DURATION, PRE_CLICK_DELAY, SUBMIT_THRESHOLD
from src.core import detector, clicker, click_stats
from src.core.listener import InputListener
from src.core.logger import get_logger

_MAX_RESTARTS = 3

# Partagé entre toutes les instances : une seule capture d'écran et un seul clic
# à la fois quand plusieurs cibles sont actives (GDI et souris ne se partagent pas).
_ACTION_LOCK = threading.Lock()


class AutoclickService:
    """TODO: description de AutoclickService."""
    def __init__(
        self,
        image_path: str,
        interval: float = 0.5,
        auto_stop: bool = False,
        on_click: callable = None,
        on_stop: callable = None,
        source: str = "claude",
        on_counted: callable = None,
        question=None,
        blocked_path=None,
        on_blocked: callable = None,
        extra_paths=(),
    ):
        """TODO: description de __init__."""
        self._image_path = image_path
        self._question = question
        self._blocked_path = blocked_path
        self._extra_paths = extra_paths
        self._on_blocked = on_blocked
        self._blocked = False
        self._interval = interval
        self._auto_stop = auto_stop
        self._on_click = on_click
        self._on_stop = on_stop
        self._source = source
        self._on_counted = on_counted
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._listener: InputListener | None = None
        self._log = get_logger()
        self._last_click_time = 0
        self._cooldown_duration = COOLDOWN_DURATION

    def start(self):
        """TODO: description de start."""
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._listener = InputListener(self._stop_event, self._auto_stop)
        self._listener.start()
        self._thread = threading.Thread(target=self._run_with_restart, daemon=True, name=f"AutoclickWorker-{self._source}")
        self._thread.start()
        self._log.info("AutoclickService %s démarré (image=%s, interval=%.2fs)",
                       self._source, self._image_path, self._interval)

    def stop(self):
        """TODO: description de stop."""
        self._stop_event.set()
        if self._listener:
            self._listener.stop()
        self._log.info("AutoclickService %s arrêté (signal envoyé)", self._source)

    def is_running(self) -> bool:
        """TODO: description de is_running."""
        return bool(self._thread and self._thread.is_alive())

    def _run_with_restart(self):
        """Wrapper qui relance _run jusqu'à _MAX_RESTARTS fois sur exception inattendue."""
        restarts = 0
        while not self._stop_event.is_set():
            try:
                self._run()
                break  # sortie propre
            except Exception as exc:
                restarts += 1
                self._log.error(
                    "Exception inattendue dans AutoclickService._run (tentative %d/%d) : %s",
                    restarts, _MAX_RESTARTS, exc, exc_info=True,
                )
                if restarts >= _MAX_RESTARTS:
                    self._log.error("Nombre max de redémarrages atteint — service arrêté définitivement")
                    break
                if not self._stop_event.is_set():
                    time.sleep(1)
        click_stats.flush_buffer()
        if self._listener:
            self._listener.stop()
        if self._on_stop:
            self._on_stop()

    def _run(self):
        """TODO: description de _run."""
        while not self._stop_event.is_set():
            # Vérifier le cooldown — ne pas re-détecter trop rapidement après un clic
            time_since_last_click = time.time() - self._last_click_time
            if time_since_last_click < self._cooldown_duration:
                time.sleep(self._interval)
                continue

            if self._scan_and_click():
                time.sleep(2.0)  # laisser le bouton disparaître + l'assistant traiter
            else:
                time.sleep(self._interval)

    def _scan_and_click(self) -> bool:
        """Cherche le bouton et clique dessus. Retourne True si un clic a eu lieu."""
        with _ACTION_LOCK:
            if self._stop_event.is_set():
                return False
            coords, is_question = self._detect()
            if not coords:
                return False
            x, y = coords
            if self._on_click:
                self._on_click(x, y)  # Afficher le cercle AVANT le clic pour debug
            time.sleep(PRE_CLICK_DELAY)  # Attendre que le bouton soit stable avant de cliquer
            if self._stop_event.is_set() or not clicker.click_and_return(x, y):
                return False
            if is_question and not self._submit_question():
                self._last_click_time = time.time()
                return False
        self._last_click_time = time.time()
        click_stats.increment(self._source)
        if self._on_counted:
            self._on_counted()
        return True

    def _detect(self) -> tuple[tuple[int, int] | None, bool]:
        """Bouton de confirmation, sinon option recommandée d'une question en attente."""
        if not self._question and not self._blocked_path:
            return detector.locate(self._image_path), False
        frames = detector.grab_frames()
        if frames is None:
            # Sans capture, la garde est impossible : ne rien cliquer.
            if self._blocked_path:
                return None, False
            return detector.locate(self._image_path), False
        if self._blocked_path:
            frames = self._guard(frames)
        coords = detector.match(frames, self._image_path)
        for path in self._extra_paths:
            coords = coords or detector.match(frames, path)
        if coords or not self._question:
            return coords, False
        coords = detector.match_recommended(
            frames, self._question.recommended, self._question.submit_inactive)
        return coords, coords is not None

    def _guard(self, frames):
        """Retire les écrans bloqués par le mode auto et alerte à leur apparition."""
        safe, blocked = detector.split_blocked(frames, self._blocked_path)
        if blocked and not self._blocked:
            self._log.warning("Commande bloquée par le mode auto : aucun clic sur cet écran")
            if self._on_blocked:
                self._on_blocked()
        self._blocked = blocked
        return safe

    def _submit_question(self) -> bool:
        """Valide la question après sélection de l'option recommandée."""
        for _ in range(12):
            time.sleep(0.5)
            if self._stop_event.is_set():
                return False
            coords = detector.locate(str(self._question.submit_active), SUBMIT_THRESHOLD)
            if coords:
                return clicker.click_and_return(*coords)
        self._log.warning("Option recommandée cliquée mais bouton de validation introuvable")
        return False
