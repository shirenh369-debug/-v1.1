import sys
import types
import unittest
from unittest.mock import patch
from crawler.services.fingerprint import generate_fingerprint
import os

# ensure 'services' absolute imports resolve
sys.path.insert(0, os.path.join(os.getcwd(), "crawler"))

# create lightweight scrapy stub before importing spider
scrapy_stub = types.ModuleType("scrapy")
class _Spider:
    pass
scrapy_stub.Spider = _Spider
http_stub = types.ModuleType("scrapy.http")
class HtmlResponse:
    def __init__(self, url: str, body: bytes, encoding: str = "utf-8"):
        self.url = url
        self.text = body.decode(encoding)
http_stub.HtmlResponse = HtmlResponse
scrapy_stub.http = http_stub
sys.modules["scrapy"] = scrapy_stub
sys.modules["scrapy.http"] = http_stub

from scrapy.http import HtmlResponse
from crawler.spiders.demo_spider import DemoSpider
from crawler.services import dedup as dedup_mod


class TestDemoSpider(unittest.TestCase):
    def setUp(self):
        dedup_mod._seen.clear()

    def make_response(self, url: str, html: str) -> HtmlResponse:
        return HtmlResponse(url=url, body=html.encode("utf-8"), encoding="utf-8")

    @patch("crawler.spiders.demo_spider.write_announcement")
    def test_first_parse_calls_writer(self, mock_writer):
        spider = DemoSpider()
        resp = self.make_response(
            "https://example.com/notice/123.html?utm=1",
            "<html><body><h1>Demo Project</h1></body></html>",
        )
        spider.parse_detail(resp)
        self.assertEqual(mock_writer.call_count, 1)

    @patch("crawler.spiders.demo_spider.write_announcement")
    def test_second_parse_same_fingerprint_skips_writer(self, mock_writer):
        spider = DemoSpider()
        resp = self.make_response(
            "https://example.com/notice/123.html?utm=1",
            "<html><body><h1>Demo Project</h1></body></html>",
        )
        spider.parse_detail(resp)
        spider.parse_detail(resp)
        self.assertEqual(mock_writer.call_count, 1)

    @patch("crawler.spiders.demo_spider.save_html_snapshot")
    def test_snapshot_url_is_correct(self, mock_snapshot):
        from crawler.storage.snapshot_store import save_html_snapshot as real_snapshot

        captured = {}

        def wrapper(site_id, fingerprint, html):
            rv = real_snapshot(site_id, fingerprint, html)
            captured["url"] = rv
            return rv

        mock_snapshot.side_effect = wrapper
        spider = DemoSpider()
        url = "https://example.com/notice/123.html?utm=1"
        html = "<html><body><h1>Demo Project</h1></body></html>"
        resp = self.make_response(url, html)
        spider.parse_detail(resp)
        self.assertTrue(mock_snapshot.called)
        args, _ = mock_snapshot.call_args
        site_id_arg, fingerprint_arg, html_arg = args
        self.assertEqual(site_id_arg, "demo_site")
        expected_fp = generate_fingerprint(
            "demo_site", "Demo Project", "2024-01-01", "公告", url
        )
        self.assertEqual(fingerprint_arg, expected_fp)
        expected_url = f"snapshot://demo_site/{expected_fp}.html"
        self.assertEqual(captured["url"], expected_url)


if __name__ == "__main__":
    unittest.main()
