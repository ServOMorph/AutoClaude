"""TODO: description du module."""

import io
import customtkinter as ctk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from src.core import click_stats
from src.core.targets import TARGETS
from src.ui import theme

_WINDOWS = {
    "Aujourd'hui": "today",
    "7 jours":     "7d",
    "30 jours":    "30d",
    "12 mois":     "12m",
    "Tout":        "all",
}

_W, _H = 640, 300

_TABS = {t.label: key for key, t in TARGETS.items()}


class AnalyticsWindow(ctk.CTkToplevel):
    """TODO: description de AnalyticsWindow."""
    def __init__(self, master, on_reset: callable = None, **kwargs):
        """Un onglet par cible ; on_reset(source) est appelé après une remise à zéro."""
        super().__init__(master, **kwargs)
        self._on_reset = on_reset
        self._source = next(iter(TARGETS))
        self._reset_armed = False
        self.withdraw()
        self.title("Analyses — Clics AutoClaude")
        self.geometry("720x600")
        self.resizable(False, False)
        self.configure(fg_color=theme.PALETTE["bg"])
        self._current_window = "today"
        self._ctk_img = None
        self._img_label = None
        self._stat_labels: dict[str, ctk.CTkLabel] = {}
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(100, self._show)

    def _show(self):
        """TODO: description de _show."""
        self.deiconify()
        self.lift()
        self.focus_force()
        self.grab_set()
        self._draw(self._current_window)

    def _build_ui(self):
        """TODO: description de _build_ui."""
        ctk.CTkLabel(
            self,
            text="Analyse des clics",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=theme.PALETTE["text"],
        ).pack(pady=(16, 8))

        self._tabs = ctk.CTkSegmentedButton(
            self,
            values=list(_TABS),
            command=self._on_source_change,
            font=theme.font(15, "bold"),
            height=36,
            fg_color=theme.PALETTE["bg_secondary"],
            selected_color=TARGETS[self._source].color,
            selected_hover_color=TARGETS[self._source].color,
            unselected_color=theme.PALETTE["bg_secondary"],
            unselected_hover_color=theme.PALETTE["hover"],
            text_color=theme.PALETTE["text"],
        )
        self._tabs.pack(pady=(0, 10))
        self._tabs.set(TARGETS[self._source].label)

        seg = ctk.CTkSegmentedButton(
            self,
            values=list(_WINDOWS.keys()),
            command=self._on_window_change,
            font=ctk.CTkFont(family="Segoe UI", size=15),
            fg_color=theme.PALETTE["bg_secondary"],
            selected_color=theme.PALETTE["hover"],
            selected_hover_color=theme.PALETTE["hover"],
            unselected_color=theme.PALETTE["bg_secondary"],
            unselected_hover_color=theme.PALETTE["border"],
            text_color=theme.PALETTE["text"],
        )
        seg.pack(pady=(0, 10))
        seg.set("Aujourd'hui")

        # Graphique
        chart_frame = ctk.CTkFrame(self, fg_color=theme.PALETTE["bg_secondary"], corner_radius=10)
        chart_frame.pack(fill="x", padx=20, pady=(0, 8))

        self._img_label = ctk.CTkLabel(chart_frame, text="Chargement…", text_color=theme.PALETTE["text_muted"])
        self._img_label.pack(fill="both", expand=True, padx=8, pady=8)

        # Bandeau de stats
        stats_frame = ctk.CTkFrame(self, fg_color=theme.PALETTE["bg_secondary"], corner_radius=10)
        stats_frame.pack(fill="x", padx=20, pady=(0, 16))

        stat_defs = [
            ("total",              "Total",         "—"),
            ("avg_per_active_day", "Moy/jour actif","—"),
            ("record",             "Record",        "—"),
            ("active_days",        "Jours actifs",  "—"),
        ]

        for key, label_text, default in stat_defs:
            col = ctk.CTkFrame(stats_frame, fg_color="transparent")
            col.pack(side="left", expand=True, fill="both", padx=4, pady=10)

            ctk.CTkLabel(
                col,
                text=label_text,
                font=ctk.CTkFont(family="Segoe UI", size=11),
                text_color=theme.PALETTE["text_muted"],
            ).pack()

            val_lbl = ctk.CTkLabel(
                col,
                text=default,
                font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
                text_color=theme.PALETTE["text"],
            )
            val_lbl.pack()
            self._stat_labels[key] = val_lbl

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", padx=20, pady=(0, 16))
        self._reset_btn = theme.secondary_button(
            actions, "", self._on_reset_click, width=260)
        self._reset_btn.pack(side="left")
        theme.secondary_button(actions, "Fermer", self._on_close, width=120).pack(side="right")
        self._disarm_reset()

    def _on_window_change(self, label: str):
        """TODO: description de _on_window_change."""
        self._current_window = _WINDOWS[label]
        self._draw(self._current_window)

    def _on_source_change(self, label: str):
        self._source = _TABS[label]
        color = TARGETS[self._source].color
        self._tabs.configure(selected_color=color, selected_hover_color=color)
        self._disarm_reset()
        self._draw(self._current_window)

    def _disarm_reset(self):
        self._reset_armed = False
        self._reset_btn.configure(
            text=f"Remettre {TARGETS[self._source].label} à zéro",
            text_color=theme.PALETTE["text_muted"])

    def _on_reset_click(self):
        """Premier clic : demande confirmation. Second clic : efface l'onglet courant."""
        if not self._reset_armed:
            self._reset_armed = True
            self._reset_btn.configure(text="Cliquer à nouveau pour effacer",
                                      text_color=theme.PALETTE["danger"])
            return
        click_stats.reset(self._source)
        self._disarm_reset()
        self._draw(self._current_window)
        if self._on_reset:
            self._on_reset(self._source)

    def _draw(self, window: str):
        """TODO: description de _draw."""
        if self._img_label is None:
            return

        data, stats = click_stats.aggregate_windowed(window, self._source)
        labels = [d[0] for d in data]
        values = [d[1] for d in data]

        bg      = theme.PALETTE["bg_secondary"]
        primary = TARGETS[self._source].color
        text_c  = theme.PALETTE["text"]
        muted   = theme.PALETTE["text_muted"]

        max_val = max(values) if values else 1
        colors = [primary if v == max_val and v > 0 else primary + "99" for v in values]

        dpi = 100
        fig, ax = plt.subplots(figsize=(_W / dpi, _H / dpi), dpi=dpi, facecolor=bg)
        ax.set_facecolor(bg)

        if any(v > 0 for v in values):
            ax.bar(range(len(labels)), values, color=colors, width=0.6, zorder=2)
            if window == "30d":
                # 30 étiquettes dd/mm sur 640px = illisible — n'afficher qu'une sur 5
                step = 5
                visible_ticks = list(range(0, len(labels), step))
                ax.set_xticks(visible_ticks)
                ax.set_xticklabels(
                    [labels[i] for i in visible_ticks],
                    rotation=0, ha="center", fontsize=8,
                )
            else:
                ax.set_xticks(range(len(labels)))
                rotation = 30 if len(labels) > 10 else 0
                ax.set_xticklabels(labels, rotation=rotation, ha="right" if rotation else "center", fontsize=8)
            for i, v in enumerate(values):
                if v > 0:
                    ax.text(i, v + max_val * 0.01, str(v), ha="center", va="bottom",
                            color=text_c, fontsize=8)
        else:
            ax.text(0.5, 0.5, "Aucune donnée pour cette période",
                    ha="center", va="center", transform=ax.transAxes,
                    color=muted, fontsize=13)
            ax.set_xticks([])

        ax.tick_params(colors=muted, labelsize=8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(muted)
        ax.spines["bottom"].set_color(muted)
        ax.set_ylabel("Clics", color=muted, fontsize=10)
        ax.grid(axis="y", color=muted, alpha=0.2, zorder=1)
        fig.tight_layout(pad=1.5)

        buf = io.BytesIO()
        fig.savefig(buf, format="png", facecolor=bg)
        plt.close(fig)
        buf.seek(0)
        pil_img = Image.open(buf).copy()
        buf.close()

        self._ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(_W, _H))
        self._img_label.configure(image=self._ctk_img, text="")

        # Mise à jour bandeau stats
        avg = stats["avg_per_active_day"]
        self._stat_labels["total"].configure(text=str(stats["total"]))
        self._stat_labels["avg_per_active_day"].configure(text=f"{avg:.1f}")
        self._stat_labels["record"].configure(text=str(stats["record"]))
        self._stat_labels["active_days"].configure(text=str(stats["active_days"]))

    def _on_close(self):
        """Fermeture propre : libérer la figure courante et détruire la fenêtre."""
        plt.close("all")
        self._ctk_img = None
        if self._img_label:
            self._img_label.configure(image=None)
            self._img_label = None
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()
