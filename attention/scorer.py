from dataclasses import dataclass


@dataclass
class AttentionState:
    score: float
    level: str
    reason: str


class AttentionScorer:
    """Dikkat skoru — kısa bakış kaymaları ve kırpma skoru düşürmez."""

    def __init__(self, initial_score=80.0):
        self.score = initial_score
        self._away_seconds = 0.0
        self._closed_penalty_seconds = 0.0

    def update(self, eye_metrics, head_pose, face_detected, delta_time):
        looking_down = head_pose.direction == "down"

        if not face_detected:
            self._away_seconds = 0.0
            self.score -= 2.5 * delta_time
            reason = "face_not_detected"

        elif eye_metrics.fatigue_level == "critical":
            self._away_seconds = 0.0
            self.score -= 8.0 * delta_time
            reason = "fatigue"

        elif (
            eye_metrics.eyes_closed
            and eye_metrics.closed_duration > 1.5
            and not (looking_down and eye_metrics.closed_duration < 3.0)
        ):
            # Aşağı bakış EAR'ı küçültür; kısa "kapalı"yı ceza sayma
            self._closed_penalty_seconds += delta_time
            self.score -= 3.5 * delta_time
            reason = "eyes_closed"

        elif eye_metrics.fatigue and eye_metrics.fatigue_level == "tired":
            self.score -= 2.0 * delta_time
            reason = "fatigue"

        elif not head_pose.focused:
            self._away_seconds += delta_time
            if self._away_seconds >= 0.8:
                self.score -= 2.0 * delta_time
                reason = f"looking_{head_pose.direction}"
            else:
                # Kısa bakış kayması — skor koru / hafif toparla
                self.score += 1.5 * delta_time
                reason = "focused"
        else:
            self._away_seconds = 0.0
            self._closed_penalty_seconds = 0.0
            self.score += 5.0 * delta_time
            reason = "focused"

        self.score = max(0.0, min(100.0, self.score))
        return AttentionState(
            score=self.score,
            level=self._level(self.score),
            reason=reason,
        )

    def reset(self, score=80.0):
        self.score = score
        self._away_seconds = 0.0
        self._closed_penalty_seconds = 0.0

    @staticmethod
    def _level(score):
        if score >= 75:
            return "high"
        if score >= 50:
            return "medium"
        if score >= 35:
            return "low"
        return "critical"
