import unittest
from unittest.mock import patch
from crawler.models.proxy_usage_record import ProxyUsageRecord
from crawler.services.proxy_effectiveness import evaluate_proxy_effectiveness


class TestProxyEffectiveness(unittest.TestCase):
    @patch("crawler.services.proxy_effectiveness.ProxyCostTracker")
    @patch("crawler.services.proxy_effectiveness.get_proxy_metrics_snapshot")
    def test_empty_data(self, mock_snap, mock_tracker):
        mock_tracker.return_value.list.return_value = []
        res = evaluate_proxy_effectiveness("site_a")
        self.assertEqual(res["site_id"], "site_a")
        self.assertEqual(res["proxy_level"], "none")
        self.assertEqual(res["total_cost"], 0.0)
        self.assertEqual(res["use"], 0)
        self.assertEqual(res["success"], 0)
        self.assertEqual(res["failure"], 0)
        self.assertEqual(res["avg_cost_per_request"], 0.0)
        self.assertEqual(res["success_rate"], 0.0)
        self.assertEqual(res["cost_per_success"], 0.0)

    @patch("crawler.services.proxy_effectiveness.ProxyCostTracker")
    @patch("crawler.services.proxy_effectiveness.get_proxy_metrics_snapshot")
    def test_calculation_logic(self, mock_snap, mock_tracker):
        records = [ProxyUsageRecord("site_b", "residential", "residential", 0.5, "2025-01-01T00:00:00") for _ in range(10)]
        mock_tracker.return_value.list.return_value = records
        mock_snap.return_value = {
            "http://res.proxy.1:8000": {"use_count": 50, "success_count": 40, "failure_count": 10},
            "http://res.proxy.2:8000": {"use_count": 50, "success_count": 40, "failure_count": 10},
            "http://dc.proxy.1:8000": {"use_count": 10, "success_count": 9, "failure_count": 1},
        }
        res = evaluate_proxy_effectiveness("site_b")
        self.assertEqual(res["proxy_level"], "residential")
        self.assertEqual(res["total_cost"], 5.0)
        self.assertEqual(res["use"], 100)
        self.assertEqual(res["success"], 80)
        self.assertEqual(res["failure"], 20)
        self.assertEqual(res["success_rate"], 0.8)
        self.assertEqual(res["cost_per_success"], 5.0 / 80)
        self.assertEqual(res["avg_cost_per_request"], 5.0 / 100)

    @patch("crawler.services.proxy_effectiveness.ProxyCostTracker")
    @patch("crawler.services.proxy_effectiveness.get_proxy_metrics_snapshot")
    def test_zero_division(self, mock_snap, mock_tracker):
        records = [ProxyUsageRecord("site_c", "datacenter", "datacenter", 1.0, "2025-01-01T00:00:00")]
        mock_tracker.return_value.list.return_value = records
        mock_snap.return_value = {
            "http://dc.proxy.1:8000": {"use_count": 10, "success_count": 0, "failure_count": 10}
        }
        res = evaluate_proxy_effectiveness("site_c")
        self.assertEqual(res["success_rate"], 0.0)
        self.assertEqual(res["cost_per_success"], 0.0)


if __name__ == "__main__":
    unittest.main()

