"""Boutons d'application et de retrait de la protection de périmètre."""

import customtkinter as ctk
from src.security.claude_md_protector import ClaudeMdProtector
from src.ui import theme


class ProtectionButton(ctk.CTkFrame):
    """Protéger / Retirer, avec ligne de résultat."""
    def __init__(self, master, project_path: str = "", **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._project_path = project_path
        self.grid_columnconfigure((0, 1), weight=1, uniform="protection")

        self._btn = theme.secondary_button(self, "🛡  Protéger", self._apply)
        self._btn.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        self._remove_btn = theme.secondary_button(
            self, "Retirer la protection", self._remove,
            text_color=theme.PALETTE["text_muted"])
        self._remove_btn.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        self._status = ctk.CTkLabel(
            self, text="Écrit dans .claude/CLAUDE.md : protège Claude Code, pas OpenCode.",
            font=theme.font(11), height=18, wraplength=420, justify="left",
            text_color=theme.PALETTE["text_muted"],
        )
        self._status.grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 0))

    def set_project_path(self, path: str):
        self._project_path = path

    def _apply(self):
        self._run("apply")

    def _remove(self):
        self._run("remove_protection")

    def _run(self, action: str):
        if not self._project_path:
            self._status.configure(text="⚠ Aucun dossier sélectionné.",
                                   text_color=theme.PALETTE["warning"])
            return
        ok, msg = getattr(ClaudeMdProtector(self._project_path), action)()
        color = theme.PALETTE["success"] if ok else theme.PALETTE["warning"]
        self._status.configure(text=msg, text_color=color)
