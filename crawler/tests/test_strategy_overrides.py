import unittest
from unittest.mock import patch
from crawler.services.strategy_overrides import StrategyOverrideRegistry
from crawler.services.diagnostics import get_effective_threshold


class TestStrategyOverrides(unittest.TestCase):
    def setUp(self):
        StrategyOverrideRegistry()._overrides.clear()

    def test_crud(self):
        reg = StrategyOverrideRegistry()
        with self.assertRaises(ValueError):
            reg.set_threshold_override("", 0.5, "reason")
        with self.assertRaises(ValueError):
            reg.set_threshold_override("s1", 0.0, "reason")
        with self.assertRaises(ValueError):
            reg.set_threshold_override("s1", 0.5, "")
        reg.set_threshold_override("s1", 0.5, "manual")
        ov = reg.get_threshold_override("s1")
        self.assertEqual(ov["threshold"], 0.5)
        self.assertEqual(ov["reason"], "manual")
        reg.clear_threshold_override("s1")
        self.assertIsNone(reg.get_threshold_override("s1"))

    @patch("crawler.services.diagnostics.evaluate_threshold_confidence")
    def test_priority_override(self, mock_conf):
        StrategyOverrideRegistry().set_threshold_override("siteA", 0.6, "ops")
        mock_conf.return_value = {"learned_threshold": 0.4, "confidence": "high"}
        out = get_effective_threshold("siteA")
        self.assertEqual(out["effective_threshold"], 0.6)
        self.assertEqual(out["source"], "override")
        self.assertIsNone(out["confidence"])

    @patch("crawler.services.diagnostics.evaluate_threshold_confidence")
    def test_priority_learned(self, mock_conf):
        mock_conf.return_value = {"learned_threshold": 0.45, "confidence": "high"}
        out = get_effective_threshold("siteB")
        self.assertEqual(out["effective_threshold"], 0.45)
        self.assertEqual(out["source"], "learned")
        self.assertEqual(out["confidence"], "high")

    @patch("crawler.services.diagnostics.evaluate_threshold_confidence")
    def test_priority_default(self, mock_conf):
        mock_conf.return_value = {"learned_threshold": 0.45, "confidence": "low"}
        out = get_effective_threshold("siteC")
        self.assertEqual(out["effective_threshold"], 0.3)
        self.assertEqual(out["source"], "default")
        self.assertEqual(out["confidence"], "low")

    @patch("crawler.services.diagnostics.evaluate_threshold_confidence")
    def test_isolation(self, mock_conf):
        StrategyOverrideRegistry().set_threshold_override("siteD", 0.55, "ops")
        mock_conf.return_value = {"learned_threshold": 0.4, "confidence": "high"}
        out_d = get_effective_threshold("siteD")
        out_e = get_effective_threshold("siteE")
        self.assertEqual(out_d["effective_threshold"], 0.55)
        self.assertEqual(out_e["effective_threshold"], 0.4)


if __name__ == "__main__":
    unittest.main()
