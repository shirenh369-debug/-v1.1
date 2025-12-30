import unittest
from crawler.services.proxy_metrics import ProxyMetrics
from crawler.services.diagnostics import get_proxy_metrics_snapshot


class TestProxyDiagnostics(unittest.TestCase):
    def setUp(self):
        ProxyMetrics._stats.clear()

    def test_singleton_data_visible_in_snapshot(self):
        m1 = ProxyMetrics()
        m1.record_use("p1")
        m1.record_success("p1")
        snap = get_proxy_metrics_snapshot()
        self.assertIn("p1", snap)
        self.assertEqual(snap["p1"]["use_count"], 1)
        self.assertEqual(snap["p1"]["success_count"], 1)
        self.assertEqual(snap["p1"]["failure_count"], 0)

    def test_snapshot_is_readonly(self):
        m1 = ProxyMetrics()
        m1.record_use("p2")
        snap = get_proxy_metrics_snapshot()
        snap["p2"]["use_count"] = 999
        snap["hacked"] = {"use_count": 1, "success_count": 1, "failure_count": 1}
        snap2 = get_proxy_metrics_snapshot()
        self.assertEqual(snap2["p2"]["use_count"], 1)
        self.assertNotIn("hacked", snap2)

    def test_empty_state_returns_empty_dict(self):
        ProxyMetrics._stats.clear()
        snap = get_proxy_metrics_snapshot()
        self.assertEqual(snap, {})


if __name__ == "__main__":
    unittest.main()

