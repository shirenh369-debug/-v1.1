from abc import ABC, abstractmethod
from typing import Dict


class BaseProxyProvider(ABC):
    @abstractmethod
    def get_proxy(self) -> Dict[str, object]:
        raise NotImplementedError

