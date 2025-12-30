import unittest
from crawler.services.dedup import is_duplicate


class TestDedup(unittest.TestCase):
    def test_same_site_first_false_second_true(self):
        site = "siteA"
        fp = "abc123"
        self.assertFalse(is_duplicate(site, fp))
        self.assertTrue(is_duplicate(site, fp))

    def test_different_site_same_fp_treated_as_different(self):
        fp = "dupFp"
        self.assertFalse(is_duplicate("siteA", fp))
        self.assertFalse(is_duplicate("siteB", fp))
        self.assertTrue(is_duplicate("siteA", fp))
        self.assertTrue(is_duplicate("siteB", fp))

    def test_empty_params_raise_value_error(self):
        with self.assertRaises(ValueError):
            is_duplicate("", "fp")
        with self.assertRaises(ValueError):
            is_duplicate("site", "")
        with self.assertRaises(ValueError):
            is_duplicate(None, "fp")
        with self.assertRaises(ValueError):
            is_duplicate("site", None)


if __name__ == "__main__":
    unittest.main()

