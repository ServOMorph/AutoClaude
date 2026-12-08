"""Bandeau d'avertissement."""

import customtkinter as ctk
from src.ui import theme


class WarningBanner(ctk.CTkFrame):
    """Message de prudence sur fond ambré."""
    def __init__(self, master, text: str, **kwargs):
        super().__init__(master, fg_color="#2A2113", corner_radius=10, **kwargs)
        ctk.CTkLabel(
            self, text=text, font=theme.font(12), text_color=theme.PALETTE["warning"],
            wraplength=410, justify="left",
        ).pack(anchor="w", padx=12, pady=8)
