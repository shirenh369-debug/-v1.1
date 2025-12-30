import unittest
from unittest.mock import patch
from datetime import datetime, timedelta
from crawler.services.site_anomaly_detector import detect_site_anomalies


class DummyCtx:
    def __init__(self, request_count=0, failure_count=0):
        self.request_count = request_count
        self.failure_count = failure_count


class DummyLog:
    def __init__(self, site_id, executed_at, result="applied"):
        self.site_id = site_id
        self.executed_at = executed_at
        self.result = result


class TestSiteAnomalyDetector(unittest.TestCase):
    @patch("crawler.services.site_anomaly_detector.StrategyExecutionAudit")
    @patch("crawler.services.site_anomaly_detector.evaluate_proxy_effectiveness")
    @patch("crawler.services.site_anomaly_detector.RuntimeManager")
    @patch("crawler.services.site_anomaly_detector.datetime")
    def test_empty(self, mock_dt, mock_mgr, mock_eff, mock_audit):
        mock_dt.now.return_value = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        mock_mgr.return_value._contexts = {}
        mock_eff.return_value = {"cost_per_success": 0.0, "success": 0}
        mock_audit.return_value.list.return_value = []
        out = detect_site_anomalies()
        self.assertEqual(out["high_failure_sites"], [])
        self.assertEqual(out["high_cost_sites"], [])
        self.assertEqual(out["frequent_change_sites"], [])

    @patch("crawler.services.site_anomaly_detector.StrategyExecutionAudit")
    @patch("crawler.services.site_anomaly_detector.evaluate_proxy_effectiveness")
    @patch("crawler.services.site_anomaly_detector.RuntimeManager")
    @patch("crawler.services.site_anomaly_detector.datetime")
    def test_high_failure(self, mock_dt, mock_mgr, mock_eff, mock_audit):
        mock_dt.now.return_value = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        mock_mgr.return_value._contexts = {"s1": DummyCtx(100, 60)}
        mock_eff.return_value = {"cost_per_success": 0.0, "success": 0}
        mock_audit.return_value.list.return_value = []
        out = detect_site_anomalies()
        self.assertIn("s1", out["high_failure_sites"])

    @patch("crawler.services.site_anomaly_detector.StrategyExecutionAudit")
    @patch("crawler.services.site_anomaly_detector.evaluate_proxy_effectiveness")
    @patch("crawler.services.site_anomaly_detector.RuntimeManager")
    @patch("crawler.services.site_anomaly_detector.datetime")
    def test_high_cost(self, mock_dt, mock_mgr, mock_eff, mock_audit):
        mock_dt.now.return_value = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        mock_mgr.return_value._contexts = {"s2": DummyCtx(10, 1)}
        mock_eff.return_value = {"cost_per_success": 2.0, "success": 10}
        mock_audit.return_value.list.return_value = []
        out = detect_site_anomalies()
        self.assertIn("s2", out["high_cost_sites"])

    @patch("crawler.services.site_anomaly_detector.StrategyExecutionAudit")
    @patch("crawler.services.site_anomaly_detector.evaluate_proxy_effectiveness")
    @patch("crawler.services.site_anomaly_detector.RuntimeManager")
    @patch("crawler.services.site_anomaly_detector.datetime")
    def test_frequent_change(self, mock_dt, mock_mgr, mock_eff, mock_audit):
        now = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.now.return_value = now
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        mock_mgr.return_value._contexts = {"s3": DummyCtx(10, 1)}
        mock_eff.return_value = {"cost_per_success": 0.0, "success": 0}
        logs = [
            DummyLog("s3", (now - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S")),
            DummyLog("s3", (now - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%S")),
            DummyLog("s3", (now - timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%S")),
        ]
        mock_audit.return_value.list.return_value = logs
        out = detect_site_anomalies()
        self.assertIn("s3", out["frequent_change_sites"])

    @patch("crawler.services.site_anomaly_detector.StrategyExecutionAudit")
    @patch("crawler.services.site_anomaly_detector.evaluate_proxy_effectiveness")
    @patch("crawler.services.site_anomaly_detector.RuntimeManager")
    @patch("crawler.services.site_anomaly_detector.datetime")
    def test_mixed_anomalies(self, mock_dt, mock_mgr, mock_eff, mock_audit):
        now = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.now.return_value = now
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        mock_mgr.return_value._contexts = {"s4": DummyCtx(100, 50)}
        mock_eff.return_value = {"cost_per_success": 2.5, "success": 20}
        logs = [
            DummyLog("s4", (now - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S")),
            DummyLog("s4", (now - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%S")),
            DummyLog("s4", (now - timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%S")),
        ]
        mock_audit.return_value.list.return_value = logs
        out = detect_site_anomalies()
        self.assertIn("s4", out["high_failure_sites"])
        self.assertIn("s4", out["high_cost_sites"])
        self.assertIn("s4", out["frequent_change_sites"])

    @patch("crawler.services.site_anomaly_detector.StrategyExecutionAudit")
    @patch("crawler.services.site_anomaly_detector.evaluate_proxy_effectiveness")
    @patch("crawler.services.site_anomaly_detector.RuntimeManager")
    @patch("crawler.services.site_anomaly_detector.datetime")
    def test_threshold_boundaries(self, mock_dt, mock_mgr, mock_eff, mock_audit):
        now = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.now.return_value = now
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        mock_mgr.return_value._contexts = {"s5": DummyCtx(50, 25)}
        mock_eff.return_value = {"cost_per_success": 2.0, "success": 10}
        logs = [
            DummyLog("s5", (now - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S")),
            DummyLog("s5", (now - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%S")),
            DummyLog("s5", (now - timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%S")),
        ]
        mock_audit.return_value.list.return_value = logs
        out = detect_site_anomalies()
        self.assertIn("s5", out["high_failure_sites"])
        self.assertIn("s5", out["high_cost_sites"])
        self.assertIn("s5", out["frequent_change_sites"])


if __name__ == "__main__":
    unittest.main()

