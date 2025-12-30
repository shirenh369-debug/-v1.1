import unittest
from unittest.mock import MagicMock
from crawler.middlewares.proxy_middleware import ProxyMiddleware


class TestProxyRuntime(unittest.TestCase):
    def setUp(self):
        self.mw = ProxyMiddleware()
        self.spider = MagicMock()

    def test_level_none(self):
        req = MagicMock()
        req.meta = {"proxy_level": "none"}
        self.mw.process_request(req, self.spider)
        self.assertNotIn("proxy", req.meta)

    def test_level_datacenter(self):
        req = MagicMock()
        req.meta = {"proxy_level": "datacenter"}
        self.mw.process_request(req, self.spider)
        self.assertEqual(req.meta.get("proxy"), "http://dc.proxy.1:8000")

    def test_level_residential(self):
        req = MagicMock()
        req.meta = {"proxy_level": "residential"}
        self.mw.process_request(req, self.spider)
        self.assertEqual(req.meta.get("proxy"), "http://res.proxy.1:8000")

    def test_missing_level(self):
        req = MagicMock()
        req.meta = {}
        self.mw.process_request(req, self.spider)
        self.assertNotIn("proxy", req.meta)


if __name__ == "__main__":
    unittest.main()
