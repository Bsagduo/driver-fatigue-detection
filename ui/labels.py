"""Arayüz metinleri — uygulama dili Türkçe."""

from __future__ import annotations

APP_TITLE = "Dikkat & Yorgunluk Takibi"
WINDOW_TITLE = "Dikkat ve Yorgunluk Takip Sistemi"

# Kısayol ipuçları
HINT_QUIT = "Q  Çıkış"
HINT_RESET = "R  Sıfırla"

# Panel satır etiketleri
LABEL_SCORE = "Dikkat skoru"
LABEL_LEVEL = "Seviye"
LABEL_STATUS = "Durum"
LABEL_FACE = "Yüz"
LABEL_EAR = "EAR"
LABEL_EYES = "Gözler"
LABEL_CLOSED_DURATION = "Kapalı süre"
LABEL_FATIGUE = "Yorgunluk"
LABEL_PERCLOS = "PERCLOS"
LABEL_HEAD = "Kafa yönü"
LABEL_YAW_PITCH = "Yaw / Pitch"
LABEL_BLINKS = "Kırpma"
LABEL_ELAPSED = "Süre"

# Genel durumlar
FACE_PRESENT = "Algılandı"
FACE_ABSENT = "Yok"
EYES_OPEN = "Açık"
EYES_CLOSED = "Kapalı"

# Dikkat seviyesi
ATTENTION_LEVELS = {
    "high": "Yüksek",
    "medium": "Orta",
    "low": "Düşük",
    "critical": "Kritik",
}

# Dikkat durumu (reason)
ATTENTION_REASONS = {
    "face_not_detected": "Yüz algılanamadı",
    "fatigue": "Yorgunluk tespit edildi",
    "eyes_closed": "Gözler kapalı",
    "focused": "Odaklı",
    "looking_left": "Sola bakıyor",
    "looking_right": "Sağa bakıyor",
    "looking_up": "Yukarı bakıyor",
    "looking_down": "Aşağı bakıyor",
    "looking_focused": "Odaklı",
    "looking_unknown": "Bilinmiyor",
}

# Yorgunluk seviyesi
FATIGUE_LEVELS = {
    "normal": "Normal",
    "warning": "Uyarı",
    "tired": "Yorgun",
    "critical": "Kritik",
}

# Yorgunluk nedeni
FATIGUE_REASONS = {
    "normal": "Normal",
    "perclos_warning": "PERCLOS yükseldi",
    "high_perclos": "Yüksek PERCLOS",
    "eyes_closed_5s": "Gözler 5 sn kapalı",
    "face_not_detected": "Yüz yok",
}

# Kafa yönü
HEAD_DIRECTIONS = {
    "focused": "Odak",
    "left": "Sol",
    "right": "Sağ",
    "up": "Yukarı",
    "down": "Aşağı",
    "unknown": "Bilinmiyor",
}

ALARM_TEXT = "UYARI: Gözler 5 saniyedir kapalı!"
NO_FACE_BANNER = "Kameraya bakın — yüz algılanamadı"


def tr(mapping: dict, key: str, fallback: str | None = None) -> str:
    if key is None:
        return fallback or "—"
    return mapping.get(key, fallback if fallback is not None else str(key))
