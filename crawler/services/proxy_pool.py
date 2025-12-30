from abc import ABC, abstractmethod
from typing import Dict
import time


class ProxyPool(ABC):
    def __init__(self):
        self._failures: Dict[str, float] = {}

    @abstractmethod
    def get_proxy(self) -> str:
        raise NotImplementedError

    def report_failure(self, proxy: str) -> None:
        self._failures[proxy] = time.time()


class DatacenterProxyPool(ProxyPool):
    def __init__(self):
        super().__init__()
        self._list = ["http://dc.proxy.1:8000", "http://dc.proxy.2:8000"]
        self._i = 0

    def get_proxy(self) -> str:
        n = len(self._list)
        for _ in range(n):
            candidate = self._list[self._i]
            ft = self._failures.get(candidate)
            if ft is None or (time.time() - ft) >= 60.0:
                ret = candidate
                self._i = (self._i + 1) % n
                return ret
            self._i = (self._i + 1) % n
        ret = self._list[self._i]
        self._i = (self._i + 1) % n
        return ret


class ResidentialProxyPool(ProxyPool):
    def __init__(self):
        super().__init__()
        self._list = [
            "http://res.proxy.1:8000",
            "http://res.proxy.2:8000",
            "http://res.proxy.3:8000",
        ]
        self._i = 0

    def get_proxy(self) -> str:
        n = len(self._list)
        for _ in range(n):
            candidate = self._list[self._i]
            ft = self._failures.get(candidate)
            if ft is None or (time.time() - ft) >= 60.0:
                ret = candidate
                self._i = (self._i + 1) % n
                return ret
            self._i = (self._i + 1) % n
        ret = self._list[self._i]
        self._i = (self._i + 1) % n
        return ret
