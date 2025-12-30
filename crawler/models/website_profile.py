from dataclasses import dataclass


@dataclass
class WebsiteProfile:
    site_id: str
    anti_crawler_level: int
    change_frequency: int
    data_quality: int
    business_value: int
    score: int
    last_updated: str
    last_strategy_update_by: str = ""
    last_strategy_update_at: str = ""

    def __post_init__(self):
        for v in (
            self.anti_crawler_level,
            self.change_frequency,
            self.data_quality,
            self.business_value,
        ):
            if not isinstance(v, int) or v < 0 or v > 10:
                raise ValueError("metric must be integer in [0,10]")
        if not isinstance(self.score, int) or self.score < 0 or self.score > 100:
            raise ValueError("score must be integer in [0,100]")
