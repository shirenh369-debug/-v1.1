import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta
from crawler.services.strategy_health import evaluate_strategy_health
from crawler.models.strategy_execution_log import StrategyExecutionLog


class TestStrategyHealth(unittest.TestCase):
    @patch("crawler.services.strategy_health.RecommendationStore")
    @patch("crawler.services.strategy_health.StrategyExecutionAudit")
    @patch("crawler.services.strategy_health.datetime")
    def test_empty_data(self, mock_dt, mock_audit, mock_store):
        mock_dt.now.return_value = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        mock_store.return_value.list.return_value = []
        mock_audit.return_value.list.return_value = []
        rep = evaluate_strategy_health()
        self.assertEqual(rep["total_recommendations"], 0)
        self.assertEqual(rep["auto_applied"], 0)
        self.assertEqual(rep["manual_applied"], 0)
        self.assertEqual(rep["skipped"], 0)
        self.assertEqual(rep["failed"], 0)
        self.assertEqual(rep["auto_apply_ratio"], 0.0)
        self.assertEqual(rep["failure_ratio"], 0.0)
        self.assertEqual(rep["high_risk_sites"], [])

    @patch("crawler.services.strategy_health.RecommendationStore")
    @patch("crawler.services.strategy_health.StrategyExecutionAudit")
    @patch("crawler.services.strategy_health.datetime")
    def test_counts_and_ratios(self, mock_dt, mock_audit, mock_store):
        mock_dt.now.return_value = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        mock_store.return_value.list.return_value = [1, 2, 3, 4, 5]
        logs = [
            StrategyExecutionLog("s1", "proxy_level", "none", "datacenter", "auto", "applied", "ok", "2025-01-02T10:00:00"),
            StrategyExecutionLog("s2", "proxy_level", "datacenter", "residential", "manual", "applied", "ok", "2025-01-02T09:00:00"),
            StrategyExecutionLog("s3", "proxy_level", "none", "datacenter", "auto", "skipped", "x", "2025-01-02T08:00:00"),
            StrategyExecutionLog("s4", "proxy_level", "none", "datacenter", "auto", "failed", "err", "2025-01-02T07:00:00"),
            StrategyExecutionLog("s5", "proxy_level", "none", "datacenter", "auto", "applied", "ok", "2025-01-01T07:00:00"),
        ]
        mock_audit.return_value.list.return_value = logs
        rep = evaluate_strategy_health()
        self.assertEqual(rep["total_recommendations"], 5)
        self.assertEqual(rep["auto_applied"], 2)
        self.assertEqual(rep["manual_applied"], 1)
        self.assertEqual(rep["skipped"], 1)
        self.assertEqual(rep["failed"], 1)
        self.assertAlmostEqual(rep["auto_apply_ratio"], 2 / 5)
        self.assertAlmostEqual(rep["failure_ratio"], 1 / 5)

    @patch("crawler.services.strategy_health.RecommendationStore")
    @patch("crawler.services.strategy_health.StrategyExecutionAudit")
    @patch("crawler.services.strategy_health.datetime")
    def test_high_risk_detection(self, mock_dt, mock_audit, mock_store):
        now = datetime(2025, 1, 2, 12, 0, 0)
        mock_dt.now.return_value = now
        mock_dt.strptime.side_effect = lambda s, fmt: datetime.strptime(s, fmt)
        mock_store.return_value.list.return_value = [1, 2]
        # X has 2 applied within 24h
        x1 = (now - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S")
        x2 = (now - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%S")
        # Y has one within 24h and one older
        y1 = (now - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S")
        y2 = (now - timedelta(hours=25)).strftime("%Y-%m-%dT%H:%M:%S")
        # Z skipped many times
        logs = [
            StrategyExecutionLog("X", "proxy_level", "none", "datacenter", "auto", "applied", "ok", x1),
            StrategyExecutionLog("X", "proxy_level", "none", "datacenter", "auto", "applied", "ok", x2),
            StrategyExecutionLog("Y", "proxy_level", "none", "datacenter", "auto", "applied", "ok", y1),
            StrategyExecutionLog("Y", "proxy_level", "none", "datacenter", "auto", "applied", "ok", y2),
            StrategyExecutionLog("Z", "proxy_level", "none", "datacenter", "auto", "skipped", "x", x1),
            StrategyExecutionLog("Z", "proxy_level", "none", "datacenter", "auto", "skipped", "x", x1),
        ]
        mock_audit.return_value.list.return_value = logs
        rep = evaluate_strategy_health()
        self.assertEqual(set(rep["high_risk_sites"]), {"X"})


if __name__ == "__main__":
    unittest.main()

