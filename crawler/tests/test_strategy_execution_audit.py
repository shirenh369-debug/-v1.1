import unittest
from dataclasses import asdict
from crawler.models.strategy_execution_log import StrategyExecutionLog
from crawler.services.strategy_execution_audit import StrategyExecutionAudit
from crawler.services.diagnostics import get_strategy_execution_logs


class TestStrategyExecutionAudit(unittest.TestCase):
    def setUp(self):
        StrategyExecutionAudit().clear()

    def test_singleton_shared_and_filter(self):
        a1 = StrategyExecutionAudit()
        a2 = StrategyExecutionAudit()
        rec1 = StrategyExecutionLog(
            site_id="s1",
            recommendation_type="proxy_level",
            from_level="none",
            to_level="datacenter",
            execution_mode="auto",
            result="applied",
            reason="Success",
            executed_at="2025-01-01T00:00:00",
        )
        a1.log(rec1)
        self.assertEqual(len(a2.list()), 1)
        self.assertEqual(len(a2.list("s1")), 1)
        self.assertEqual(len(a2.list("s2")), 0)

    def test_invalid_fields_raise(self):
        with self.assertRaises(ValueError):
            StrategyExecutionLog(
                site_id="s1",
                recommendation_type="proxy_level",
                from_level="none",
                to_level="datacenter",
                execution_mode="invalid",
                result="applied",
                reason="x",
                executed_at="2025-01-01T00:00:00",
            )
        with self.assertRaises(ValueError):
            StrategyExecutionLog(
                site_id="s1",
                recommendation_type="proxy_level",
                from_level="none",
                to_level="datacenter",
                execution_mode="auto",
                result="invalid",
                reason="x",
                executed_at="2025-01-01T00:00:00",
            )

    def test_diagnostics_returns_dicts(self):
        a = StrategyExecutionAudit()
        a.log(
            StrategyExecutionLog(
                site_id="s3",
                recommendation_type="proxy_level",
                from_level="none",
                to_level="datacenter",
                execution_mode="auto",
                result="skipped",
                reason="Insufficient data",
                executed_at="2025-01-02T00:00:00",
            )
        )
        res = get_strategy_execution_logs()
        self.assertIsInstance(res, list)
        self.assertIsInstance(res[0], dict)
        self.assertEqual(res[0]["site_id"], "s3")


if __name__ == "__main__":
    unittest.main()

