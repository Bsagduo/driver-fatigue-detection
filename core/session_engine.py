"""Kamera + analiz döngüsü (UI'dan bağımsız motor)."""

from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, field
from threading import Event, Thread
from typing import Callable

import cv2
import mediapipe as mp

from attention.scorer import AttentionState
from camera.camera_stream import CameraStream
from core.person_tracker import CROWD_MAX_FACES, SINGLE_MAX_FACES, PersonState, PersonTracker
from eye_tracking.eye_analyzer import EyeMetrics
from head_pose.pose_estimator import HeadPose
from utils.alarm import Alarm
from utils.logger import SessionLogger
from utils.video_hud import draw_video_hud


class EmptyEyeMetrics:
    ear = 0.0
    blink = False
    eyes_closed = False
    closed_duration = 0.0
    fatigue = False
    fatigue_level = "normal"
    fatigue_reason = "face_not_detected"
    perclos = 0.0


@dataclass
class FrameSnapshot:
    frame_bgr: object
    attention: AttentionState
    eye_metrics: EyeMetrics | EmptyEyeMetrics
    head_pose: HeadPose
    blink_count: int
    blink_rate: float
    elapsed: float
    fps: float
    face_detected: bool
    drowsy_alarm: bool
    score_history: list[float]
    mode: str = "single"
    people: list[PersonState] = field(default_factory=list)
    people_count: int = 0
    fatigue_count: int = 0


