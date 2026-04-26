import time
from threading import Lock

class RateLimiter:
    def __init__(self, rate_per_sec: int):
        self.interval = 1.0 / max(rate_per_sec, 1)
        self.lock = Lock()
        self.last = 0.0

    def wait(self):
        with self.lock:
            now = time.time()
            delta = now - self.last
            if delta < self.interval:
                time.sleep(self.interval - delta)
            self.last = time.time()