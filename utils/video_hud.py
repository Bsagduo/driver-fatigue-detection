"""Kamera görüntüsü üzerindeki hafif HUD — yalnızca OpenCV (hızlı)."""

from __future__ import annotations

import cv2


def draw_video_hud(
    frame,
    *,
    score: float,
    status_text: str,
    alarm: bool,
    no_face: bool,
    crowd_stats: tuple[int, int, int] | None = None,
):
    out = frame
    h, w = out.shape[:2]
    color = _score_bgr(score)

    cv2.rectangle(out, (12, 12), (128, 54), (20, 24, 32), -1)
    cv2.putText(out, f"{score:4.1f}", (22, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.85, color, 2, cv2.LINE_AA)

    safe = _safe_text(status_text)[:28]
    tw = 18 + 11 * max(len(safe), 1)
    cv2.rectangle(out, (138, 12), (138 + tw, 54), (20, 24, 32), -1)
    cv2.putText(out, safe, (148, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (230, 236, 245), 1, cv2.LINE_AA)

    if crowd_stats is not None:
        people_count, fatigue_count, max_faces = crowd_stats
        text = f"People {people_count}/{max_faces}  Fatigue {fatigue_count}"
        cv2.rectangle(out, (12, 64), (12 + 18 + 10 * len(text), 96), (20, 24, 32), -1)
        cv2.putText(out, text, (22, 86), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (230, 236, 245), 1, cv2.LINE_AA)

    if alarm:
        cv2.rectangle(out, (12, h - 58), (w - 12, h - 12), (40, 40, 200), -1)
        cv2.putText(out, "ALERT", (28, h - 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
    elif no_face:
        cv2.rectangle(out, (12, h - 52), (w - 12, h - 12), (40, 50, 70), -1)

    return out


def _score_bgr(score: float):
    if score >= 75:
        return (153, 211, 52)
    if score >= 50:
        return (248, 189, 56)
    if score >= 35:
        return (36, 191, 251)
    return (113, 113, 248)


def _safe_text(text: str) -> str:
    try:
        return text.encode("ascii", "ignore").decode("ascii") or "..."
    except Exception:
        return "..."
