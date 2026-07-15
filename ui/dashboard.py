"""Modern kamera üstü arayüz — PIL ile Türkçe metin desteği."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ui import labels as L


@dataclass(frozen=True)
class Theme:
    panel_bg: tuple = (18, 22, 32, 230)
    panel_border: tuple = (70, 90, 120, 255)
    card_bg: tuple = (30, 36, 50, 220)
    text_primary: tuple = (245, 248, 252, 255)
    text_muted: tuple = (150, 162, 180, 255)
    accent: tuple = (56, 189, 248, 255)
    success: tuple = (52, 211, 153, 255)
    warning: tuple = (251, 191, 36, 255)
    danger: tuple = (248, 113, 113, 255)
    bar_track: tuple = (45, 52, 68, 255)


class DashboardOverlay:
    def __init__(self, panel_width: int = 360):
        self.panel_width = panel_width
        self.theme = Theme()
        self._font_title = self._load_font(28)
        self._font_score = self._load_font(42)
        self._font_label = self._load_font(15)
        self._font_value = self._load_font(16)
        self._font_small = self._load_font(13)
        self._font_alarm = self._load_font(18)

    @staticmethod
    def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        windir = os.environ.get("WINDIR", r"C:\Windows")
        candidates = [
            Path(windir) / "Fonts" / "segoeui.ttf",
            Path(windir) / "Fonts" / "SegoeUI.ttf",
            Path(windir) / "Fonts" / "calibri.ttf",
            Path(windir) / "Fonts" / "arial.ttf",
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
        ]
        for path in candidates:
            if path.exists():
                try:
                    return ImageFont.truetype(str(path), size)
                except OSError:
                    continue
        return ImageFont.load_default()

    def draw(
        self,
        frame,
        attention,
        eye_metrics,
        head_pose,
        blink_count: int,
        elapsed: float,
        face_detected: bool,
        drowsy_alarm: bool,
    ):
        height, width = frame.shape[:2]
        base = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).convert("RGBA")
        overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        t = self.theme

        # Sol panel
        draw.rounded_rectangle(
            (12, 12, self.panel_width, height - 12),
            radius=18,
            fill=t.panel_bg,
            outline=t.panel_border,
            width=1,
        )

        # Başlık
        draw.text((32, 28), L.APP_TITLE, font=self._font_title, fill=t.text_primary)
        draw.text((32, 64), "Gerçek zamanlı göz ve kafa analizi", font=self._font_small, fill=t.text_muted)

        # Skor kartı
        score = float(attention.score)
        score_color = self._score_rgba(score)
        card_top, card_bottom = 92, 210
        draw.rounded_rectangle(
            (28, card_top, self.panel_width - 16, card_bottom),
            radius=14,
            fill=t.card_bg,
        )
        draw.text((44, 104), L.LABEL_SCORE, font=self._font_small, fill=t.text_muted)
        draw.text((44, 122), f"{score:5.1f}", font=self._font_score, fill=score_color)

        # Progress bar
        bar_x1, bar_y1, bar_x2, bar_y2 = 44, 178, self.panel_width - 32, 192
        draw.rounded_rectangle((bar_x1, bar_y1, bar_x2, bar_y2), radius=7, fill=t.bar_track)
        fill_w = int((bar_x2 - bar_x1) * max(0.0, min(1.0, score / 100.0)))
        if fill_w > 8:
            draw.rounded_rectangle((bar_x1, bar_y1, bar_x1 + fill_w, bar_y2), radius=7, fill=score_color)

        # Durum rozetleri
        level_tr = L.tr(L.ATTENTION_LEVELS, attention.level)
        fatigue_tr = L.tr(L.FATIGUE_LEVELS, eye_metrics.fatigue_level)
        self._badge(draw, 28, 224, f"Seviye · {level_tr}", self._level_rgba(attention.level))
        self._badge(draw, 28, 262, f"Yorgunluk · {fatigue_tr}", self._fatigue_rgba(eye_metrics.fatigue_level))

        # Metrik satırları
        rows = [
            (L.LABEL_STATUS, L.tr(L.ATTENTION_REASONS, attention.reason)),
            (L.LABEL_FACE, L.FACE_PRESENT if face_detected else L.FACE_ABSENT),
            (L.LABEL_EYES, L.EYES_CLOSED if eye_metrics.eyes_closed else L.EYES_OPEN),
            (L.LABEL_CLOSED_DURATION, f"{eye_metrics.closed_duration:.2f} sn"),
            (L.LABEL_EAR, f"{eye_metrics.ear:.3f}"),
            (L.LABEL_PERCLOS, f"{eye_metrics.perclos * 100:.1f}%"),
            (L.LABEL_HEAD, L.tr(L.HEAD_DIRECTIONS, head_pose.direction)),
            (L.LABEL_YAW_PITCH, f"{head_pose.yaw:.1f}° / {head_pose.pitch:.1f}°"),
            (L.LABEL_BLINKS, str(blink_count)),
            (L.LABEL_ELAPSED, self._format_elapsed(elapsed)),
        ]

        y = 314
        for label, value in rows:
            draw.text((36, y), label, font=self._font_label, fill=t.text_muted)
            draw.text((170, y), value, font=self._font_value, fill=t.text_primary)
            y += 28

        # Alt kısayollar
        draw.text((36, height - 48), f"{L.HINT_QUIT}    {L.HINT_RESET}", font=self._font_small, fill=t.text_muted)

        # Alarm bandı
        if drowsy_alarm:
            self._alarm_banner(draw, width, height, L.ALARM_TEXT)
        elif not face_detected:
            self._soft_banner(draw, width, height, L.NO_FACE_BANNER)

        composed = Image.alpha_composite(base, overlay)
        return cv2.cvtColor(np.array(composed.convert("RGB")), cv2.COLOR_RGB2BGR)

    def _badge(self, draw: ImageDraw.ImageDraw, x: int, y: int, text: str, color: tuple):
        padding_x, padding_y = 14, 8
        bbox = draw.textbbox((0, 0), text, font=self._font_small)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        w = tw + padding_x * 2
        h = th + padding_y * 2
        # Hafif renkli arka plan
        soft = (color[0], color[1], color[2], 55)
        draw.rounded_rectangle((x, y, x + w, y + h), radius=10, fill=soft, outline=color, width=1)
        draw.text((x + padding_x, y + padding_y - 1), text, font=self._font_small, fill=color)

    def _alarm_banner(self, draw: ImageDraw.ImageDraw, width: int, height: int, text: str):
        margin = 16
        top = height - 78
        draw.rounded_rectangle(
            (self.panel_width + margin, top, width - margin, height - margin),
            radius=14,
            fill=(180, 40, 50, 230),
        )
        draw.text(
            (self.panel_width + margin + 20, top + 18),
            text,
            font=self._font_alarm,
            fill=(255, 255, 255, 255),
        )

    def _soft_banner(self, draw: ImageDraw.ImageDraw, width: int, height: int, text: str):
        margin = 16
        top = height - 70
        draw.rounded_rectangle(
            (self.panel_width + margin, top, width - margin, height - margin),
            radius=14,
            fill=(40, 50, 70, 210),
        )
        draw.text(
            (self.panel_width + margin + 20, top + 16),
            text,
            font=self._font_small,
            fill=self.theme.text_primary,
        )

    @staticmethod
    def _format_elapsed(elapsed: float) -> str:
        total = int(elapsed)
        minutes, seconds = divmod(total, 60)
        return f"{minutes:02d}:{seconds:02d}"

    @staticmethod
    def _score_rgba(score: float) -> tuple:
        if score >= 75:
            return (52, 211, 153, 255)
        if score >= 50:
            return (56, 189, 248, 255)
        if score >= 35:
            return (251, 191, 36, 255)
        return (248, 113, 113, 255)

    @staticmethod
    def _level_rgba(level: str) -> tuple:
        return {
            "high": (52, 211, 153, 255),
            "medium": (56, 189, 248, 255),
            "low": (251, 191, 36, 255),
            "critical": (248, 113, 113, 255),
        }.get(level, (150, 162, 180, 255))

    @staticmethod
    def _fatigue_rgba(level: str) -> tuple:
        return {
            "normal": (52, 211, 153, 255),
            "warning": (251, 191, 36, 255),
            "tired": (251, 146, 60, 255),
            "critical": (248, 113, 113, 255),
        }.get(level, (150, 162, 180, 255))
