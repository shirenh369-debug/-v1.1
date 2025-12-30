import unittest
from unittest.mock import MagicMock
from crawler.services.proxy_metrics import ProxyMetrics
from crawler.middlewares.proxy_middleware import ProxyMiddleware


class TestProxyMetrics(unittest.TestCase):
    def setUp(self):
        ProxyMetrics._stats.clear()
    def test_metrics_accumulate(self):
        m = ProxyMetrics()
        m.record_use("p1")
        m.record_use("p1")
        m.record_success("p1")
        m.record_failure("p1")
        m.record_failure("p1")
        snap = m.snapshot()
        self.assertEqual(snap["p1"]["use_count"], 2)
        self.assertEqual(snap["p1"]["success_count"], 1)
        self.assertEqual(snap["p1"]["failure_count"], 2)

    def test_middleware_records_use_success_failure(self):
        mw = ProxyMiddleware()
        req = MagicMock()
        req.meta = {"proxy_level": "datacenter"}
        mw.process_request(req, MagicMock())
        proxy = req.meta.get("proxy")
        self.assertIsNotNone(proxy)
        resp_ok = MagicMock()
        resp_ok.status = 200
        mw.process_response(req, resp_ok, MagicMock())
        resp_other = MagicMock()
        resp_other.status = 500
        mw.process_response(req, resp_other, MagicMock())
        resp_fail = MagicMock()
        resp_fail.status = 403
        mw.process_response(req, resp_fail, MagicMock())
        snap = mw.metrics.snapshot()
        self.assertEqual(snap[proxy]["use_count"], 1)
        self.assertEqual(snap[proxy]["success_count"], 2)
        self.assertEqual(snap[proxy]["failure_count"], 1)

    def test_snapshot_format(self):
        m = ProxyMetrics()
        m.record_use("p1")
        m.record_success("p1")
        m.record_failure("p1")
        snap = m.snapshot()
        self.assertIsInstance(snap, dict)
        self.assertIn("p1", snap)
        self.assertEqual(set(snap["p1"].keys()), {"use_count", "success_count", "failure_count"})


if __name__ == "__main__":
    unittest.main()
