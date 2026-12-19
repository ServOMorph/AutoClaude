"""TODO: description du module."""

import winsound
import gc
import queue
import customtkinter as ctk
from src.config.constants import APP_NAME, VERSION, WINDOW_WIDTH, WINDOW_HEIGHT, ASSET_LOGO_ICO, DEBUG_COMPTEUR
from src.config import settings
from src.core.autoclick_service import AutoclickService
from src.core.targets import TARGETS
from src.core import health_monitor
from src.core.logger import get_logger
from src.ui import theme
from src.ui.components.header import Header
from src.ui.components.warning_banner import WarningBanner
from src.ui.components.target_card import TargetCard
from src.ui.components.protection_button import ProtectionButton
from src.ui.components.footer import Footer
from src.ui.components.overlay_toggle import OverlayToggle
from src.core import click_stats
from src.ui.overlays.status_overlay import StatusOverlay
from src.ui.overlays.flash_indicator import FlashIndicator
from src.ui.dialogs.folder_picker import pick_folder
from src.ui.dialogs.analytics_window import AnalyticsWindow
from src.ui.dialogs.model_badge_picker import pick_model_badge_target
from src.ui.overlays.model_badge import ModelBadge
from src.core.window_tracker import list_vscode_windows

_OVERLAY_POSITION_KEYS = {"claude": "overlay", "opencode": "overlay_opencode"}


