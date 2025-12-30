import unittest
from unittest.mock import patch
from datetime import datetime, timedelta
from crawler.services.strategy_threshold_learner import learn_failure_rate_threshold


class DummyLog:
    def __init__(self, executed_at, reason, from_level, to_level):
        self.site_id = "s"
        self.executed_at = executed_at
        self.reason = reason
        self.recommendation_type = "proxy_level"
        self.result = "applied"
        self.from_level = from_level
        self.to_level = to_level


class TestStrategyThresholdLearner(unittest.TestCase):
    @patch("crawler.services.strategy_threshold_learner.get_proxy_metrics_snapshot")
    @patch("crawler.services.strategy_threshold_learner.StrategyExecutionAudit")
    def test_insufficient_samples(self, mock_audit, mock_snap):
        mock_audit.return_value.list.return_value = []
        mock_snap.return_value = {}
        self.assertEqual(learn_failure_rate_threshold("s"), 0.3)

    @patch("crawler.services.strategy_threshold_learner.get_proxy_metrics_snapshot")
    @patch("crawler.services.strategy_threshold_learner.StrategyExecutionAudit")
    def test_no_improvement(self, mock_audit, mock_snap):
        now = datetime(2025, 1, 2, 12, 0, 0)
        logs = [
            DummyLog(now.strftime("%Y-%m-%dT%H:%M:%S"), "Failure rate: 0.4; Success rate: 0.7", "datacenter", "residential")
        ]
        mock_audit.return_value.list.return_value = logs
        mock_snap.return_value = {
            "a": {"use_count": 10, "success_count": 8},
            "b": {"use_count": 10, "success_count": 7},
        }  # current_rate = 0.75; improvement 0.05 < 0.2
        self.assertEqual(learn_failure_rate_threshold("s"), 0.3)

    @patch("crawler.services.strategy_threshold_learner.get_proxy_metrics_snapshot")
    @patch("crawler.services.strategy_threshold_learner.StrategyExecutionAudit")
    def test_learn_success(self, mock_audit, mock_snap):
        now = datetime(2025, 1, 2, 12, 0, 0)
        l1 = DummyLog(now.strftime("%Y-%m-%dT%H:%M:%S"), "Failure rate: 0.4, Success rate: 0.5", "datacenter", "residential")
        l2 = DummyLog((now - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%S"), "Failure rate: 0.35, Success rate: 0.6", "datacenter", "residential")
        mock_audit.return_value.list.return_value = [l1, l2]
        mock_snap.return_value = {
            "a": {"use_count": 50, "success_count": 40},
            "b": {"use_count": 50, "success_count": 40},
        }  # current_rate = 0.8
        self.assertEqual(learn_failure_rate_threshold("s"), 0.35)

    @patch("crawler.services.strategy_threshold_learner.get_proxy_metrics_snapshot")
    @patch("crawler.services.strategy_threshold_learner.StrategyExecutionAudit")
    def test_regex_parsing(self, mock_audit, mock_snap):
        now = datetime(2025, 1, 2, 12, 0, 0)
        l = DummyLog(now.strftime("%Y-%m-%dT%H:%M:%S"), "xx Failure rate: 0.42 ; Success rate: 0.58 yy", "none", "datacenter")
        mock_audit.return_value.list.return_value = [l]
        mock_snap.return_value = {
            "a": {"use_count": 50, "success_count": 45},
            "b": {"use_count": 50, "success_count": 45},
        }  # current_rate = 0.9; improvement 0.32
        self.assertAlmostEqual(learn_failure_rate_threshold("s"), 0.42)


if __name__ == "__main__":
    unittest.main()
