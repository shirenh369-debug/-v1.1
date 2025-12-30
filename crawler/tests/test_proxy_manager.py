import unittest
from crawler.proxy.proxy_manager import ProxyManager


class TestProxyManager(unittest.TestCase):
    def setUp(self):
        self.pm = ProxyManager()

    def test_route_none(self):
        self.assertIsNone(self.pm.get_proxy("s", "none"))

    def test_route_datacenter(self):
        p = self.pm.get_proxy("s", "datacenter")
        self.assertIsInstance(p, dict)
        self.assertEqual(p["provider"], "datacenter")
        self.assertIn("cost", p)
        self.assertEqual(p["proxy"], "http://dc.mock:8080")

    def test_route_residential(self):
        p = self.pm.get_proxy("s", "residential")
        self.assertIsInstance(p, dict)
        self.assertEqual(p["provider"], "residential")
        self.assertIn("cost", p)
        self.assertEqual(p["proxy"], "http://res.mock:8080")

    def test_invalid_level_raises(self):
        with self.assertRaises(ValueError):
            self.pm.get_proxy("s", "invalid")


if __name__ == "__main__":
    unittest.main()
