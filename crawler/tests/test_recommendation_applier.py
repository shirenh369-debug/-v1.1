import unittest
from unittest.mock import patch
from crawler.models.strategy_recommendation import StrategyRecommendation
from crawler.services.recommendation_applier import apply_recommendation
from crawler.models.website_profile import WebsiteProfile


class TestRecommendationApplier(unittest.TestCase):
    def make_profile(self, site_id: str, acl: int) -> WebsiteProfile:
        return WebsiteProfile(
            site_id=site_id,
            anti_crawler_level=acl,
            change_frequency=5,
            data_quality=5,
            business_value=5,
            score=50,
            last_updated="",
        )

    @patch("crawler.services.recommendation_applier.update_website_profile")
    @patch("crawler.services.recommendation_applier.get_website_profile")
    def test_apply_success_dc(self, mock_get, mock_update):
        mock_get.return_value = self.make_profile("s_none", 0)
        mock_update.return_value = self.make_profile("s_none", 5)
        rec = StrategyRecommendation("s_none", "none", "datacenter", "upgrade", "2025-01-01")
        out = apply_recommendation(rec, approved_by="admin")
        self.assertEqual(out.anti_crawler_level, 5)
        args, kwargs = mock_update.call_args
        self.assertEqual(args[0], "s_none")
        self.assertEqual(kwargs["anti_crawler_level"], 5)
        self.assertEqual(kwargs["last_strategy_update_by"], "admin")
        self.assertIn("last_strategy_update_at", kwargs)

    @patch("crawler.services.recommendation_applier.update_website_profile")
    @patch("crawler.services.recommendation_applier.get_website_profile")
    def test_apply_success_res(self, mock_get, mock_update):
        mock_get.return_value = self.make_profile("s_dc", 5)
        mock_update.return_value = self.make_profile("s_dc", 8)
        rec = StrategyRecommendation("s_dc", "datacenter", "residential", "upgrade", "2025-01-01")
        out = apply_recommendation(rec, approved_by="admin")
        self.assertEqual(out.anti_crawler_level, 8)

    @patch("crawler.services.recommendation_applier.get_website_profile")
    def test_downgrade_fails(self, mock_get):
        mock_get.return_value = self.make_profile("s_res", 8)
        rec = StrategyRecommendation("s_res", "residential", "datacenter", "downgrade", "2025-01-01")
        with self.assertRaises(ValueError):
            apply_recommendation(rec, approved_by="admin")

    def test_missing_approver(self):
        rec = StrategyRecommendation("s_dc", "datacenter", "residential", "upgrade", "2025-01-01")
        with self.assertRaises(ValueError):
            apply_recommendation(rec, approved_by="")

    @patch("crawler.services.recommendation_applier.get_website_profile")
    def test_invalid_site(self, mock_get):
        mock_get.side_effect = ValueError("not found")
        rec = StrategyRecommendation("not_exist", "none", "datacenter", "upgrade", "2025-01-01")
        with self.assertRaises(ValueError):
            apply_recommendation(rec, approved_by="admin")


if __name__ == "__main__":
    unittest.main()

