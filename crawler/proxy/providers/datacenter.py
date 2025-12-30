from typing import Dict, Optional
from crawler.proxy.providers.base import BaseProxyProvider
import time

try:
    import requests
except Exception:
    requests = None


class DatacenterProvider(BaseProxyProvider):
    API_URL = "http://58ip.top/api/get?token=2d0cc6f0047a0075bead303f8ad6ca&number=20&type=http,https,socket4,socket5&format=1"
    COST_PER_PROXY = 0.01
    REFRESH_INTERVAL = 10.0
    __shared_state = {"proxy_cache": [], "last_refresh_time": 0.0}

    def __init__(self):
        self.__dict__ = self.__shared_state

    def get_proxy(self) -> Optional[Dict[str, object]]:
        if requests is None:
            print("[DatacenterProvider] requests library not available, please install 'requests'")
            return None
        now = time.time()
        need_refresh = (not self.proxy_cache) or ((now - self.last_refresh_time) >= self.REFRESH_INTERVAL)
        if need_refresh:
            try:
                resp = requests.get(self.API_URL, timeout=5)
                text = resp.text or ""
                lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
                ips = [ln for ln in lines if ":" in ln]
                if ips:
                    self.proxy_cache = ips
                self.last_refresh_time = now
            except Exception as e:
                print(f"[DatacenterProvider] fetch error: {e}")
                return None
        if self.proxy_cache:
            ip_port = self.proxy_cache.pop(0)
            return {"proxy": f"http://{ip_port}", "cost": self.COST_PER_PROXY, "provider": "datacenter"}
        return None
