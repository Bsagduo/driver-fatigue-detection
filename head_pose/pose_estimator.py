from dataclasses import dataclass

import numpy as np


@dataclass
class HeadPose:
    pitch: float
    yaw: float
    roll: float
    direction: str
    focused: bool


class HeadPoseEstimator:
    """MediaPipe landmark geometrisi ile kafa yönü (solvePnP euler'den daha kararlı)."""

    def __init__(
        self,
        yaw_threshold=22.0,
        pitch_down_threshold=12.0,
        pitch_up_threshold=10.0,
        smooth=0.35,
    ):
        self.yaw_threshold = yaw_threshold
        self.pitch_down_threshold = pitch_down_threshold
        self.pitch_up_threshold = pitch_up_threshold
        self.smooth = smooth
        self._yaw = 0.0
        self._pitch = 0.0
        self._roll = 0.0
        self._neutral_pitch = None
        self._neutral_yaw = None
        self._calib_samples = []
        self._calibrated = False

    def reset(self):
        self._yaw = 0.0
        self._pitch = 0.0
        self._roll = 0.0
        self._neutral_pitch = None
        self._neutral_yaw = None
        self._calib_samples = []
        self._calibrated = False

    def estimate(self, landmarks, frame_size):
        raw_yaw, raw_pitch, raw_roll = self._raw_angles(landmarks)

        # İlk ~1.5 sn nötr bakışı kalibre et (orta pozisyon)
        if not self._calibrated:
            self._calib_samples.append((raw_yaw, raw_pitch))
            if len(self._calib_samples) >= 20:
                ys = [s[0] for s in self._calib_samples]
                ps = [s[1] for s in self._calib_samples]
                self._neutral_yaw = float(np.median(ys))
                self._neutral_pitch = float(np.median(ps))
                self._calibrated = True
            else:
                self._neutral_yaw = raw_yaw
                self._neutral_pitch = raw_pitch

        adj_yaw = raw_yaw - (self._neutral_yaw or 0.0)
        adj_pitch = raw_pitch - (self._neutral_pitch or 0.0)

        a = self.smooth
        self._yaw = (1 - a) * self._yaw + a * adj_yaw
        self._pitch = (1 - a) * self._pitch + a * adj_pitch
        self._roll = (1 - a) * self._roll + a * raw_roll

        direction = self._direction(self._pitch, self._yaw)
        return HeadPose(
            pitch=self._pitch,
            yaw=self._yaw,
            roll=self._roll,
            direction=direction,
            focused=direction == "focused",
        )

    def _raw_angles(self, landmarks):
        nose = landmarks[1]
        chin = landmarks[152]
        forehead = landmarks[10]
        left_eye = landmarks[33]
        right_eye = landmarks[263]
        left_mouth = landmarks[61]
        right_mouth = landmarks[291]

        eye_mid_x = (left_eye.x + right_eye.x) / 2.0
        eye_mid_y = (left_eye.y + right_eye.y) / 2.0
        eye_width = max(abs(right_eye.x - left_eye.x), 1e-6)
        face_height = max(abs(chin.y - forehead.y), 1e-6)

        # Görüntü aynalandığı için kullanıcı sağı = görüntü solu.
        # Pozitif yaw = kullanıcının sağına bakması (ekranda sola).
        yaw = (eye_mid_x - nose.x) / eye_width * 90.0

        # Aşağı bakışta burun göz hizasından çeneye yaklaşır (y artar).
        pitch = (nose.y - eye_mid_y) / face_height * 100.0

        mouth_mid_x = (left_mouth.x + right_mouth.x) / 2.0
        roll = (right_eye.y - left_eye.y) / eye_width * 90.0
        # burun-ağız hizası roll doğrulaması için tutuluyor
        _ = mouth_mid_x

        return float(yaw), float(pitch), float(roll)

    def _direction(self, pitch, yaw):
        # Önce belirgin yaw, sonra pitch
        if abs(yaw) >= abs(pitch):
            if yaw > self.yaw_threshold:
                return "right"
            if yaw < -self.yaw_threshold:
                return "left"
        if pitch > self.pitch_down_threshold:
            return "down"
        if pitch < -self.pitch_up_threshold:
            return "up"
        if yaw > self.yaw_threshold:
            return "right"
        if yaw < -self.yaw_threshold:
            return "left"
        return "focused"
