from dataclasses import dataclass


@dataclass
class ProxyUsageRecord:
    site_id: str
    proxy_level: str
    provider: str
    cost: float
    used_at: str

    def __post_init__(self):
        if not isinstance(self.cost, (int, float)) or self.cost < 0:
            raise ValueError("cost must be >= 0")

