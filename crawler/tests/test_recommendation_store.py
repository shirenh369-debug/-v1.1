import unittest
from crawler.models.strategy_recommendation import StrategyRecommendation
from crawler.services.recommendation_store import RecommendationStore
from crawler.services.diagnostics import get_strategy_recommendations


class TestRecommendationStore(unittest.TestCase):
    def setUp(self):
        RecommendationStore().clear()

    def test_borg_shared_data(self):
        s1 = RecommendationStore()
        s2 = RecommendationStore()
        rec1 = StrategyRecommendation("a", "datacenter", "residential", "r1", "2025-01-01")
        s1.add(rec1)
        self.assertEqual(len(s2.list()), 1)

    def test_filter_list(self):
        store = RecommendationStore()
        rec1 = StrategyRecommendation("a", "datacenter", "residential", "r1", "2025-01-01")
        rec2 = StrategyRecommendation("b", "datacenter", "residential", "r2", "2025-01-01")
        store.add(rec1)
        store.add(rec2)
        all_recs = store.list()
        self.assertEqual(len(all_recs), 2)
        a_recs = store.list("a")
        self.assertEqual(len(a_recs), 1)
        self.assertEqual(a_recs[0].site_id, "a")

    def test_clear(self):
        store = RecommendationStore()
        store.add(StrategyRecommendation("a", "datacenter", "residential", "r1", "2025-01-01"))
        store.clear()
        self.assertEqual(len(store.list()), 0)

    def test_diagnostics_returns_dicts(self):
        store = RecommendationStore()
        store.add(StrategyRecommendation("a", "datacenter", "residential", "r1", "2025-01-01"))
        store.add(StrategyRecommendation("b", "datacenter", "residential", "r2", "2025-01-01"))
        res_all = get_strategy_recommendations()
        self.assertIsInstance(res_all, list)
        self.assertIsInstance(res_all[0], dict)
        res_a = get_strategy_recommendations("a")
        self.assertEqual(len(res_a), 1)
        self.assertEqual(res_a[0]["site_id"], "a")
        self.assertEqual(res_a[0]["current_proxy_level"], "datacenter")
        self.assertEqual(res_a[0]["recommended_proxy_level"], "residential")


if __name__ == "__main__":
    unittest.main()

