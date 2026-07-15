import sys

import cv2


class CameraStream:
    def __init__(self, camera_index=0, width=960, height=540):
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.capture = None

    def open(self):
        # Windows'ta varsayılan MSMF, Tkinter ile birlikte thread'de donmaya yol açabiliyor.
        backends = []
        if sys.platform.startswith("win"):
            backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF]
        backends.append(cv2.CAP_ANY)

        last_error = None
        for backend in backends:
            capture = cv2.VideoCapture(self.camera_index, backend)
            if not capture.isOpened():
                capture.release()
                last_error = f"backend={backend}"
                continue

            capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            capture.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            capture.set(cv2.CAP_PROP_FPS, 30)

            ok, frame = capture.read()
            if ok and frame is not None:
                self.capture = capture
                return self

            capture.release()
            last_error = f"backend={backend} frame okunamadi"

        raise RuntimeError(
            "Kamera açılamadı. Başka bir uygulama kamerayı kullanıyor olabilir. "
            f"Detay: {last_error}"
        )

    def read(self):
        if self.capture is None:
            raise RuntimeError("Kamera henüz başlatılmadı.")

        # Eski kareleri at — gecikmeyi düşürür
        self.capture.grab()
        ok, frame = self.capture.retrieve()
        if not ok or frame is None:
            ok, frame = self.capture.read()
            if not ok or frame is None:
                return None
        return cv2.flip(frame, 1)

    def release(self):
        if self.capture is not None:
            self.capture.release()
            self.capture = None
