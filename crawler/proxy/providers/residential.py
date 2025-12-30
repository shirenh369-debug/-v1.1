from typing import Dict
from crawler.proxy.providers.base import BaseProxyProvider


class ResidentialProvider(BaseProxyProvider):
    def get_proxy(self) -> Dict[str, object]:
        return {"proxy": "http://res.mock:8080", "cost": 0.5, "provider": "residential"}

