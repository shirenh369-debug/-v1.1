import unittest
from crawler.models.strategy_recommendation import StrategyRecommendation


class TestStrategyRecommendationModel(unittest.TestCase):
    def test_invalid_level_raises(self):
        with self.assertRaises(ValueError):
            StrategyRecommendation("s1", "invalid", "datacenter", "r", "2025-01-01")
        with self.assertRaises(ValueError):
            StrategyRecommendation("s1", "none", "invalid", "r", "2025-01-01")

    def test_same_level_raises(self):
        with self.assertRaises(ValueError):
            StrategyRecommendation("s1", "datacenter", "datacenter", "r", "2025-01-01")

    def test_create_success(self):
        rec = StrategyRecommendation("s1", "datacenter", "residential", "high failure rate", "2025-01-01")
        self.assertEqual(rec.site_id, "s1")
        self.assertEqual(rec.current_proxy_level, "datacenter")
        self.assertEqual(rec.recommended_proxy_level, "residential")


if __name__ == "__main__":
    unittest.main()

