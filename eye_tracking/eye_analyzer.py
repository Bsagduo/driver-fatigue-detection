from collections import deque
from dataclasses import dataclass
from math import dist
from statistics import median


LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]


@dataclass
class EyeMetrics:
    ear: float
    blink: bool
    eyes_closed: bool
    closed_duration: float
    fatigue: bool
    fatigue_level: str
    fatigue_reason: str
    perclos: float


class EyeAnalyzer:
    def __init__(
        self,
        ear_threshold=None,
        long_close_seconds=0.9,
        min_blink_seconds=0.03,
        fatigue_seconds=5.0,
        perclos_window_seconds=60.0,
        perclos_warning_threshold=0.22,
        perclos_fatigue_threshold=0.35,
    ):
        self.fixed_threshold = ear_threshold
        self.long_close_seconds = long_close_seconds
        self.min_blink_seconds = min_blink_seconds
        self.fatigue_seconds = fatigue_seconds
        self.perclos_window_seconds = perclos_window_seconds
        self.perclos_warning_threshold = perclos_warning_threshold
        self.perclos_fatigue_threshold = perclos_fatigue_threshold

        self.closed_started_at = None
        self.last_closed_duration = 0.0
        self.eye_history = deque()
        self.was_closed = False
        self._open_samples = deque(maxlen=50)
        self._baseline = None
        self._close_threshold = ear_threshold if ear_threshold is not None else 0.21

    def analyze(self, landmarks, frame_size, timestamp):
        left_ear = self._eye_aspect_ratio(landmarks, LEFT_EYE, frame_size)
        right_ear = self._eye_aspect_ratio(landmarks, RIGHT_EYE, frame_size)
        ear = (left_ear + right_ear) / 2.0

        self._update_threshold(ear)

        close_thr = self._close_threshold
        open_thr = self._close_threshold + max(0.02, (self._baseline or 0.25) * 0.08)

        # Hammadde EAR ile karar ver — yumuşatma kırpmayı yok etmesin
        if self.was_closed:
            eyes_closed = ear < open_thr
        else:
            eyes_closed = ear < close_thr

        if eyes_closed and self.closed_started_at is None:
            self.closed_started_at = timestamp

        closed_duration = 0.0
        if eyes_closed and self.closed_started_at is not None:
            closed_duration = timestamp - self.closed_started_at
            self.last_closed_duration = closed_duration

        blink = False
        if self.was_closed and not eyes_closed:
            duration = self.last_closed_duration
            if self.min_blink_seconds <= duration <= self.long_close_seconds:
                blink = True
            self.closed_started_at = None

        if not eyes_closed:
            self.closed_started_at = None

        self.was_closed = eyes_closed
        perclos = self._update_perclos(timestamp, eyes_closed)
        fatigue, fatigue_level, fatigue_reason = self._fatigue_state(closed_duration, perclos)

        return EyeMetrics(
            ear=ear,
            blink=blink,
            eyes_closed=eyes_closed,
            closed_duration=closed_duration,
            fatigue=fatigue,
            fatigue_level=fatigue_level,
            fatigue_reason=fatigue_reason,
            perclos=perclos,
        )

    def reset(self):
        self.closed_started_at = None
        self.last_closed_duration = 0.0
        self.eye_history.clear()
        self.was_closed = False
        self._open_samples.clear()
        self._baseline = None
        self._close_threshold = self.fixed_threshold if self.fixed_threshold is not None else 0.21

    def _update_threshold(self, ear: float) -> None:
        if self.fixed_threshold is not None:
            self._close_threshold = self.fixed_threshold
            return

        if ear >= 0.15:
            self._open_samples.append(ear)

        if len(self._open_samples) >= 15:
            self._baseline = median(self._open_samples)
            # Açık göz EAR'ının %75'i kapalı kabul
            adaptive = self._baseline * 0.75
            self._close_threshold = max(0.13, min(0.30, adaptive))
        else:
            self._close_threshold = 0.21

    def _update_perclos(self, timestamp, eyes_closed):
        self.eye_history.append((timestamp, eyes_closed))
        window_start = timestamp - self.perclos_window_seconds
        while self.eye_history and self.eye_history[0][0] < window_start:
            self.eye_history.popleft()

        if len(self.eye_history) < 2:
            return 0.0

        closed_samples = sum(1 for _, closed in self.eye_history if closed)
        return closed_samples / len(self.eye_history)

    def _fatigue_state(self, closed_duration, perclos):
        if closed_duration >= self.fatigue_seconds:
            return True, "critical", "eyes_closed_5s"
        if perclos >= self.perclos_fatigue_threshold:
            return True, "tired", "high_perclos"
        if perclos >= self.perclos_warning_threshold:
            return False, "warning", "perclos_warning"
        return False, "normal", "normal"

    @staticmethod
    def _eye_aspect_ratio(landmarks, indices, frame_size):
        points = [EyeAnalyzer._point(landmarks[i], frame_size) for i in indices]
        vertical_1 = dist(points[1], points[5])
        vertical_2 = dist(points[2], points[4])
        horizontal = dist(points[0], points[3])
        if horizontal < 1e-6:
            return 0.0
        return (vertical_1 + vertical_2) / (2.0 * horizontal)

    @staticmethod
    def _point(landmark, frame_size):
        width, height = frame_size
        return landmark.x * width, landmark.y * height
