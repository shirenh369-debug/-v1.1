import unittest
from unittest.mock import patch, MagicMock
from crawler.services.proxy_pool import DatacenterProxyPool, ResidentialProxyPool
from crawler.middlewares.proxy_middleware import ProxyMiddleware


class TestProxyFailure(unittest.TestCase):
    def test_cooldown_logic(self):
        pool = DatacenterProxyPool()
        with patch("time.time", return_value=1000.0):
            first = pool.get_proxy()
            self.assertEqual(first, "http://dc.proxy.1:8000")
            pool.report_failure(first)
            nxt = pool.get_proxy()
            self.assertEqual(nxt, "http://dc.proxy.2:8000")
        with patch("time.time", return_value=1059.0):
            nxt2 = pool.get_proxy()
            self.assertEqual(nxt2, "http://dc.proxy.2:8000")
        with patch("time.time", return_value=1060.0):
            nxt3 = pool.get_proxy()
            self.assertEqual(nxt3, "http://dc.proxy.1:8000")

    def test_fail_open(self):
        pool = ResidentialProxyPool()
        with patch("time.time", return_value=2000.0):
            a = pool.get_proxy()
            b = pool.get_proxy()
            c = pool.get_proxy()
            pool.report_failure(a)
            pool.report_failure(b)
            pool.report_failure(c)
        with patch("time.time", return_value=2050.0):
            ret = pool.get_proxy()
            self.assertTrue(ret in {"http://res.proxy.1:8000", "http://res.proxy.2:8000", "http://res.proxy.3:8000"})

    def test_middleware_triggers(self):
        mw = ProxyMiddleware()
        # spy on pool report_failure
        mw.provider.dc_pool.report_failure = MagicMock()
        req = MagicMock()
        req.meta = {"proxy_level": "datacenter", "proxy": "http://dc.proxy.1:8000"}
        resp = MagicMock()
        resp.status = 403
        mw.process_response(req, resp, MagicMock())
        mw.provider.dc_pool.report_failure.assert_called_with("http://dc.proxy.1:8000")
        snap = mw.metrics.snapshot()
        self.assertEqual(snap["http://dc.proxy.1:8000"]["failure_count"], 1)


if __name__ == "__main__":
    unittest.main()
