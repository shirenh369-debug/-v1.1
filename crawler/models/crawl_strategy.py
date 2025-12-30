from dataclasses import dataclass
from datetime import date


@dataclass
class CrawlStrategy:
    site_id: str
    crawl_interval_seconds: int
    max_concurrency: int
    proxy_level: str
    score: int
    last_updated: str

    def __post_init__(self):
        if not isinstance(self.crawl_interval_seconds, int) or self.crawl_interval_seconds < 60:
            raise ValueError("crawl_interval_seconds must be >= 60")
        if not isinstance(self.max_concurrency, int) or self.max_concurrency < 1 or self.max_concurrency > 10:
            raise ValueError("max_concurrency must be in [1,10]")
        if self.proxy_level not in {"none", "datacenter", "residential"}:
            raise ValueError("invalid proxy_level")
        if not isinstance(self.score, int) or self.score < 0 or self.score > 100:
            raise ValueError("score must be integer in [0,100]")
        if not isinstance(self.last_updated, str):
            raise ValueError("last_updated must be YYYY-MM-DD")
        try:
            date.fromisoformat(self.last_updated)
        except Exception:
            raise ValueError("last_updated must be YYYY-MM-DD")
