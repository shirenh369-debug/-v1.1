from dataclasses import dataclass


@dataclass
class StrategyRecommendation:
    site_id: str
    current_proxy_level: str
    recommended_proxy_level: str
    reason: str
    created_at: str

    def __post_init__(self):
        allowed = {"none", "datacenter", "residential"}
        if self.current_proxy_level not in allowed or self.recommended_proxy_level not in allowed:
            raise ValueError("invalid proxy level")
        if self.current_proxy_level == self.recommended_proxy_level:
            raise ValueError("current must differ from recommended")
