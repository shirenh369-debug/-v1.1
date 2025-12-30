from typing import Dict, Optional
from crawler.proxy.providers.datacenter import DatacenterProvider
from crawler.proxy.providers.residential import ResidentialProvider
from datetime import datetime
from crawler.services.proxy_cost_tracker import ProxyCostTracker
from crawler.models.proxy_usage_record import ProxyUsageRecord
from crawler.runtime.runtime_manager import RuntimeManager


class ProxyManager:
    def __init__(self):
        self.dc = DatacenterProvider()
        self.res = ResidentialProvider()
        self.tracker = ProxyCostTracker()

    def get_proxy(self, site_id: str, proxy_level: str) -> Optional[Dict[str, object]]:
        ctx = RuntimeManager().get_context(site_id)
        if not ctx.proxy_circuit_breaker.allow_request():
            return None
        if proxy_level == "none":
            return None
        if proxy_level == "datacenter":
            res = self.dc.get_proxy()
        elif proxy_level == "residential":
            res = self.res.get_proxy()
        else:
            raise ValueError("invalid proxy level")
        if res is not None:
            record = ProxyUsageRecord(
                site_id=site_id,
                proxy_level=proxy_level,
                provider=str(res.get("provider")),
                cost=float(res.get("cost", 0.0)),
                used_at=datetime.now().isoformat(timespec="seconds"),
            )
            self.tracker.record(record)
        return res

    def report_proxy_result(self, site_id: str, success: bool, cost: float) -> None:
        ctx = RuntimeManager().get_context(site_id)
        ctx.proxy_circuit_breaker.record_result(success=success, cost=cost)
        ctx.rate_controller.record_result(success=success)
