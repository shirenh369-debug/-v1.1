import unittest
from crawler.services.proxy_provider import ProxyProvider


class TestProxyProvider(unittest.TestCase):
    def setUp(self):
        self.p = ProxyProvider()

    def test_none_returns_none(self):
        self.assertIsNone(self.p.get_proxy("none"))

    def test_datacenter_round_robin(self):
        self.assertEqual(self.p.get_proxy("datacenter"), "http://dc.proxy.1:8000")
        self.assertEqual(self.p.get_proxy("datacenter"), "http://dc.proxy.2:8000")
        self.assertEqual(self.p.get_proxy("datacenter"), "http://dc.proxy.1:8000")

    def test_residential_round_robin(self):
        self.assertEqual(self.p.get_proxy("residential"), "http://res.proxy.1:8000")
        self.assertEqual(self.p.get_proxy("residential"), "http://res.proxy.2:8000")
        self.assertEqual(self.p.get_proxy("residential"), "http://res.proxy.3:8000")
        self.assertEqual(self.p.get_proxy("residential"), "http://res.proxy.1:8000")

    def test_unknown_returns_none(self):
        self.assertIsNone(self.p.get_proxy("unknown"))


if __name__ == "__main__":
    unittest.main()

