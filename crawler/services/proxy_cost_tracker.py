from typing import List, Optional
from crawler.models.proxy_usage_record import ProxyUsageRecord


class ProxyCostTracker:
    _records: List[ProxyUsageRecord] = []

    def record(self, usage: ProxyUsageRecord) -> None:
        self._records.append(usage)

    def list(self, site_id: Optional[str] = None) -> List[ProxyUsageRecord]:
        if site_id is None:
            return list(self._records)
        return [r for r in self._records if r.site_id == site_id]

    def clear(self) -> None:
        self._records.clear()

