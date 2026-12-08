"""Pied de fenêtre : lien du dépôt et bouton Quitter."""

import webbrowser

import customtkinter as ctk
from src.config.constants import URL_GITHUB
from src.ui import theme


class Footer(ctk.CTkFrame):
    """Lien GitHub à gauche, Quitter à droite."""
    def __init__(self, master, on_quit: callable = None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        link = ctk.CTkLabel(
            self, text="Mises à jour sur GitHub ↗", cursor="hand2",
            font=theme.font(12), text_color=theme.PALETTE["primary"],
        )
        link.pack(side="left")
        link.bind("<Button-1>", lambda _: webbrowser.open(URL_GITHUB))

        theme.secondary_button(self, "Quitter", on_quit, width=100, height=32).pack(side="right")
