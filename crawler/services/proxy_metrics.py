from collections import defaultdict
from typing import Dict
import copy


class ProxyMetrics:
    _stats = defaultdict(lambda: {"use_count": 0, "success_count": 0, "failure_count": 0})

    def __init__(self):
        pass

    def record_use(self, proxy: str) -> None:
        self._stats[proxy]["use_count"] += 1

    def record_success(self, proxy: str) -> None:
        self._stats[proxy]["success_count"] += 1

    def record_failure(self, proxy: str) -> None:
        self._stats[proxy]["failure_count"] += 1

    def snapshot(self) -> Dict[str, Dict[str, int]]:
        deep = copy.deepcopy(self._stats)
        return {k: dict(v) for k, v in deep.items()}
