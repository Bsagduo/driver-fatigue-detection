"""Oturum bitince özet penceresi."""

from __future__ import annotations

from pathlib import Path

import customtkinter as ctk
from PIL import Image

from ui.i18n import I18n
from ui.theme import COLORS


def format_duration(seconds: float) -> str:
    total = int(seconds)
    m, s = divmod(total, 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


class SummaryDialog(ctk.CTkToplevel):
    def __init__(self, master, i18n: I18n, summary: dict):
        super().__init__(master)
        self.i18n = i18n
        self.title(i18n.t("summary_title"))
        self.geometry("720x640")
        self.configure(fg_color=COLORS["bg"])
        self.transient(master)
        self.grab_set()

        ctk.CTkLabel(
            self,
            text=i18n.t("summary_title"),
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=COLORS["text"],
        ).pack(anchor="w", padx=28, pady=(24, 8))

        if not summary.get("sample_count"):
            ctk.CTkLabel(
                self,
                text=i18n.t("summary_empty"),
                text_color=COLORS["muted"],
            ).pack(padx=28, pady=20)
        else:
            grid = ctk.CTkFrame(self, fg_color="transparent")
            grid.pack(fill="x", padx=28, pady=8)
            items = [
                (i18n.t("summary_duration"), format_duration(summary["duration"])),
                (i18n.t("summary_avg"), f"{summary['avg_score']:.1f}"),
                (i18n.t("summary_min"), f"{summary['min_score']:.1f}"),
                (i18n.t("summary_max"), f"{summary['max_score']:.1f}"),
                (i18n.t("summary_blinks"), str(summary["blink_count"])),
                (i18n.t("summary_fatigue"), str(summary["fatigue_events"])),
                (i18n.t("summary_face"), f"{summary['face_detection_ratio'] * 100:.0f}%"),
                (i18n.t("summary_perclos"), f"{summary['avg_perclos'] * 100:.1f}%"),
            ]
            for i, (label, value) in enumerate(items):
                card = ctk.CTkFrame(
                    grid,
                    fg_color=COLORS["card"],
                    corner_radius=10,
                    border_width=1,
                    border_color=COLORS["border"],
                )
                card.grid(row=i // 4, column=i % 4, padx=6, pady=6, sticky="nsew")
                ctk.CTkLabel(card, text=label, text_color=COLORS["muted"], font=ctk.CTkFont(size=11)).pack(
                    padx=10, pady=(10, 0), anchor="w"
                )
                ctk.CTkLabel(
                    card,
                    text=value,
                    text_color=COLORS["text"],
                    font=ctk.CTkFont(size=18, weight="bold"),
                ).pack(padx=10, pady=(2, 10), anchor="w")
            for c in range(4):
                grid.grid_columnconfigure(c, weight=1)

            graph_path = summary.get("graph_path")
            if graph_path and Path(graph_path).exists():
                ctk.CTkLabel(
                    self,
                    text=i18n.t("trend"),
                    text_color=COLORS["muted"],
                    font=ctk.CTkFont(size=12),
                ).pack(anchor="w", padx=28, pady=(12, 4))
                img = Image.open(graph_path)
                img.thumbnail((640, 260))
                self._graph = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
                ctk.CTkLabel(self, image=self._graph, text="").pack(padx=28, pady=4)

            paths = []
            if summary.get("csv_path"):
                paths.append(str(summary["csv_path"]))
            if summary.get("graph_path"):
                paths.append(str(summary["graph_path"]))
            if paths:
                ctk.CTkLabel(
                    self,
                    text=i18n.t("summary_saved"),
                    text_color=COLORS["muted"],
                ).pack(anchor="w", padx=28, pady=(10, 2))
                ctk.CTkLabel(
                    self,
                    text="\n".join(paths),
                    text_color=COLORS["accent"],
                    justify="left",
                    font=ctk.CTkFont(size=11),
                ).pack(anchor="w", padx=28)

        ctk.CTkButton(
            self,
            text=i18n.t("btn_close_summary"),
            command=self.destroy,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_dim"],
            text_color="#0b1218",
            font=ctk.CTkFont(family="Segoe UI", weight="bold"),
            height=40,
            corner_radius=10,
        ).pack(pady=20, padx=28, fill="x")
