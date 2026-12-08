"""Carte d'une cible : état, compteur de clics et bouton d'activation."""

import customtkinter as ctk

from src.core.targets import Target
from src.ui import theme


def format_count(total: int) -> str:
    """Formate un compteur de clics, milliers séparés par une espace."""
    return f"{total:,} clic{'s' if total > 1 else ''}".replace(",", " ")


class TargetCard(ctk.CTkFrame):
    """Affichage seul : l'état réel est piloté par l'application via set_active()."""

    def __init__(self, master, target: Target, on_toggle: callable, **kwargs):
        super().__init__(
            master, fg_color=theme.PALETTE["bg_secondary"], corner_radius=14,
            border_width=1, border_color=theme.PALETTE["border"], **kwargs,
        )
        self._target = target
        self._active = False
        self._count = 0
        self.grid_columnconfigure(1, weight=1)

        self._dot = ctk.CTkLabel(self, text="●", font=theme.font(20),
                                 text_color=theme.PALETTE["text_muted"])
        self._dot.grid(row=0, column=0, rowspan=2, padx=(16, 10), pady=12)

        ctk.CTkLabel(self, text=target.label, font=theme.font(17, "bold"),
                     text_color=target.color, anchor="w").grid(
            row=0, column=1, sticky="sw", pady=(10, 0))

        self._status = ctk.CTkLabel(self, text="", font=theme.font(12), anchor="w",
                                    text_color=theme.PALETTE["text_muted"])
        self._status.grid(row=1, column=1, sticky="nw", pady=(0, 10))

        self._btn = ctk.CTkButton(
            self, text="", command=on_toggle, font=theme.font(14, "bold"),
            width=120, height=38, corner_radius=19, border_width=1,
        )
        self._btn.grid(row=0, column=2, rowspan=2, padx=16)
        self._render()

    def _render(self):
        state = "Actif" if self._active else "Inactif"
        self._status.configure(text=f"{state} · {format_count(self._count)}")
        self._dot.configure(
            text_color=theme.PALETTE["success"] if self._active else theme.PALETTE["text_muted"])
        self.configure(
            border_color=self._target.color if self._active else theme.PALETTE["border"])
        if self._active:
            self._btn.configure(
                text="Désactiver", fg_color="transparent", hover_color=theme.PALETTE["hover"],
                text_color=theme.PALETTE["danger"], border_color=theme.PALETTE["danger"])
        else:
            self._btn.configure(
                text="Activer", fg_color=self._target.color, hover_color=theme.PALETTE["hover"],
                text_color="#ffffff", border_color=self._target.color)

    def set_active(self, state: bool):
        self._active = state
        self._render()

    def set_click_count(self, count: int):
        self._count = count
        self._render()

    def is_active(self) -> bool:
        return self._active

    def show_error(self, message: str):
        self._status.configure(text=message)
