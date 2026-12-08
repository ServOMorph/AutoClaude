"""En-tête compact : logo, nom et version."""

import customtkinter as ctk
from PIL import Image
from src.config.constants import ASSET_LOGO_PNG, APP_NAME, VERSION
from src.ui import theme


class Header(ctk.CTkFrame):
    """Bandeau de titre."""
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        try:
            self._logo_img = ctk.CTkImage(Image.open(ASSET_LOGO_PNG), size=(44, 44))
            ctk.CTkLabel(self, image=self._logo_img, text="").pack(side="left", padx=(0, 12))
        except Exception:
            pass

        titles = ctk.CTkFrame(self, fg_color="transparent")
        titles.pack(side="left")
        ctk.CTkLabel(titles, text=APP_NAME, font=theme.font(24, "bold"), height=28,
                     text_color=theme.PALETTE["text"]).pack(anchor="w")
        ctk.CTkLabel(titles, text="Validation automatique des confirmations",
                     font=theme.font(12), height=16,
                     text_color=theme.PALETTE["text_muted"]).pack(anchor="w")

        ctk.CTkLabel(self, text=f"v{VERSION}", font=theme.font(11),
                     fg_color=theme.PALETTE["bg_secondary"], corner_radius=8, width=56,
                     text_color=theme.PALETTE["text_muted"]).pack(side="right")
