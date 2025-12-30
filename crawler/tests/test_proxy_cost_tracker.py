import unittest
from crawler.models.proxy_usage_record import ProxyUsageRecord
from crawler.services.proxy_cost_tracker import ProxyCostTracker
from crawler.proxy.proxy_manager import ProxyManager


class TestProxyCostTracker(unittest.TestCase):
    def setUp(self):
        ProxyCostTracker().clear()

    def test_model_negative_cost_raises(self):
        with self.assertRaises(ValueError):
            ProxyUsageRecord("unknown", "datacenter", "datacenter", -0.01, "2025-01-01T00:00:00")

    def test_tracker_singleton_and_filter(self):
        t1 = ProxyCostTracker()
        t2 = ProxyCostTracker()
        r = ProxyUsageRecord("s1", "datacenter", "datacenter", 0.01, "2025-01-01T00:00:00")
        t1.record(r)
        self.assertEqual(len(t2.list()), 1)
        self.assertEqual(len(t2.list("s1")), 1)
        self.assertEqual(len(t2.list("s2")), 0)

    def test_clear(self):
        t = ProxyCostTracker()
        t.record(ProxyUsageRecord("s1", "datacenter", "datacenter", 0.01, "2025-01-01T00:00:00"))
        t.clear()
        self.assertEqual(len(t.list()), 0)

    def test_integration_proxy_manager_records_cost(self):
        pm = ProxyManager()
        t = ProxyCostTracker()
        self.assertEqual(len(t.list()), 0)
        pm.get_proxy("site_pm", "datacenter")
        recs = t.list()
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0].site_id, "site_pm")
        self.assertEqual(recs[0].provider, "datacenter")
        self.assertEqual(recs[0].cost, 0.01)


if __name__ == "__main__":
    unittest.main()
