import sys
import time
from threading import Thread


class Alarm:
    def __init__(self, cooldown_seconds=3.0):
        self.cooldown_seconds = cooldown_seconds
        self.last_alarm_at = 0.0

    def trigger(self):
        now = time.time()
        if now - self.last_alarm_at < self.cooldown_seconds:
            return

        self.last_alarm_at = now
        Thread(target=self._beep, daemon=True).start()

    @staticmethod
    def _beep():
        if sys.platform.startswith("win"):
            try:
                import winsound

                winsound.Beep(1200, 200)
                return
            except RuntimeError:
                pass
        print("\a", end="", flush=True)

    def reset(self):
        self.last_alarm_at = 0.0
