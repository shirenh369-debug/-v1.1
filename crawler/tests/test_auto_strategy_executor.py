import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta
from crawler.models.strategy_recommendation import StrategyRecommendation
from crawler.services.auto_strategy_executor import auto_apply_proxy_recommendations
from crawler.services.strategy_execution_audit import StrategyExecutionAudit
from crawler.services.diagnostics import get_strategy_execution_logs


class TestAutoStrategyExecutor(unittest.TestCase):
    def make_rec(self, cur, rec, site="s1"):
        return StrategyRecommendation(site, cur, rec, "auto", "2025-01-01")

    @patch("crawler.services.auto_strategy_executor.apply_recommendation")
    @patch("crawler.services.auto_strategy_executor.get_website_profile")
    @patch("crawler.services.auto_strategy_executor.get_proxy_metrics_snapshot")
    @patch("crawler.services.auto_strategy_executor.RecommendationStore")
    def test_path_safety_check(self, mock_store, mock_snap, mock_prof, mock_apply):
        mock_store.return_value.list.return_value = [
            self.make_rec("datacenter", "residential")
        ]
        mock_snap.return_value = {}
        mock_prof.return_value = MagicMock(last_strategy_update_at="")
        res = auto_apply_proxy_recommendations()
        self.assertEqual(res, [])
        mock_apply.assert_not_called()

    @patch("crawler.services.auto_strategy_executor.apply_recommendation")
    @patch("crawler.services.auto_strategy_executor.get_website_profile")
    @patch("crawler.services.auto_strategy_executor.get_proxy_metrics_snapshot")
    @patch("crawler.services.auto_strategy_executor.RecommendationStore")
    def test_metrics_threshold(self, mock_store, mock_snap, mock_prof, mock_apply):
        mock_store.return_value.list.return_value = [self.make_rec("none", "datacenter")]
        mock_prof.return_value = MagicMock(last_strategy_update_at="")
        # use=49 fails
        mock_snap.return_value = {
            "http://dc.proxy.1:8000": {"use_count": 30, "failure_count": 12},
            "http://dc.proxy.2:8000": {"use_count": 19, "failure_count": 8},
        }
        res = auto_apply_proxy_recommendations()
        self.assertEqual(res, [])
        mock_apply.assert_not_called()
        logs = get_strategy_execution_logs()
        self.assertTrue(any(l["result"] == "skipped" for l in logs))
        # use=50 pass with failure_rate=20/50=0.4
        mock_snap.return_value = {
            "http://dc.proxy.1:8000": {"use_count": 30, "failure_count": 12},
            "http://dc.proxy.2:8000": {"use_count": 20, "failure_count": 8},
        }
        res = auto_apply_proxy_recommendations()
        self.assertEqual(len(res), 1)
        mock_apply.assert_called_once()
        logs = get_strategy_execution_logs()
        self.assertTrue(any(l["result"] == "applied" for l in logs))

    @patch("crawler.services.auto_strategy_executor.apply_recommendation")
    @patch("crawler.services.auto_strategy_executor.get_website_profile")
    @patch("crawler.services.auto_strategy_executor.get_proxy_metrics_snapshot")
    @patch("crawler.services.auto_strategy_executor.RecommendationStore")
    def test_cooldown_check(self, mock_store, mock_snap, mock_prof, mock_apply):
        mock_store.return_value.list.return_value = [self.make_rec("none", "datacenter", site="s2")]
        mock_snap.return_value = {
            "http://dc.proxy.1:8000": {"use_count": 30, "failure_count": 12},
            "http://dc.proxy.2:8000": {"use_count": 20, "failure_count": 8},
        }
        # 1 hour ago -> fail
        recent = (datetime.now() - timedelta(hours=1)).isoformat(timespec="seconds")
        mock_prof.return_value = MagicMock(last_strategy_update_at=recent)
        res = auto_apply_proxy_recommendations()
        self.assertEqual(res, [])
        mock_apply.assert_not_called()
        # 25 hours ago -> pass
        old = (datetime.now() - timedelta(hours=25)).isoformat(timespec="seconds")
        mock_prof.return_value = MagicMock(last_strategy_update_at=old)
        res = auto_apply_proxy_recommendations()
        self.assertEqual(len(res), 1)
        mock_apply.assert_called_once()

    @patch("crawler.services.auto_strategy_executor.apply_recommendation")
    @patch("crawler.services.auto_strategy_executor.get_website_profile")
    @patch("crawler.services.auto_strategy_executor.get_proxy_metrics_snapshot")
    @patch("crawler.services.auto_strategy_executor.RecommendationStore")
    def test_none_to_dc_pass(self, mock_store, mock_snap, mock_prof, mock_apply):
        mock_store.return_value.list.return_value = [self.make_rec("none", "datacenter", site="s3")]
        mock_prof.return_value = MagicMock(last_strategy_update_at="")
        # Provide 'none' aggregated via all proxies path to meet thresholds
        mock_snap.return_value = {
            "http://dc.proxy.1:8000": {"use_count": 30, "failure_count": 12},
            "http://res.proxy.1:8000": {"use_count": 20, "failure_count": 8},
        }
        res = auto_apply_proxy_recommendations()
        self.assertEqual(len(res), 1)
        mock_apply.assert_called_once()

    @patch("crawler.services.auto_strategy_executor.apply_recommendation")
    @patch("crawler.services.auto_strategy_executor.get_website_profile")
    @patch("crawler.services.auto_strategy_executor.get_proxy_metrics_snapshot")
    @patch("crawler.services.auto_strategy_executor.RecommendationStore")
    def test_success_returns_list(self, mock_store, mock_snap, mock_prof, mock_apply):
        mock_store.return_value.list.return_value = [
            self.make_rec("none", "datacenter", site="s4"),
            self.make_rec("none", "datacenter", site="s5"),
        ]
        mock_prof.return_value = MagicMock(last_strategy_update_at="")
        mock_snap.return_value = {
            "http://dc.proxy.1:8000": {"use_count": 40, "failure_count": 16},
            "http://dc.proxy.2:8000": {"use_count": 20, "failure_count": 8},
        }
        res = auto_apply_proxy_recommendations()
        self.assertEqual(len(res), 2)
        self.assertTrue(all(isinstance(r, StrategyRecommendation) for r in res))
        self.assertEqual(mock_apply.call_count, 2)
        logs = get_strategy_execution_logs()
        self.assertTrue(any(l["result"] == "applied" for l in logs))

    @patch("crawler.services.auto_strategy_executor.apply_recommendation", side_effect=Exception("boom"))
    @patch("crawler.services.auto_strategy_executor.get_website_profile")
    @patch("crawler.services.auto_strategy_executor.get_proxy_metrics_snapshot")
    @patch("crawler.services.auto_strategy_executor.RecommendationStore")
    def test_audit_log_failed(self, mock_store, mock_snap, mock_prof, mock_apply):
        StrategyExecutionAudit().clear()
        mock_store.return_value.list.return_value = [self.make_rec("none", "datacenter", site="s6")]
        mock_prof.return_value = MagicMock(last_strategy_update_at="")
        mock_snap.return_value = {
            "http://dc.proxy.1:8000": {"use_count": 40, "failure_count": 16},
            "http://dc.proxy.2:8000": {"use_count": 20, "failure_count": 8},
        }
        res = auto_apply_proxy_recommendations()
        self.assertEqual(len(res), 0)
        logs = get_strategy_execution_logs()
        self.assertTrue(any(l["result"] == "failed" and "boom" in l["reason"] for l in logs))


if __name__ == "__main__":
    unittest.main()
