import sys
import types
import unittest
from unittest.mock import patch


def setup_scrapy_stub():
    scrapy_stub = types.ModuleType("scrapy")
    class _Spider:
        @classmethod
        def from_crawler(cls, crawler, *args, **kwargs):
            return cls(*args, **kwargs)
    scrapy_stub.Spider = _Spider
    sys.modules["scrapy"] = scrapy_stub


setup_scrapy_stub()

from crawler.runtime.runtime_manager import RuntimeManager
from crawler.spiders.base_spider import BaseSpider


class StrategyMock:
    def __init__(self, site_id, proxy_level, max_concurrency):
        self.site_id = site_id
        self.proxy_level = proxy_level
        self.max_concurrency = max_concurrency
        self.crawl_interval_seconds = 0


class TestRuntimeManager(unittest.TestCase):
    def setUp(self):
        RuntimeManager().clear()

    @patch("crawler.runtime.runtime_manager.get_crawl_strategy")
    def test_context_creation(self, mock_get):
        mock_get.return_value = StrategyMock("s1", "datacenter", 3)
        mgr = RuntimeManager()
        ctx = mgr.get_context("s1")
        self.assertEqual(ctx.site_id, "s1")
        self.assertEqual(ctx.proxy_level, "datacenter")
        self.assertEqual(ctx.max_concurrent_requests, 3)

    @patch("crawler.runtime.runtime_manager.get_crawl_strategy")
    def test_singleton_behavior(self, mock_get):
        mock_get.return_value = StrategyMock("s1", "datacenter", 3)
        mgr = RuntimeManager()
        ctx1 = mgr.get_context("s1")
        ctx2 = mgr.get_context("s1")
        self.assertIs(ctx1, ctx2)

    @patch("crawler.runtime.runtime_manager.get_crawl_strategy")
    def test_isolation(self, mock_get):
        mock_get.side_effect = [
            StrategyMock("s1", "datacenter", 3),
            StrategyMock("s2", "residential", 2),
        ]
        mgr = RuntimeManager()
        c1 = mgr.get_context("s1")
        c2 = mgr.get_context("s2")
        self.assertNotEqual(id(c1), id(c2))
        self.assertEqual(c2.proxy_level, "residential")

    @patch("crawler.runtime.runtime_manager.get_crawl_strategy")
    def test_spider_integration(self, mock_get):
        mock_get.return_value = StrategyMock("demo_site", "residential", 2)
        BaseSpider.site_id = "demo_site"
        sp = BaseSpider()
        self.assertIsNotNone(getattr(sp, "runtime_context", None))
        self.assertEqual(sp.runtime_context.proxy_level, "residential")
        self.assertEqual(sp.runtime_context.max_concurrent_requests, 2)


if __name__ == "__main__":
    unittest.main()

