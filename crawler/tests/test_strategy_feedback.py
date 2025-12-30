import unittest
from unittest.mock import patch
from datetime import datetime, timedelta
from crawler.models.strategy_execution_log import StrategyExecutionLog
from crawler.models.proxy_usage_record import ProxyUsageRecord
from crawler.services.strategy_feedback import evaluate_strategy_feedback, WINDOW_SIZE


class TestStrategyFeedback(unittest.TestCase):
    @patch("crawler.services.strategy_feedback.StrategyExecutionAudit")
    @patch("crawler.services.strategy_feedback.ProxyCostTracker")
    def test_no_history(self, mock_tracker, mock_audit):
        mock_audit.return_value.list.return_value = []
        mock_tracker.return_value.list.return_value = []
        res = evaluate_strategy_feedback("site_x")
        self.assertFalse(res["regression"])
        self.assertEqual(res["status"], "no_upgrade_history")

    @patch("crawler.services.strategy_feedback.StrategyExecutionAudit")
    @patch("crawler.services.strategy_feedback.ProxyCostTracker")
    def test_not_enough_data(self, mock_tracker, mock_audit):
        now = datetime(2025, 1, 2, 12, 0, 0).strftime("%Y-%m-%dT%H:%M:%S")
        log = StrategyExecutionLog("site_x", "proxy_level", "none", "datacenter", "auto", "applied", "ok", now)
        mock_audit.return_value.list.return_value = [log]
        # provide fewer than WINDOW_SIZE records
        recs = [ProxyUsageRecord("site_x", "datacenter", "datacenter", 0.01, now)]
        mock_tracker.return_value.list.return_value = recs
        res = evaluate_strategy_feedback("site_x")
        self.assertFalse(res["regression"])
        self.assertEqual(res["status"], "insufficient_data")

    @patch("crawler.services.strategy_feedback._calculate_metrics")
    @patch("crawler.services.strategy_feedback.StrategyExecutionAudit")
    @patch("crawler.services.strategy_feedback.ProxyCostTracker")
    def test_regression_success_drop(self, mock_tracker, mock_audit, mock_calc):
        cutoff = datetime(2025, 1, 2, 12, 0, 0).strftime("%Y-%m-%dT%H:%M:%S")
        log = StrategyExecutionLog("site_x", "proxy_level", "none", "datacenter", "auto", "applied", "ok", cutoff)
        mock_audit.return_value.list.return_value = [log]
        # create enough records around cutoff
        before = [
            ProxyUsageRecord("site_x", "datacenter", "datacenter", 0.01, (datetime(2025,1,2,11,0,0) - timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S"))
            for i in range(WINDOW_SIZE)
        ]
        after = [
            ProxyUsageRecord("site_x", "datacenter", "datacenter", 0.01, (datetime(2025,1,2,13,0,0) + timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S"))
            for i in range(WINDOW_SIZE)
        ]
        mock_tracker.return_value.list.return_value = before + after
        # mock metrics: before success higher than after
        def side_effect(arg):
            if arg[0].used_at < cutoff:
                return {"avg_cost": 1.0, "success_rate": 0.8, "cost_per_success": 1.25}
            return {"avg_cost": 1.0, "success_rate": 0.7, "cost_per_success": 1.30}
        mock_calc.side_effect = side_effect
        res = evaluate_strategy_feedback("site_x")
        self.assertTrue(res["regression"])

    @patch("crawler.services.strategy_feedback._calculate_metrics")
    @patch("crawler.services.strategy_feedback.StrategyExecutionAudit")
    @patch("crawler.services.strategy_feedback.ProxyCostTracker")
    def test_regression_cost_spike(self, mock_tracker, mock_audit, mock_calc):
        cutoff = datetime(2025, 1, 2, 12, 0, 0).strftime("%Y-%m-%dT%H:%M:%S")
        log = StrategyExecutionLog("site_y", "proxy_level", "none", "datacenter", "auto", "applied", "ok", cutoff)
        mock_audit.return_value.list.return_value = [log]
        before = [
            ProxyUsageRecord("site_y", "datacenter", "datacenter", 0.01, (datetime(2025,1,2,11,0,0) - timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S"))
            for i in range(WINDOW_SIZE)
        ]
        after = [
            ProxyUsageRecord("site_y", "datacenter", "datacenter", 0.01, (datetime(2025,1,2,13,0,0) + timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S"))
            for i in range(WINDOW_SIZE)
        ]
        mock_tracker.return_value.list.return_value = before + after
        def side_effect(arg):
            if arg[0].site_id == "site_y" and arg[0].used_at < cutoff:
                return {"avg_cost": 1.0, "success_rate": 0.8, "cost_per_success": 1.0}
            return {"avg_cost": 1.0, "success_rate": 0.8, "cost_per_success": 1.5}
        mock_calc.side_effect = side_effect
        res = evaluate_strategy_feedback("site_y")
        self.assertTrue(res["regression"])

    @patch("crawler.services.strategy_feedback._calculate_metrics")
    @patch("crawler.services.strategy_feedback.StrategyExecutionAudit")
    @patch("crawler.services.strategy_feedback.ProxyCostTracker")
    def test_improvement(self, mock_tracker, mock_audit, mock_calc):
        cutoff = datetime(2025, 1, 2, 12, 0, 0).strftime("%Y-%m-%dT%H:%M:%S")
        log = StrategyExecutionLog("site_z", "proxy_level", "none", "datacenter", "auto", "applied", "ok", cutoff)
        mock_audit.return_value.list.return_value = [log]
        before = [
            ProxyUsageRecord("site_z", "datacenter", "datacenter", 0.01, (datetime(2025,1,2,11,0,0) - timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S"))
            for i in range(WINDOW_SIZE)
        ]
        after = [
            ProxyUsageRecord("site_z", "datacenter", "datacenter", 0.01, (datetime(2025,1,2,13,0,0) + timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S"))
            for i in range(WINDOW_SIZE)
        ]
        mock_tracker.return_value.list.return_value = before + after
        def side_effect(arg):
            if arg[0].site_id == "site_z" and arg[0].used_at < cutoff:
                return {"avg_cost": 1.0, "success_rate": 0.5, "cost_per_success": 2.0}
            return {"avg_cost": 1.0, "success_rate": 0.9, "cost_per_success": 1.1}
        mock_calc.side_effect = side_effect
        res = evaluate_strategy_feedback("site_z")
        self.assertFalse(res["regression"])


if __name__ == "__main__":
    unittest.main()
