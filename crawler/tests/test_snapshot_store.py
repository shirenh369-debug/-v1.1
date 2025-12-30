import unittest
from crawler.storage.snapshot_store import save_html_snapshot


class TestSnapshotStore(unittest.TestCase):
    def test_valid_input_returns_snapshot_url(self):
        url = save_html_snapshot("siteA", "abc123", "<html></html>")
        self.assertEqual(url, "snapshot://siteA/abc123.html")

    def test_empty_or_none_params_raise_value_error(self):
        with self.assertRaises(ValueError):
            save_html_snapshot("", "abc123", "<html></html>")
        with self.assertRaises(ValueError):
            save_html_snapshot("siteA", "", "<html></html>")
        with self.assertRaises(ValueError):
            save_html_snapshot("siteA", "abc123", "")
        with self.assertRaises(ValueError):
            save_html_snapshot(None, "abc123", "<html></html>")
        with self.assertRaises(ValueError):
            save_html_snapshot("siteA", None, "<html></html>")
        with self.assertRaises(ValueError):
            save_html_snapshot("siteA", "abc123", None)

    def test_non_string_params_raise_value_error(self):
        with self.assertRaises(ValueError):
            save_html_snapshot(1, "abc123", "<html></html>")
        with self.assertRaises(ValueError):
            save_html_snapshot("siteA", 2.0, "<html></html>")
        with self.assertRaises(ValueError):
            save_html_snapshot("siteA", "abc123", {"html": "x"})


if __name__ == "__main__":
    unittest.main()