class SessionEngine:
    def __init__(
        self,
        on_frame: Callable[[FrameSnapshot], None],
        on_finished: Callable[[dict], None],
        on_error: Callable[[str], None] | None = None,
        on_status: Callable[[str], None] | None = None,
        camera_index: int = 0,
        mode: str = "single",
    ):
        self.on_frame = on_frame
        self.on_finished = on_finished
        self.on_error = on_error
        self.on_status = on_status
        self.camera_index = camera_index
        self.mode = "crowd" if mode == "crowd" else "single"
        self.max_faces = CROWD_MAX_FACES if self.mode == "crowd" else SINGLE_MAX_FACES

        self._stop = Event()
        self._reset = Event()
        self._thread: Thread | None = None

        self.tracker = PersonTracker(max_faces=self.max_faces)
        self.alarm = Alarm()
        self.logger = SessionLogger()
        self.score_history: deque[float] = deque(maxlen=90)
        self._fps_times: deque[float] = deque(maxlen=30)

    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        if self.running:
            return
        self._stop.clear()
        self._reset.clear()
        self._thread = Thread(target=self._run, daemon=True, name="FocusGuardEngine")
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def request_reset(self) -> None:
        self._reset.set()

    def _emit_status(self, message: str) -> None:
        if self.on_status:
            self.on_status(message)

    def _apply_reset(self) -> None:
        self.tracker.reset()
        self.alarm.reset()
        self.score_history.clear()
        self._reset.clear()

    def _run(self) -> None:
        camera = None
        face_mesh = None
        start_time = time.time()
        last_time = start_time
        error_message = None

        try:
            self._emit_status("model")
            # Kalabalıkta refine kapalı = daha akıcı FPS
            face_mesh = mp.solutions.face_mesh.FaceMesh(
                max_num_faces=self.max_faces,
                refine_landmarks=self.mode == "single",
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5,
            )

            self._emit_status("camera")
            camera = CameraStream(camera_index=self.camera_index).open()
            self._emit_status("running")

            while not self._stop.is_set():
                if self._reset.is_set():
                    self._apply_reset()
                    start_time = time.time()
                    last_time = start_time

                frame = camera.read()
                if frame is None:
                    time.sleep(0.01)
                    continue

                frame = self._downscale(frame)
                now = time.time()
                delta_time = max(0.001, now - last_time)
                last_time = now
                elapsed = now - start_time

                self._fps_times.append(now)
                fps = self._compute_fps()

                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = face_mesh.process(rgb_frame)
                faces = results.multi_face_landmarks or []

                people = self.tracker.update_and_draw(frame, faces, now, delta_time, elapsed)
                people_count = len(people)
                fatigue_count = sum(1 for p in people if p.eye_metrics.fatigue or p.drowsy_alarm)
                any_alarm = any(p.drowsy_alarm for p in people)
                if any_alarm:
                    self.alarm.trigger()

                if people:
                    primary = max(people, key=lambda p: (p.bbox[2] - p.bbox[0]) * (p.bbox[3] - p.bbox[1]))
                    attention = primary.attention
                    eye_metrics = primary.eye_metrics
                    head_pose = primary.head_pose
                    blink_count = primary.blink_count
                    blink_rate = primary.blink_rate
                    face_detected = True
                    if self.mode == "crowd":
                        avg_score = sum(p.attention.score for p in people) / people_count
                        self.score_history.append(avg_score)
                    else:
                        self.score_history.append(attention.score)
                else:
                    attention = AttentionState(score=0.0, level="critical", reason="face_not_detected")
                    eye_metrics = EmptyEyeMetrics()
                    head_pose = HeadPose(0.0, 0.0, 0.0, "unknown", False)
                    blink_count = 0
                    blink_rate = 0.0
                    face_detected = False
                    self.score_history.append(0.0)

                if self.mode == "crowd":
                    display = draw_video_hud(
                        frame,
                        score=self.score_history[-1] if self.score_history else 0.0,
                        status_text=f"{people_count}/{self.max_faces} faces",
                        alarm=any_alarm,
                        no_face=people_count == 0,
                        crowd_stats=(people_count, fatigue_count, self.max_faces),
                    )
                else:
                    display = draw_video_hud(
                        frame,
                        score=attention.score,
                        status_text=attention.reason,
                        alarm=any_alarm,
                        no_face=not face_detected,
                    )

                self.logger.add(
                    {
                        "elapsed_seconds": round(elapsed, 3),
                        "mode": self.mode,
                        "people_count": people_count,
                        "fatigue_count": fatigue_count,
                        "attention_score": round(attention.score, 2),
                        "attention_level": attention.level,
                        "reason": attention.reason,
                        "face_detected": face_detected,
                        "ear": round(eye_metrics.ear, 4),
                        "eyes_closed": eye_metrics.eyes_closed,
                        "closed_duration": round(eye_metrics.closed_duration, 3),
                        "fatigue": eye_metrics.fatigue,
                        "fatigue_level": eye_metrics.fatigue_level,
                        "fatigue_reason": eye_metrics.fatigue_reason,
                        "perclos": round(eye_metrics.perclos, 4),
                        "head_direction": head_pose.direction,
                        "pitch": round(head_pose.pitch, 2),
                        "yaw": round(head_pose.yaw, 2),
                        "roll": round(head_pose.roll, 2),
                        "blink_count": blink_count,
                        "fps": round(fps, 1),
                    }
                )

                snapshot = FrameSnapshot(
                    frame_bgr=display,
                    attention=attention,
                    eye_metrics=eye_metrics,
                    head_pose=head_pose,
                    blink_count=blink_count,
                    blink_rate=blink_rate,
                    elapsed=elapsed,
                    fps=fps,
                    face_detected=face_detected,
                    drowsy_alarm=any_alarm,
                    score_history=list(self.score_history),
                    mode=self.mode,
                    people=people,
                    people_count=people_count,
                    fatigue_count=fatigue_count,
                )
                self.on_frame(snapshot)

        except Exception as exc:  # noqa: BLE001 — UI'ya iletilir
            error_message = str(exc)
        finally:
            if face_mesh is not None:
                face_mesh.close()
            if camera is not None:
                camera.release()
            if error_message:
                if self.on_error:
                    self.on_error(error_message)
            else:
                summary = self.logger.save_with_summary()
                summary["mode"] = self.mode
                self.on_finished(summary)

    def _compute_fps(self) -> float:
        if len(self._fps_times) < 2:
            return 0.0
        span = self._fps_times[-1] - self._fps_times[0]
        if span <= 0:
            return 0.0
        return (len(self._fps_times) - 1) / span

    @staticmethod
    def _downscale(frame, max_width: int = 960):
        height, width = frame.shape[:2]
        if width <= max_width:
            return frame
        scale = max_width / float(width)
        return cv2.resize(frame, (max_width, int(height * scale)), interpolation=cv2.INTER_AREA)
