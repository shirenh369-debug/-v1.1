import unittest
from crawler.services.proxy_pool import DatacenterProxyPool, ResidentialProxyPool


class TestProxyPool(unittest.TestCase):
    def test_datacenter_round_robin(self):
        pool = DatacenterProxyPool()
        self.assertEqual(pool.get_proxy(), "http://dc.proxy.1:8000")
        self.assertEqual(pool.get_proxy(), "http://dc.proxy.2:8000")
        self.assertEqual(pool.get_proxy(), "http://dc.proxy.1:8000")

    def test_residential_round_robin(self):
        pool = ResidentialProxyPool()
        self.assertEqual(pool.get_proxy(), "http://res.proxy.1:8000")
        self.assertEqual(pool.get_proxy(), "http://res.proxy.2:8000")
        self.assertEqual(pool.get_proxy(), "http://res.proxy.3:8000")
        self.assertEqual(pool.get_proxy(), "http://res.proxy.1:8000")


if __name__ == "__main__":
    unittest.main()

