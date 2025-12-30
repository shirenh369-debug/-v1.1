import unittest
from unittest.mock import patch
from datetime import datetime, timedelta
from crawler.services.strategy_confidence import evaluate_threshold_confidence


class DummyLog:
    def __init__(self, site_id, executed_at, reason, from_level, to_level):
        self.site_id = site_id
        self.executed_at = executed_at
        self.reason = reason
        self.recommendation_type = "proxy_level"
        self.result = "applied"
        self.from_level = from_level
        self.to_level = to_level


def make_snapshot(success_rate: float, total_use: int = 100):
    success = int(success_rate * total_use)
    return {"a": {"use_count": total_use, "success_count": success}}


class TestStrategyConfidence(unittest.TestCase):
    @patch("crawler.services.strategy_confidence.learn_failure_rate_threshold", return_value=0.3)
    @patch("crawler.services.strategy_confidence.get_proxy_metrics_snapshot")
    @patch("crawler.services.strategy_confidence.StrategyExecutionAudit")
    @patch("crawler.services.strategy_confidence.datetime")
    def test_low_confidence_samples(self, mock_dt, mock_audit, mock_snap, mock_learn):
        now = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.now.return_value = now
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        logs = [
            DummyLog("sA", now.strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.5", "datacenter", "residential"),
            DummyLog("sA", (now - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.4", "none", "datacenter"),
        ]
        mock_audit.return_value.list.return_value = logs
        mock_snap.return_value = make_snapshot(0.7)
        out = evaluate_threshold_confidence("sA")
        self.assertEqual(out["confidence"], "low")

    @patch("crawler.services.strategy_confidence.learn_failure_rate_threshold", return_value=0.3)
    @patch("crawler.services.strategy_confidence.get_proxy_metrics_snapshot")
    @patch("crawler.services.strategy_confidence.StrategyExecutionAudit")
    @patch("crawler.services.strategy_confidence.datetime")
    def test_medium_confidence(self, mock_dt, mock_audit, mock_snap, mock_learn):
        now = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.now.return_value = now
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        logs = [
            DummyLog("sB", (now - timedelta(days=5)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.4", "datacenter", "residential"),
            DummyLog("sB", (now - timedelta(days=4)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.6", "datacenter", "residential"),
            DummyLog("sB", (now - timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.45", "none", "datacenter"),
            DummyLog("sB", (now - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.7", "none", "datacenter"),
        ]
        mock_audit.return_value.list.return_value = logs
        mock_snap.return_value = make_snapshot(0.7)
        out = evaluate_threshold_confidence("sB")
        self.assertEqual(out["sample_count"], 4)
        self.assertEqual(out["confidence"], "medium")

    @patch("crawler.services.strategy_confidence.learn_failure_rate_threshold", return_value=0.3)
    @patch("crawler.services.strategy_confidence.get_proxy_metrics_snapshot")
    @patch("crawler.services.strategy_confidence.StrategyExecutionAudit")
    @patch("crawler.services.strategy_confidence.datetime")
    def test_high_confidence(self, mock_dt, mock_audit, mock_snap, mock_learn):
        now = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.now.return_value = now
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        logs = [
            DummyLog("sC", (now - timedelta(days=10)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.5", "datacenter", "residential"),
            DummyLog("sC", (now - timedelta(days=9)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.55", "datacenter", "residential"),
            DummyLog("sC", (now - timedelta(days=8)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.5", "none", "datacenter"),
            DummyLog("sC", (now - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.55", "none", "datacenter"),
            DummyLog("sC", (now - timedelta(days=6)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.5", "datacenter", "residential"),
        ]
        mock_audit.return_value.list.return_value = logs
        mock_snap.return_value = make_snapshot(0.8)
        out = evaluate_threshold_confidence("sC")
        self.assertEqual(out["sample_count"], 5)
        self.assertEqual(out["confidence"], "high")

    @patch("crawler.services.strategy_confidence.learn_failure_rate_threshold", return_value=0.3)
    @patch("crawler.services.strategy_confidence.get_proxy_metrics_snapshot")
    @patch("crawler.services.strategy_confidence.StrategyExecutionAudit")
    @patch("crawler.services.strategy_confidence.datetime")
    def test_cold_start(self, mock_dt, mock_audit, mock_snap, mock_learn):
        now = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.now.return_value = now
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        logs = [
            DummyLog("sD", (now - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.2", "none", "datacenter")
            for _ in range(10)
        ]
        mock_audit.return_value.list.return_value = logs
        mock_snap.return_value = make_snapshot(1.0)
        out = evaluate_threshold_confidence("sD")
        self.assertEqual(out["confidence"], "low")

    @patch("crawler.services.strategy_confidence.learn_failure_rate_threshold", return_value=0.3)
    @patch("crawler.services.strategy_confidence.get_proxy_metrics_snapshot")
    @patch("crawler.services.strategy_confidence.StrategyExecutionAudit")
    @patch("crawler.services.strategy_confidence.datetime")
    def test_isolation(self, mock_dt, mock_audit, mock_snap, mock_learn):
        now = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.now.return_value = now
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        # Only logs for sE are provided
        logs = [
            DummyLog("sE", (now - timedelta(days=5)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.5", "none", "datacenter"),
            DummyLog("sE", (now - timedelta(days=4)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.4", "none", "datacenter"),
            DummyLog("sE", (now - timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%S"), "Success rate: 0.6", "datacenter", "residential"),
        ]
        mock_audit.return_value.list.return_value = logs
        mock_snap.return_value = make_snapshot(0.7)
        out = evaluate_threshold_confidence("sE")
        self.assertEqual(out["sample_count"], 3)
        self.assertIn(out["confidence"], {"medium", "low", "high"})


if __name__ == "__main__":
    unittest.main()