class AutoClaudeApp(ctk.CTk):
    """TODO: description de AutoClaudeApp."""
    def __init__(self):
        """TODO: description de __init__."""
        theme.apply()
        super().__init__()

        self._log = get_logger()
        self.report_callback_exception = self._on_tk_exception

        self.title(APP_NAME)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.resizable(False, False)
        self.configure(fg_color=theme.PALETTE["bg"])

        self.update_idletasks()
        x = (self.winfo_screenwidth() - WINDOW_WIDTH) // 2
        y = (self.winfo_screenheight() - WINDOW_HEIGHT) // 2
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}")

        try:
            self.iconbitmap(str(ASSET_LOGO_ICO))
        except Exception:
            pass

        self._services: dict[str, AutoclickService] = {}
        self._project_path: str = ""
        self._ui_queue: queue.Queue = queue.Queue()
        # Cibles activées depuis la fenêtre : leur indicateur reste affiché, actif ou non.
        self._pinned: set[str] = set()

        self._build_ui()
        self.bind("<Escape>", lambda _: self._stop_all())
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self._overlays: dict[str, StatusOverlay] = {}
        for index, (key, target) in enumerate(TARGETS.items()):
            self._overlays[key] = StatusOverlay(
                self,
                on_toggle=lambda k=key: self._toggle_target(k),
                short=target.short,
                position_key=_OVERLAY_POSITION_KEYS[key],
                stack_index=index,
                color=target.color,
            )
            self._refresh_click_ui(key)
        self._on_overlay_toggle(settings.get("overlay_enabled"))

        self._flash: FlashIndicator | None = None

        self._model_badges: list[ModelBadge] = []
        self._restore_model_badges()

        self._poll_ui_queue()
        self._schedule_gc()
        health_monitor.start()
        self._log.info("AutoClaude démarré (v%s)", VERSION)

    def _on_tk_exception(self, exc_type, exc_val, exc_tb):
        """Hook global Tk — log les exceptions silencieuses au lieu de crasher."""
        self._log.error(
            "Exception Tk non gérée : %s: %s",
            exc_type.__name__, exc_val, exc_info=(exc_type, exc_val, exc_tb),
        )

    def _build_ui(self):
        """Construit la fenêtre : automatisation, protection, outils."""
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=16)

        Footer(body, on_quit=self._on_close).pack(fill="x", side="bottom")
        Header(body).pack(fill="x", pady=(0, 12))
        WarningBanner(
            body,
            text="⚠ Les confirmations sont validées sans relecture : cela augmente "
                 "l'autonomie de l'assistant. À utiliser avec prudence.",
        ).pack(fill="x")

        self._section(body, "AUTOMATISATION")
        self._cards: dict[str, TargetCard] = {}
        for key, target in TARGETS.items():
            card = TargetCard(body, target, on_toggle=lambda k=key: self._toggle_from_window(k))
            card.pack(fill="x", pady=(0, 8))
            self._cards[key] = card

        options = ctk.CTkFrame(body, fg_color="transparent")
        options.pack(fill="x")
        OverlayToggle(options, on_change=self._on_overlay_toggle).pack(side="left")
        ctk.CTkLabel(options, text="ESC : tout désactiver", font=theme.font(11),
                     text_color=theme.PALETTE["text_muted"]).pack(side="right")

        self._section(body, "PROTECTION DU PROJET")
        theme.secondary_button(body, "📁  Choisir le dossier projet", self._pick_folder).pack(fill="x")
        self._folder_label = ctk.CTkLabel(
            body, text="Aucun dossier sélectionné", font=theme.font(12),
            text_color=theme.PALETTE["text_muted"], wraplength=420,
        )
        self._folder_label.pack(pady=2)
        self._protection_btn = ProtectionButton(body)
        self._protection_btn.pack(fill="x")

        self._section(body, "OUTILS")
        tools = ctk.CTkFrame(body, fg_color="transparent")
        tools.pack(fill="x")
        tools.grid_columnconfigure((0, 1), weight=1, uniform="tools")
        theme.secondary_button(tools, "📊  Statistiques", self._open_analytics).grid(
            row=0, column=0, sticky="ew", padx=(0, 4))
        theme.secondary_button(tools, "🏷️  Badge modèle", self._create_model_badge).grid(
            row=0, column=1, sticky="ew", padx=(4, 0))

    def _section(self, master, title: str):
        ctk.CTkLabel(master, text=title, font=theme.font(11, "bold"), height=16, anchor="w",
                     text_color=theme.PALETTE["text_muted"]).pack(fill="x", pady=(16, 6))

    def _poll_ui_queue(self):
        try:
            while True:
                fn = self._ui_queue.get_nowait()
                fn()
        except queue.Empty:
            pass
        self.after(100, self._poll_ui_queue)

    def _schedule_gc(self):
        """Collecte gc explicite dans le thread principal Tk (toutes les 60s).

        Le gc automatique est désactivé globalement (run.py) car il peut se
        déclencher dans un thread secondaire (ex. worker autoclick) : finaliser
        un objet Tk hors du thread principal corrompt l'état natif Tcl et cause
        un crash différé dans tk86t.dll. En centralisant la collecte ici, toutes
        les finalisations d'objets Tk se font dans le bon thread.
        """
        collected = gc.collect()
        if collected:
            self._log.info("gc.collect() (thread principal) : %d objets collectés", collected)
        self.after(60_000, self._schedule_gc)

    def _toggle_from_window(self, key: str):
        """Bouton de la fenêtre : désactiver ici retire aussi l'indicateur flottant."""
        if key in self._services:
            self._pinned.discard(key)
        self._toggle_target(key)

    def _toggle_target(self, key: str):
        """Bascule la surveillance (clic sur l'indicateur : celui-ci reste affiché)."""
        if key in self._services:
            self._stop_service(key)
        else:
            self._start_service(key)

    def _start_service(self, key: str):
        """Démarre la surveillance d'une cible."""
        target = TARGETS[key]
        if not target.image_path.exists():
            self._log.error("Capture introuvable pour %s : %s", key, target.image_path)
            self._cards[key].show_error(f"Capture manquante : {target.image_path.name}")
            return
        service = AutoclickService(
            image_path=str(target.image_path),
            interval=settings.get("interval"),
            auto_stop=settings.get("auto_stop"),
            source=key,
            question=target.question,
            blocked_path=target.blocked_path,
            extra_paths=target.extra_paths,
            on_blocked=lambda: self._ui_queue.put(lambda: self._alert_blocked(key)),
            on_click=self._on_autoclick,
            on_counted=lambda: self._ui_queue.put(lambda: self._refresh_click_ui(key)),
            on_stop=lambda: self._on_service_stopped(key, service),
        )
        self._services[key] = service
        self._pinned.add(key)
        service.start()
        self._set_active_ui(key, True)

    def _alert_blocked(self, key: str):
        """Signale une commande bloquée par le mode auto, à traiter à la main."""
        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        self._cards[key].show_error("Commande bloquée : à valider à la main")

    def _set_active_ui(self, key: str, active: bool):
        self._cards[key].set_active(active)
        self._overlays[key].set_active(active)
        self._sync_overlay(key)

    def _on_autoclick(self, x: int, y: int):
        self._ui_queue.put(lambda: self._flash_indicator(x, y))

    def _flash_indicator(self, x: int, y: int):
        """Cercle rouge temporaire à la position du clic — debug visuel.

        Réutilise une seule instance FlashIndicator pour éviter de créer/détruire
        un Toplevel à chaque clic (fuite de HWND sur sessions longues).
        """
        if not DEBUG_COMPTEUR:
            return
        if self._flash is None:
            self._flash = FlashIndicator(self)
        self._flash.flash(x, y)

    def _refresh_click_ui(self, key: str):
        total = click_stats.get_total(key)
        self._overlays[key].set_click_count(total)
        self._cards[key].set_click_count(total)

    def _stop_service(self, key: str):
        """Arrête la surveillance d'une cible."""
        service = self._services.pop(key, None)
        if service:
            service.stop()
        self._set_active_ui(key, False)

    def _stop_all(self):
        for key in list(self._services):
            self._stop_service(key)

    def _on_service_stopped(self, key: str, service: AutoclickService):
        """Appelé depuis le thread worker : tout passe par la file UI."""
        def apply():
            # Un ancien worker qui se termine ne doit pas éteindre le service relancé.
            if self._services.get(key) is service:
                self._stop_service(key)
        self._ui_queue.put(apply)

    def _on_overlay_toggle(self, enabled: bool):
        for key in self._overlays:
            self._sync_overlay(key)

    def _sync_overlay(self, key: str):
        """Indicateur visible si la cible a été activée depuis la fenêtre et l'option cochée."""
        self._overlays[key].set_visible(key in self._pinned and settings.get("overlay_enabled"))

    def _pick_folder(self):
        """TODO: description de _pick_folder."""
        path = pick_folder()
        if path:
            self._project_path = path
            self._folder_label.configure(text=path)
            self._protection_btn.set_project_path(path)

    def _open_analytics(self):
        """TODO: description de _open_analytics."""
        AnalyticsWindow(self, on_reset=self._refresh_click_ui)

    def _create_model_badge(self):
        """Ouvre le dialogue de sélection puis crée le badge modèle correspondant."""
        result = pick_model_badge_target(self)
        if not result:
            return
        hwnd, title, model = result
        self._add_model_badge(hwnd, title, model, rel_x=20, rel_y=20)
        self._save_model_badges()

    def _add_model_badge(self, hwnd: int, title: str, model: str, rel_x: int, rel_y: int):
        badge = ModelBadge(
            self,
            model=model,
            target_hwnd=hwnd,
            window_title=title,
            rel_x=rel_x,
            rel_y=rel_y,
            on_state_change=self._save_model_badges,
        )
        badge.on_remove = lambda b=badge: self._remove_model_badge(b)
        self._model_badges.append(badge)

    def _remove_model_badge(self, badge: ModelBadge):
        if badge in self._model_badges:
            self._model_badges.remove(badge)
        self._save_model_badges()

    def _save_model_badges(self):
        settings.set("model_badges", [b.get_state() for b in self._model_badges])

    def _restore_model_badges(self):
        saved = settings.get("model_badges")
        if not saved:
            return
        available = list_vscode_windows()
        for entry in saved:
            hwnd = next((h for h, t in available if t == entry.get("title")), None)
            if hwnd is None:
                continue
            self._add_model_badge(
                hwnd, entry.get("title"), entry.get("model", "Sonnet"),
                rel_x=entry.get("rel_x", 20), rel_y=entry.get("rel_y", 20),
            )

    def _on_close(self):
        """TODO: description de _on_close."""
        self._stop_all()
        health_monitor.stop()
        for overlay in self._overlays.values():
            try:
                overlay.destroy()
            except Exception:
                pass
        if self._flash is not None:
            try:
                self._flash.destroy()
            except Exception:
                pass
            self._flash = None
        for badge in list(self._model_badges):
            try:
                badge.destroy()
            except Exception:
                pass
        self._model_badges.clear()
        self._log.info("AutoClaude fermé")
        self.destroy()
