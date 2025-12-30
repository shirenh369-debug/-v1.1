import unittest
from datetime import date
from crawler.models.website_profile import WebsiteProfile
from crawler.models.crawl_strategy import CrawlStrategy
from crawler.services.crawl_strategy import calculate_crawl_strategy, get_crawl_strategy


class TestCrawlStrategy(unittest.TestCase):
    def make_profile(self, score: int) -> WebsiteProfile:
        return WebsiteProfile(
            site_id="s",
            anti_crawler_level=5,
            change_frequency=5,
            data_quality=5,
            business_value=5,
            score=score,
            last_updated="",
        )

    def test_score_80_hits_first_band(self):
        cs = calculate_crawl_strategy(self.make_profile(80))
        self.assertEqual(cs.crawl_interval_seconds, 300)
        self.assertEqual(cs.max_concurrency, 5)
        self.assertEqual(cs.proxy_level, "none")

    def test_score_79_hits_second_band(self):
        cs = calculate_crawl_strategy(self.make_profile(79))
        self.assertEqual(cs.crawl_interval_seconds, 900)
        self.assertEqual(cs.max_concurrency, 3)
        self.assertEqual(cs.proxy_level, "datacenter")

    def test_score_60_hits_second_band(self):
        cs = calculate_crawl_strategy(self.make_profile(60))
        self.assertEqual(cs.crawl_interval_seconds, 900)
        self.assertEqual(cs.max_concurrency, 3)
        self.assertEqual(cs.proxy_level, "datacenter")

    def test_score_59_hits_third_band(self):
        cs = calculate_crawl_strategy(self.make_profile(59))
        self.assertEqual(cs.crawl_interval_seconds, 3600)
        self.assertEqual(cs.max_concurrency, 2)
        self.assertEqual(cs.proxy_level, "residential")

    def test_score_40_hits_third_band(self):
        cs = calculate_crawl_strategy(self.make_profile(40))
        self.assertEqual(cs.crawl_interval_seconds, 3600)
        self.assertEqual(cs.max_concurrency, 2)
        self.assertEqual(cs.proxy_level, "residential")

    def test_score_39_hits_fourth_band(self):
        cs = calculate_crawl_strategy(self.make_profile(39))
        self.assertEqual(cs.crawl_interval_seconds, 14400)
        self.assertEqual(cs.max_concurrency, 1)
        self.assertEqual(cs.proxy_level, "residential")

    def test_field_validation_proxy_invalid(self):
        with self.assertRaises(ValueError):
            CrawlStrategy(
                site_id="s",
                crawl_interval_seconds=300,
                max_concurrency=5,
                proxy_level="invalid",
                score=80,
                last_updated=date.today().isoformat(),
            )

    def test_field_validation_interval_too_small(self):
        with self.assertRaises(ValueError):
            CrawlStrategy(
                site_id="s",
                crawl_interval_seconds=10,
                max_concurrency=5,
                proxy_level="none",
                score=80,
                last_updated=date.today().isoformat(),
            )


if __name__ == "__main__":
    unittest.main()

