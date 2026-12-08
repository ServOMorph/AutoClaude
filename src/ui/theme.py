"""TODO: description du module."""

import customtkinter as ctk
from src.config.constants import (
    COLOR_BG, COLOR_BG_SECONDARY, COLOR_PRIMARY,
    COLOR_SUCCESS, COLOR_WARNING, COLOR_TEXT,
    COLOR_TEXT_MUTED, COLOR_BORDER, COLOR_SURFACE_HOVER, COLOR_DANGER,
)

_FONT_FAMILY_PREFERRED = "Space Grotesk"
_FONT_FAMILY_FALLBACK = "Segoe UI"


def _resolve_font_family() -> str:
    """TODO: description de _resolve_font_family."""
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()
    families = tk.font.families(root)
    root.destroy()
    return _FONT_FAMILY_PREFERRED if _FONT_FAMILY_PREFERRED in families else _FONT_FAMILY_FALLBACK


_font_family: str | None = None


def _font() -> str:
    """TODO: description de _font."""
    global _font_family
    if _font_family is None:
        try:
            _font_family = _resolve_font_family()
        except Exception:
            _font_family = _FONT_FAMILY_FALLBACK
    return _font_family


def apply():
    """TODO: description de apply."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")


def font(size: int, weight: str = "normal") -> ctk.CTkFont:
    """Police de l'application à la taille demandée."""
    return ctk.CTkFont(family=_font(), size=size, weight=weight)


def font_body() -> ctk.CTkFont:
    """Police de texte courant."""
    return font(12)


def secondary_button(master, text: str, command, **kwargs) -> ctk.CTkButton:
    """Bouton secondaire (contour discret), commun à tous les écrans."""
    options = {
        "font": font(13), "height": 36, "corner_radius": 10,
        "fg_color": PALETTE["bg_secondary"], "hover_color": PALETTE["hover"],
        "text_color": PALETTE["text"], "border_width": 1, "border_color": PALETTE["border"],
    }
    options.update(kwargs)
    return ctk.CTkButton(master, text=text, command=command, **options)


PALETTE = {
    "bg": COLOR_BG,
    "bg_secondary": COLOR_BG_SECONDARY,
    "hover": COLOR_SURFACE_HOVER,
    "primary": COLOR_PRIMARY,
    "success": COLOR_SUCCESS,
    "warning": COLOR_WARNING,
    "danger": COLOR_DANGER,
    "text": COLOR_TEXT,
    "text_muted": COLOR_TEXT_MUTED,
    "border": COLOR_BORDER,
}
