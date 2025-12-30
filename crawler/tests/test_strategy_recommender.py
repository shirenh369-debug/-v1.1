import unittest
from unittest.mock import patch
from crawler.services.strategy_recommender import recommend_proxy_level


class TestStrategyRecommender(unittest.TestCase):
    def make_snapshot(self, entries):
        return {k: {"use_count": u, "success_count": s, "failure_count": f} for k, (u, s, f) in entries.items()}

    @patch("crawler.services.strategy_recommender.evaluate_proxy_effectiveness")
    @patch("crawler.services.strategy_recommender.get_website_profile")
    @patch("crawler.services.strategy_recommender.get_proxy_metrics_snapshot")
    def test_cost_veto(self, mock_snap, mock_prof, mock_eff):
        mock_prof.return_value = type("P", (), {"anti_crawler_level": 5})()
        snap = self.make_snapshot({
            "http://dc.proxy.1:8000": (30, 18, 12),
            "http://dc.proxy.2:8000": (20, 12, 8),
        })
        mock_snap.return_value = snap
        mock_eff.return_value = {"success_rate": 0.8, "cost_per_success": 1.5}
        self.assertIsNone(recommend_proxy_level("site_a"))

    @patch("crawler.services.strategy_recommender.evaluate_proxy_effectiveness")
    @patch("crawler.services.strategy_recommender.get_website_profile")
    @patch("crawler.services.strategy_recommender.get_proxy_metrics_snapshot")
    def test_zero_success_veto(self, mock_snap, mock_prof, mock_eff):
        mock_prof.return_value = type("P", (), {"anti_crawler_level": 5})()
        snap = self.make_snapshot({
            "http://dc.proxy.1:8000": (30, 0, 30),
            "http://dc.proxy.2:8000": (30, 0, 30),
        })
        mock_snap.return_value = snap
        mock_eff.return_value = {"success_rate": 0.0, "cost_per_success": 0.5}
        self.assertIsNone(recommend_proxy_level("site_a"))

    @patch("crawler.services.strategy_recommender.evaluate_proxy_effectiveness")
    @patch("crawler.services.strategy_recommender.get_website_profile")
    @patch("crawler.services.strategy_recommender.get_proxy_metrics_snapshot")
    def test_recommendation_reason(self, mock_snap, mock_prof, mock_eff):
        mock_prof.return_value = type("P", (), {"anti_crawler_level": 5})()
        snap = self.make_snapshot({
            "http://dc.proxy.1:8000": (50, 25, 25),
            "http://dc.proxy.2:8000": (50, 25, 25),
        })
        mock_snap.return_value = snap
        mock_eff.return_value = {"success_rate": 0.8, "cost_per_success": 0.5}
        rec = recommend_proxy_level("site_a")
        self.assertIsNotNone(rec)
        self.assertIn("Cost per success", rec.reason)
        self.assertIn("Success rate", rec.reason)
        self.assertEqual(rec.recommended_proxy_level, "residential")

    @patch("crawler.services.strategy_recommender.evaluate_proxy_effectiveness")
    @patch("crawler.services.strategy_recommender.get_website_profile")
    @patch("crawler.services.strategy_recommender.get_proxy_metrics_snapshot")
    def test_normal_upgrade(self, mock_snap, mock_prof, mock_eff):
        mock_prof.return_value = type("P", (), {"anti_crawler_level": 5})()
        snap = self.make_snapshot({
            "http://dc.proxy.1:8000": (30, 18, 12),
            "http://dc.proxy.2:8000": (20, 12, 8),
        })
        mock_snap.return_value = snap
        mock_eff.return_value = {"success_rate": 0.8, "cost_per_success": 0.5}
        rec = recommend_proxy_level("site_a")
        self.assertIsNotNone(rec)
        self.assertEqual(rec.recommended_proxy_level, "residential")

    @patch("crawler.services.strategy_recommender.evaluate_proxy_effectiveness")
    @patch("crawler.services.strategy_recommender.get_website_profile")
    @patch("crawler.services.strategy_recommender.get_proxy_metrics_snapshot")
    def test_legacy_logic_preserved(self, mock_snap, mock_prof, mock_eff):
        # use < 20 --> None
        mock_prof.return_value = type("P", (), {"anti_crawler_level": 5})()
        snap = self.make_snapshot({
            "http://dc.proxy.1:8000": (10, 6, 4),
            "http://dc.proxy.2:8000": (9, 5, 4),
        })
        mock_snap.return_value = snap
        mock_eff.return_value = {"success_rate": 0.8, "cost_per_success": 0.5}
        self.assertIsNone(recommend_proxy_level("site_a"))
        # residential path -> None
        mock_prof.return_value = type("P", (), {"anti_crawler_level": 8})()
        snap = self.make_snapshot({
            "http://res.proxy.1:8000": (30, 18, 12),
            "http://res.proxy.2:8000": (20, 12, 8),
        })
        mock_snap.return_value = snap
        self.assertIsNone(recommend_proxy_level("site_b"))


if __name__ == "__main__":
    unittest.main()
