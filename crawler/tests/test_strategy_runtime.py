import sys
import types
import unittest
from unittest.mock import MagicMock


class FakeSettings:
    def __init__(self):
        self._store = {}

    def set(self, key, value, priority=None):
        self._store[key] = value

    def get(self, key, default=None):
        return self._store.get(key, default)


class FakeCrawler:
    def __init__(self, settings):
        self.settings = settings


def setup_scrapy_stub():
    scrapy_stub = types.ModuleType("scrapy")
    class _Spider:
        @classmethod
        def from_crawler(cls, crawler, *args, **kwargs):
            return cls(*args, **kwargs)
    scrapy_stub.Spider = _Spider
    sys.modules["scrapy"] = scrapy_stub


def setup_dependency_stubs():
    services_pkg = types.ModuleType("services")
    sys.modules["services"] = services_pkg
    sf = types.ModuleType("services.fingerprint")
    sd = types.ModuleType("services.dedup")
    sq = types.ModuleType("services.quality_score")
    sf.generate_fingerprint = lambda d: "x"
    sd.is_duplicate = lambda *a, **k: False
    sq.evaluate_quality = lambda d: 0.0
    sys.modules["services.fingerprint"] = sf
    sys.modules["services.dedup"] = sd
    sys.modules["services.quality_score"] = sq
    storage_pkg = types.ModuleType("storage")
    sys.modules["storage"] = storage_pkg
    sw = types.ModuleType("storage.doris_writer")
    ss = types.ModuleType("storage.snapshot_store")
    sw.write_announcement = lambda item: None
    ss.save_html_snapshot = lambda html: "snapshot://x/x.html"
    sys.modules["storage.doris_writer"] = sw
    sys.modules["storage.snapshot_store"] = ss


setup_scrapy_stub()
setup_dependency_stubs()

from crawler.spiders.base_spider import BaseSpider
from crawler.middlewares.strategy_middleware import StrategyMiddleware
from crawler.services.website_profile import WebsiteProfile
from crawler.services.crawl_strategy import calculate_crawl_strategy


class TestStrategyRuntime(unittest.TestCase):
    def test_settings_injection(self):
        settings = FakeSettings()
        crawler = FakeCrawler(settings)
        BaseSpider.site_id = "demo_site"
        spider = BaseSpider.from_crawler(crawler)
        self.assertIn("DOWNLOAD_DELAY", settings._store)
        self.assertIn("CONCURRENT_REQUESTS_PER_DOMAIN", settings._store)

    def test_middleware_active(self):
        settings = FakeSettings()
        crawler = FakeCrawler(settings)
        BaseSpider.site_id = "demo_site"
        BaseSpider.from_crawler(crawler)
        dms = settings.get("DOWNLOADER_MIDDLEWARES")
        self.assertIsInstance(dms, dict)
        self.assertIn(
            "crawler.middlewares.strategy_middleware.StrategyMiddleware", dms
        )

    def test_middleware_logic(self):
        m = StrategyMiddleware()
        profile = WebsiteProfile(
            site_id="s",
            anti_crawler_level=5,
            change_frequency=5,
            data_quality=5,
            business_value=5,
            score=50,
            last_updated="",
        )
        strategy = calculate_crawl_strategy(profile)
        class MockSpider:
            crawl_strategy = strategy
        class MockRequest:
            def __init__(self):
                self.meta = {}
        req = MockRequest()
        m.process_request(req, MockSpider())
        self.assertIn("proxy_level", req.meta)
        self.assertEqual(req.meta["proxy_level"], strategy.proxy_level)


if __name__ == "__main__":
    unittest.main()

