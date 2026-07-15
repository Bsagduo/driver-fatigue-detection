"""Çoklu yüz takibi — her kişi için ayrı yorgunluk/dikkat analizi."""

from __future__ import annotations

from dataclasses import dataclass

import cv2

from attention.scorer import AttentionScorer, AttentionState
from eye_tracking.eye_analyzer import EyeAnalyzer, EyeMetrics, LEFT_EYE, RIGHT_EYE
from head_pose.pose_estimator import HeadPose, HeadPoseEstimator

# Webcam + MediaPipe ile gerçek zamanlı pratik üst sınır
CROWD_MAX_FACES = 4
SINGLE_MAX_FACES = 1


@dataclass
class PersonState:
    track_id: int
    attention: AttentionState
    eye_metrics: EyeMetrics
    head_pose: HeadPose
    blink_count: int
    blink_rate: float
    drowsy_alarm: bool
    bbox: tuple[int, int, int, int]
    center: tuple[float, float]


class _Track:
    def __init__(self, track_id: int, center: tuple[float, float]):
        self.track_id = track_id
        self.center = center
        self.eye = EyeAnalyzer()
        self.pose = HeadPoseEstimator()
        self.scorer = AttentionScorer()
        self.blink_count = 0
        self.misses = 0
        self.start_time = None


class PersonTracker:
    def __init__(self, max_faces: int = 1, match_threshold: float = 0.18):
        self.max_faces = max(1, max_faces)
        self.match_threshold = match_threshold
        self._tracks: list[_Track] = []
        self._next_id = 1

    def reset(self) -> None:
        self._tracks.clear()
        self._next_id = 1

    def update_and_draw(
        self,
        frame,
        face_landmarks_list,
        timestamp: float,
        delta_time: float,
        elapsed: float,
    ) -> list[PersonState]:
        height, width = frame.shape[:2]
        frame_size = (width, height)

        detections = []
        for face in (face_landmarks_list or [])[: self.max_faces]:
            landmarks = face.landmark
            center = self._face_center(landmarks)
            bbox = self._face_bbox(landmarks, width, height)
            detections.append((landmarks, center, bbox))

        matched_tracks: set[int] = set()
        matched_dets: set[int] = set()
        pairs: list[tuple[float, int, int]] = []
        for ti, track in enumerate(self._tracks):
            for di, (_, center, _) in enumerate(detections):
                dist = abs(track.center[0] - center[0]) + abs(track.center[1] - center[1])
                pairs.append((dist, ti, di))
        pairs.sort()

        assignments: list[tuple[int, int]] = []
        for dist, ti, di in pairs:
            if dist > self.match_threshold:
                break
            if ti in matched_tracks or di in matched_dets:
                continue
            matched_tracks.add(ti)
            matched_dets.add(di)
            assignments.append((ti, di))

        people: list[PersonState] = []
        active_tracks: list[_Track] = []

        def consume(track: _Track, landmarks, center, bbox):
            track.center = center
            track.misses = 0
            if track.start_time is None:
                track.start_time = timestamp
            person = self._analyze(track, landmarks, frame_size, timestamp, delta_time, bbox)
            people.append(person)
            active_tracks.append(track)
            draw_person_box(frame, person)
            for index in LEFT_EYE + RIGHT_EYE:
                lm = landmarks[index]
                cv2.circle(frame, (int(lm.x * width), int(lm.y * height)), 2, (0, 210, 255), -1)

        for ti, di in assignments:
            landmarks, center, bbox = detections[di]
            consume(self._tracks[ti], landmarks, center, bbox)

        for di, (landmarks, center, bbox) in enumerate(detections):
            if di in matched_dets:
                continue
            if len(active_tracks) >= self.max_faces:
                break
            track = _Track(self._next_id, center)
            self._next_id += 1
            consume(track, landmarks, center, bbox)

        for ti, track in enumerate(self._tracks):
            if ti in matched_tracks:
                continue
            track.misses += 1
            if track.misses <= 8:
                active_tracks.append(track)

        self._tracks = active_tracks[: self.max_faces]
        people.sort(key=lambda p: p.track_id)
        return people

    def _analyze(self, track: _Track, landmarks, frame_size, timestamp, delta_time, bbox) -> PersonState:
        width, height = frame_size
        eye_metrics = track.eye.analyze(landmarks, (width, height), timestamp)
        head_pose = track.pose.estimate(landmarks, (width, height))
        if eye_metrics.blink:
            track.blink_count += 1
        attention = track.scorer.update(eye_metrics, head_pose, True, delta_time)
        person_elapsed = max(0.001, timestamp - (track.start_time or timestamp))
        blink_rate = (track.blink_count / person_elapsed * 60.0) if person_elapsed > 1 else 0.0
        return PersonState(
            track_id=track.track_id,
            attention=attention,
            eye_metrics=eye_metrics,
            head_pose=head_pose,
            blink_count=track.blink_count,
            blink_rate=blink_rate,
            drowsy_alarm=eye_metrics.closed_duration >= 5.0,
            bbox=bbox,
            center=track.center,
        )

    @staticmethod
    def _face_center(landmarks) -> tuple[float, float]:
        nose = landmarks[1]
        return float(nose.x), float(nose.y)

    @staticmethod
    def _face_bbox(landmarks, width: int, height: int) -> tuple[int, int, int, int]:
        xs = [lm.x for lm in landmarks]
        ys = [lm.y for lm in landmarks]
        x1 = max(0, int(min(xs) * width) - 8)
        y1 = max(0, int(min(ys) * height) - 8)
        x2 = min(width - 1, int(max(xs) * width) + 8)
        y2 = min(height - 1, int(max(ys) * height) + 8)
        return x1, y1, x2, y2


def draw_person_box(frame, person: PersonState) -> None:
    palette = [
        (61, 214, 198),
        (56, 189, 248),
        (251, 191, 36),
        (167, 139, 250),
        (248, 113, 113),
    ]
    color = palette[(person.track_id - 1) % len(palette)]
    if person.drowsy_alarm or person.eye_metrics.fatigue_level == "critical":
        color = (60, 60, 240)
    elif person.eye_metrics.fatigue:
        color = (40, 140, 255)

    x1, y1, x2, y2 = person.bbox
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
    label = f"P{person.track_id} {person.attention.score:.0f}"
    cv2.rectangle(frame, (x1, max(0, y1 - 24)), (x1 + 96, y1), color, -1)
    cv2.putText(
        frame,
        label,
        (x1 + 4, y1 - 6),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (15, 20, 28),
        2,
        cv2.LINE_AA,
    )
