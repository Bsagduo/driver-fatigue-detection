"""Uygulama teması — koyu, sade, profesyonel."""

COLORS = {
    "bg": "#0f1419",
    "panel": "#161d27",
    "card": "#1c2533",
    "border": "#2a3545",
    "text": "#e8eef7",
    "muted": "#8b9bb0",
    "accent": "#3dd6c6",
    "accent_dim": "#2a9d8f",
    "success": "#34d399",
    "warning": "#fbbf24",
    "danger": "#f87171",
    "info": "#38bdf8",
    "track": "#2a3344",
}


def score_color(score: float) -> str:
    if score >= 75:
        return COLORS["success"]
    if score >= 50:
        return COLORS["info"]
    if score >= 35:
        return COLORS["warning"]
    return COLORS["danger"]


def level_color(level: str) -> str:
    return {
        "high": COLORS["success"],
        "medium": COLORS["info"],
        "low": COLORS["warning"],
        "critical": COLORS["danger"],
    }.get(level, COLORS["muted"])


def fatigue_color(level: str) -> str:
    return {
        "normal": COLORS["success"],
        "warning": COLORS["warning"],
        "tired": "#fb923c",
        "critical": COLORS["danger"],
    }.get(level, COLORS["muted"])
