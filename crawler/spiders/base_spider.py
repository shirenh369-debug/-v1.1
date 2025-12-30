import scrapy
from crawler.services.fingerprint import generate_fingerprint
from crawler.services.dedup import is_duplicate
from crawler.services.quality_score import evaluate_quality
from crawler.storage.doris_writer import write_announcement
from crawler.storage.snapshot_store import save_html_snapshot
from crawler.services.crawl_strategy import get_crawl_strategy
from crawler.runtime.runtime_manager import RuntimeManager
import time


class BaseSpider(scrapy.Spider):
    site_id: str = ""
    parser_version: str = "v1"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.site_id:
            raise ValueError("site_id is required")
        manager = RuntimeManager()
        self.runtime_context = manager.get_context(self.site_id)

    def start_requests(self):
        pass

    def parse_list(self, response):
        pass

    def parse_detail(self, response):
        pass

    def build_item(self, raw_data: dict) -> dict:
        pass

    def handle_error(self, failure):
        pass

    def _wait_for_rate_limit(self):
        delay = self.runtime_context.rate_controller.get_delay()
        if delay > 0:
            time.sleep(delay)

    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        try:
            spider = super().from_crawler(crawler, *args, **kwargs)
        except Exception:
            spider = cls(*args, **kwargs)
        strategy = get_crawl_strategy(spider.site_id)
        spider.crawl_strategy = strategy
        settings = crawler.settings
        try:
            has_custom_delay = "DOWNLOAD_DELAY" in getattr(spider, "custom_settings", {})  # type: ignore
        except Exception:
            has_custom_delay = False
        if not has_custom_delay:
            settings.set("DOWNLOAD_DELAY", strategy.crawl_interval_seconds, priority="spider")
        settings.set(
            "CONCURRENT_REQUESTS_PER_DOMAIN",
            strategy.max_concurrency,
            priority="spider",
        )
        mw = settings.get("DOWNLOADER_MIDDLEWARES") or {}
        mw = dict(mw)
        mw["crawler.middlewares.proxy_middleware.ProxyMiddleware"] = 542
        mw["crawler.middlewares.strategy_middleware.StrategyMiddleware"] = 543
        settings.set("DOWNLOADER_MIDDLEWARES", mw, priority="spider")
        return spider
