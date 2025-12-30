import unittest
from datetime import date
from crawler.services import website_profile as svc
from crawler.services.website_profile import (
    get_website_profile,
    update_website_profile,
    calculate_score,
)


class TestWebsiteProfile(unittest.TestCase):
    def setUp(self):
        svc._PROFILE_STORE.clear()

    def test_new_site_returns_default(self):
        p = get_website_profile("site_new")
        self.assertEqual(p.site_id, "site_new")
        self.assertEqual(p.anti_crawler_level, 5)
        self.assertEqual(p.change_frequency, 5)
        self.assertEqual(p.data_quality, 5)
        self.assertEqual(p.business_value, 5)
        self.assertEqual(p.score, 50)
        self.assertEqual(p.last_updated, "")

    def test_scoring_formula_accuracy(self):
        acl, cf, dq, bv = 3, 5, 7, 9
        expected = (10 - acl) * 3 + (10 - cf) * 2 + dq * 3 + bv * 2
        self.assertEqual(calculate_score(acl, cf, dq, bv), expected)

    def test_partial_update_changes_score(self):
        p1 = update_website_profile("site_a", anti_crawler_level=5, change_frequency=5, data_quality=5, business_value=5)
        p2 = update_website_profile("site_a", data_quality=8)
        self.assertNotEqual(p1.score, p2.score)
        self.assertEqual(p2.data_quality, 8)

    def test_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            calculate_score(11, 5, 5, 5)
        with self.assertRaises(ValueError):
            calculate_score(5, -1, 5, 5)
        with self.assertRaises(ValueError):
            update_website_profile("site_b", anti_crawler_level=11)
        with self.assertRaises(ValueError):
            update_website_profile("site_b", change_frequency=-1)

    def test_last_updated_is_today(self):
        p = update_website_profile("site_c", anti_crawler_level=1, change_frequency=2, data_quality=3, business_value=4)
        self.assertEqual(p.last_updated, date.today().isoformat())


if __name__ == "__main__":
    unittest.main()
