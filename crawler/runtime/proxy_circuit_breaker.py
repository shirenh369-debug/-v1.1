from collections import deque
import time


class ProxyCircuitBreaker:
    THRESHOLD_FAIL_RATE = 0.6
    THRESHOLD_AVG_COST = 1.5
    COOLDOWN = 600

    def __init__(self):
        self._window = deque(maxlen=20)
        self._last_failure_time = 0.0
        self._is_open = False

    def record_result(self, *, success: bool, cost: float) -> None:
        self._window.append((success, float(cost)))
        if not self._window:
            return
        fails = sum(1 for s, _ in self._window if not s)
        total = len(self._window)
        fail_rate = fails / total if total > 0 else 0.0
        avg_cost = sum(c for _, c in self._window) / total if total > 0 else 0.0
        if fail_rate >= self.THRESHOLD_FAIL_RATE or avg_cost >= self.THRESHOLD_AVG_COST:
            self._is_open = True
            self._last_failure_time = time.time()

    def allow_request(self) -> bool:
        if not self._is_open:
            return True
        now = time.time()
        if now - self._last_failure_time >= self.COOLDOWN:
            self._is_open = False
            self._window.clear()
            return True
        return False

