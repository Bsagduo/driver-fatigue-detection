"""Yeniden kullanılabilir arayüz bileşenleri."""

from __future__ import annotations

import customtkinter as ctk

from ui.theme import COLORS


class MetricCard(ctk.CTkFrame):
    def __init__(self, master, label: str, value: str = "—", **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
            **kwargs,
        )
        self.label_var = ctk.StringVar(value=label)
        self.value_var = ctk.StringVar(value=value)

        ctk.CTkLabel(
            self,
            textvariable=self.label_var,
            text_color=COLORS["muted"],
            font=ctk.CTkFont(family="Segoe UI", size=12),
            anchor="w",
        ).pack(fill="x", padx=14, pady=(12, 0))

        self.value_label = ctk.CTkLabel(
            self,
            textvariable=self.value_var,
            text_color=COLORS["text"],
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            anchor="w",
        )
        self.value_label.pack(fill="x", padx=14, pady=(4, 12))

    def set(self, label: str | None = None, value: str | None = None, color: str | None = None) -> None:
        if label is not None:
            self.label_var.set(label)
        if value is not None:
            self.value_var.set(value)
        if color is not None:
            self.value_label.configure(text_color=color)


class StatusChip(ctk.CTkLabel):
    def __init__(self, master, text: str = "", **kwargs):
        super().__init__(
            master,
            text=text,
            corner_radius=999,
            fg_color=COLORS["card"],
            text_color=COLORS["text"],
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            padx=12,
            pady=6,
            **kwargs,
        )

    def set_state(self, text: str, color: str) -> None:
        self.configure(text=text, text_color=color, fg_color=COLORS["card"])


class PersonRow(ctk.CTkFrame):
    """Kalabalık modunda kişi satırı."""

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["card"],
            corner_radius=10,
            border_width=1,
            border_color=COLORS["border"],
            **kwargs,
        )
        self.title_var = ctk.StringVar(value="—")
        self.detail_var = ctk.StringVar(value="—")
        ctk.CTkLabel(
            self,
            textvariable=self.title_var,
            text_color=COLORS["text"],
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            anchor="w",
        ).pack(fill="x", padx=10, pady=(8, 0))
        self.detail = ctk.CTkLabel(
            self,
            textvariable=self.detail_var,
            text_color=COLORS["muted"],
            font=ctk.CTkFont(family="Segoe UI", size=11),
            anchor="w",
        )
        self.detail.pack(fill="x", padx=10, pady=(2, 8))

    def set_person(self, title: str, detail: str, color: str) -> None:
        self.title_var.set(title)
        self.detail_var.set(detail)
        self.detail.configure(text_color=color)


class Sparkline(ctk.CTkCanvas):
    """Basit skor eğilim çizgisi."""

    def __init__(self, master, width=320, height=72, **kwargs):
        super().__init__(
            master,
            width=width,
            height=height,
            bg=COLORS["card"],
            highlightthickness=0,
            **kwargs,
        )
        # Not: Tkinter widget yolu `self._w` kullanır; onu ezmeyin.
        self._chart_w = width
        self._chart_h = height

    def update_data(self, values: list[float], color: str = COLORS["accent"]) -> None:
        self.delete("all")
        if len(values) < 2:
            self.create_text(
                self._chart_w // 2,
                self._chart_h // 2,
                text="—",
                fill=COLORS["muted"],
                font=("Segoe UI", 12),
            )
            return

        pad = 8
        usable_w = self._chart_w - pad * 2
        usable_h = self._chart_h - pad * 2
        n = len(values)
        points = []
        for i, v in enumerate(values):
            x = pad + (i / (n - 1)) * usable_w
            y = pad + (1 - max(0.0, min(1.0, v / 100.0))) * usable_h
            points.extend([x, y])

        # Eşik çizgisi (35)
        y_alarm = pad + (1 - 0.35) * usable_h
        self.create_line(pad, y_alarm, self._chart_w - pad, y_alarm, fill="#3a4458", dash=(3, 3))
        self.create_line(*points, fill=color, width=2, smooth=True)
