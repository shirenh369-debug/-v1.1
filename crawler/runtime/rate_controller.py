from collections import deque


class RateController:
    WINDOW_SIZE = 20

    def __init__(self):
        self._window = deque(maxlen=self.WINDOW_SIZE)

    def record_result(self, *, success: bool) -> None:
        self._window.append(bool(success))

    def get_delay(self) -> float:
        total = len(self._window)
        if total == 0:
            return 0.0
        failures = sum(1 for s in self._window if not s)
        r = failures / total
        if r < 0.1:
            return 0.0
        if r < 0.3:
            return 1.0
        if r < 0.5:
            return 3.0
        return 5.0

